"""Persistência transacional da Bronze, com uma sessão por execução."""

import json
from contextlib import contextmanager
from hashlib import sha256
from uuid import uuid4


class Pending(Exception):
    """Diagnóstico operacional seguro para exibição."""


def json_text(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def connect(url):
    from sqlalchemy import create_engine, make_url
    from sqlalchemy.pool import NullPool

    parsed = make_url(url)
    if parsed.drivername not in {"postgresql", "postgresql+psycopg2"}:
        raise Pending("DB_URL deve usar PostgreSQL com psycopg2.")
    hosts = [parsed.host or "", *parsed.normalized_query.get("host", ())]
    remote = any(
        host.split(":")[0].lower().rstrip(".").endswith(
            (".supabase.co", ".supabase.com", ".supabase.net")
        )
        for entry in hosts for host in entry.split(",")
    )
    if remote and (
        parsed.port == 6543
        or any(":6543" in host for host in hosts)
        or "6543" in parsed.normalized_query.get("port", ())
    ):
        raise Pending("Use a conexão direta ou o Session Pooler do Supabase.")
    if remote and parsed.query.get("sslmode") not in {"require", "verify-full"}:
        raise Pending("A conexão Supabase exige sslmode=require ou verify-full.")
    return create_engine(
        parsed.set(drivername="postgresql+psycopg2"), poolclass=NullPool, hide_parameters=True,
        connect_args={"connect_timeout": 10},
    ).connect()


class Store:
    def __init__(self, connection, *, origin="oficial"):
        self.connection = connection
        self.execution = None
        self.origin = origin

    def query(self, sql, **params):
        from sqlalchemy import text

        return self.connection.execute(text(sql), params)

    @contextmanager
    def run(self, resume, config):
        self.execution = resume or uuid4()
        lock_key = int.from_bytes(self.execution.bytes[:8], "big", signed=True)
        with self.connection.begin():
            locked = self.query(
                "SELECT pg_try_advisory_lock(:key)", key=lock_key
            ).scalar_one()
        if not locked:
            raise Pending("Execução já está em andamento.")
        try:
            with self.connection.begin():
                if resume:
                    row = self.query(
                        "SELECT status, configuracao FROM bronze.execucao WHERE id=:id AND origem=:origin",
                        id=self.execution, origin=self.origin,
                    ).mappings().one_or_none()
                    if row is None:
                        raise Pending("Execução desconhecida.")
                    config = row["configuracao"] if row["status"] != "aceita" else None
                else:
                    self.query(
                        """INSERT INTO bronze.execucao (id, modo, status, configuracao, origem)
                           VALUES (:id, :mode, 'executando', CAST(:config AS jsonb), :origin)""",
                        id=self.execution, mode=config["modo"], config=json_text(config),
                        origin=self.origin,
                    )
                if config is not None:
                    self._finish("executando")
            if config is None:
                yield None
                return
            try:
                yield config
            except BaseException:
                self.finish("pendente")
                raise
            self.finish("aceita")
        finally:
            with self.connection.begin():
                self.query("SELECT pg_advisory_unlock(:key)", key=lock_key)

    def _finish(self, status):
        self.query(
            """UPDATE bronze.execucao SET status=:status,
                   finalizada_em=CASE WHEN :status='executando' THEN NULL ELSE now() END
               WHERE id=:id""",
            id=self.execution, status=status,
        )

    def finish(self, status):
        with self.connection.begin():
            self._finish(status)

    def report(self, **values):
        with self.connection.begin():
            self.query(
                """UPDATE bronze.execucao SET referencias=referencias || CAST(:data AS jsonb)
                   WHERE id=:id""",
                id=self.execution, data=json_text(values),
            )

    def _plan(self, request, parent):
        key = sha256(json_text([request.source, request.route, request.params]).encode()).hexdigest()
        self.query(
            """INSERT INTO bronze.lote (execucao_id, chave, fonte, rota, parametros, lote_pai_id)
               VALUES (:run, :key, :source, :route, CAST(:params AS jsonb), :parent)
               ON CONFLICT (execucao_id, chave) DO NOTHING""",
            run=self.execution, key=key, source=request.source, route=request.route,
            params=json_text(request.params), parent=parent,
        )
        return self.query(
            "SELECT * FROM bronze.lote WHERE execucao_id=:run AND chave=:key",
            run=self.execution, key=key,
        ).mappings().one()

    def plan(self, request, parent=None):
        with self.connection.begin():
            return self._plan(request, parent)

    def children(self, row, status, requests, diagnostic):
        with self.connection.begin():
            self.query(
                "UPDATE bronze.lote SET status=:status, erro=:error WHERE id=:id",
                status=status, id=row["id"], error=diagnostic,
            )
            for request in requests:
                self._plan(request, row["id"])

    def child_rows(self, row):
        with self.connection.begin():
            return self.query(
                "SELECT * FROM bronze.lote WHERE execucao_id=:run AND lote_pai_id=:id ORDER BY id",
                run=row["execucao_id"], id=row["id"],
            ).mappings().all()

    def attempt(self, row, error, response=None, raw_json=None):
        from sqlalchemy.exc import DataError

        with self.connection.begin():
            self.query(
                """UPDATE bronze.lote SET tentativas=tentativas+1, erro=:error
                   WHERE id=:id AND status='pendente'""",
                id=row["id"], error=error,
            )
            if response is None:
                return None
            status, body, when = response
            original = body.encode("utf-8", errors="surrogateescape")
            binary = b"\0" in original or body.encode("utf-8", errors="replace") != original
            self.query(
                """UPDATE bronze.lote SET http_status=:status, corpo=:body, corpo_bytes=:binary,
                       resposta=NULL, coletado_em=:when WHERE id=:id AND status='pendente'""",
                id=row["id"], status=status, body=None if binary else body,
                binary=original if binary else None, when=when,
            )
            if raw_json is None:
                return True
            try:
                with self.connection.begin_nested():
                    if binary:
                        raise ValueError("JSON sem codificação UTF-8 válida para PostgreSQL")
                    self.query(
                        """UPDATE bronze.lote SET resposta=CAST(:raw AS jsonb)
                           WHERE id=:id AND status='pendente'""",
                        id=row["id"], raw=raw_json,
                    )
            except (DataError, ValueError):
                self.query(
                    "UPDATE bronze.lote SET erro='JSON não representável em PostgreSQL' WHERE id=:id",
                    id=row["id"],
                )
                return False
            return True

    def accept(self, row, diagnostic=None):
        with self.connection.begin():
            self.query(
                """UPDATE bronze.lote SET status='aceito', erro=:note, aceito_em=now()
                   WHERE id=:id AND status<>'aceito'""",
                id=row["id"], note=diagnostic,
            )

    def historical(self, route):
        with self.connection.begin():
            return self.query(
                """SELECT l.*
                   FROM bronze.lote_oficial l
                   JOIN bronze.execucao_oficial e ON e.id=l.execucao_id
                   WHERE l.execucao_id <> :run AND l.fonte='IBGE' AND l.rota=:route
                     AND e.status='aceita' AND l.status='aceito' AND l.lote_pai_id IS NULL
                     AND l.aceito_em < (SELECT iniciada_em FROM bronze.execucao WHERE id=:run)
                   ORDER BY e.iniciada_em DESC, l.execucao_id, l.id""",
                run=self.execution, route=route,
            ).mappings().all()

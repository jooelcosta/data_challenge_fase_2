"""Linha de comando da ingestão Bronze."""

import argparse
import math
import os
import sys
from datetime import date, datetime
from pathlib import Path
from uuid import UUID
from zoneinfo import ZoneInfo

import requests
from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError

from .collector import Collector
from .pipeline import Pipeline
from .store import Pending, Store, connect


def project_date(now=None):
    zone = ZoneInfo("America/Sao_Paulo")
    return (now.astimezone(zone) if now else datetime.now(zone)).date()


def year(value):
    return f"{date(int(value), 1, 1).year:04d}"


def month(value):
    return datetime.strptime(value, "%Y-%m").strftime("%Y%m")


def day(value):
    return date.fromisoformat(value).isoformat()


def options(argv):
    parser = argparse.ArgumentParser(description="Ingestão de dados oficiais na Bronze")
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--modo", choices=("inicial", "incremental", "revisao"))
    operation.add_argument("--retomar", type=UUID, metavar="ID")
    operation.add_argument("--criar-schema", action="store_true", help="aplica o DDL Bronze")
    parser.add_argument("--serie", choices=("municipal", "9324", "37", "498", "517", "ipca", "432", "10813"))
    fields = {"ano": year, "mes": month, "data": day}
    for unit, convert in fields.items():
        parser.add_argument(f"--{unit}-inicio", type=convert)
        parser.add_argument(f"--{unit}-fim", type=convert)
    parser.add_argument("--lote", type=int)
    parser.add_argument("--intervalo", type=float)
    args = parser.parse_args(argv)
    config = vars(args).copy()
    config.pop("retomar")
    config.pop("criar_schema")
    if args.retomar or args.criar_schema:
        if any(value is not None for value in config.values()):
            parser.error("esse comando não aceita parâmetros de carga")
        return args.retomar, None, args.criar_schema
    if args.modo == "revisao" and args.serie is None:
        parser.error("--modo revisao exige --serie")
    if args.serie and args.modo != "revisao":
        parser.error("--serie é usada no modo revisao")
    required = None
    if args.modo == "inicial":
        required = "ano"
    elif args.serie == "ipca":
        required = "mes"
    elif args.serie in {"432", "10813"}:
        required = "data"
    elif args.serie:
        required = "ano"
    for unit in fields:
        start, end = config[f"{unit}_inicio"], config[f"{unit}_fim"]
        if unit == required:
            if start is None or end is None or start > end:
                parser.error(f"informe --{unit}-inicio e --{unit}-fim em ordem")
        elif start is not None or end is not None:
            parser.error(f"o comando não aceita intervalo de {unit}")
    if args.lote is not None and not 1 <= args.lote <= 100:
        parser.error("--lote deve estar entre 1 e 100")
    if args.intervalo is not None and (not math.isfinite(args.intervalo) or args.intervalo <= 0):
        parser.error("--intervalo deve ser positivo e finito")
    config.update(lote=args.lote or 100, intervalo=args.intervalo or 1, hoje=project_date().isoformat())
    return None, config, False


def main(argv=None):
    resume, config, create_schema = options(argv)
    load_dotenv(dotenv_path=".env", verbose=False)
    url = os.environ.get("DB_URL", "").strip()
    if not url:
        print("Configuração ausente: defina DB_URL.", file=sys.stderr)
        return 2
    store = None
    if create_schema:
        try:
            ddl = Path(__file__).resolve().parents[1] / "transformacao" / "schema.sql"
            with connect(url) as connection:
                connection.exec_driver_sql(ddl.read_text(encoding="utf-8"))
            print("Schema Bronze aplicado.")
            return 0
        except (Pending, SQLAlchemyError, ValueError, ImportError, OSError):
            print("Falha ao aplicar o schema Bronze. Verifique a configuração e as permissões.",
                  file=sys.stderr)
            return 1
    try:
        with connect(url) as connection, requests.Session() as session:
            store = Store(connection)
            with store.run(resume, config) as saved_config:
                if saved_config is not None:
                    print(f"execucao={store.execution} status=executando", flush=True)
                    Pipeline(Collector(store, session.get, saved_config["intervalo"]), saved_config).run()
            print(f"execucao={store.execution} status=aceita")
    except Pending as exc:
        prefix = f"execucao={store.execution} " if store else ""
        print(f"{prefix}status=pendente {exc}", file=sys.stderr)
        return 1
    except (SQLAlchemyError, ValueError, ImportError):
        if store is not None:
            print(f"execucao={store.execution} status=erro na operação PostgreSQL.", file=sys.stderr)
        else:
            print("status=erro na conexão PostgreSQL. Verifique a configuração.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

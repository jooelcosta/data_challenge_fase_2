"""Coleta HTTP, evidências e recuperação de lotes."""

import json
import random
import re
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import requests

from .sources import ibge_values, series_request
from .store import Pending


def reject_constant(_):
    raise ValueError("constante JSON inválida")


def check_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result and (type(result[key]) is not type(value) or result[key] != value):
            raise ValueError("chaves JSON com valores conflitantes")
        result[key] = value
    return result


def decode(body, strict=False):
    return json.loads(
        body, parse_constant=reject_constant,
        object_pairs_hook=check_pairs if strict else None,
    )


def retry_delay(header, now):
    if not header:
        return None
    if re.fullmatch(r"[0-9]+", header):
        return int(header)
    try:
        retry_at = parsedate_to_datetime(header)
        return max(0, (retry_at - now).total_seconds())
    except (ValueError, TypeError, OverflowError):
        return None


class Collector:
    def __init__(self, store, get, interval=1, *, sleep=time.sleep,
                 clock=time.monotonic, jitter=random.uniform):
        self.store = store
        self.get = get
        self.interval = interval
        self.sleep = sleep
        self.clock = clock
        self.jitter = jitter
        self.next_call = None

    def _get(self, request):
        if self.next_call is not None:
            remaining = self.next_call - self.clock()
            if remaining > 0:
                self.sleep(remaining)
        try:
            return self.get(request.url, params=request.params, timeout=30, allow_redirects=False)
        finally:
            self.next_call = self.clock() + self.interval

    def _fetch(self, row, request, validate, splittable=False, empty_response=None):
        timeouts = 0
        for attempt in range(5):
            wait = None
            retry = False
            try:
                response = self._get(request)
            except requests.Timeout:
                error = "timeout HTTP"
                timeouts += 1
                retry = True
                self.store.attempt(row, error)
            except requests.RequestException:
                error = "falha de transporte HTTP"
                self.store.attempt(row, error)
            else:
                code = response.status_code
                at = datetime.now(timezone.utc)
                body = response.content.decode("utf-8", errors="surrogateescape")
                raw = None
                data = None
                error = f"HTTP {code}"
                try:
                    decode(body)
                    raw = body
                    payload = decode(body, strict=True)
                except (ValueError, RecursionError):
                    payload = None
                    if 200 <= code < 300:
                        error = ("chaves JSON com valores conflitantes" if raw is not None
                                 else "corpo JSON inválido")
                else:
                    if 200 <= code < 300 or (empty_response and empty_response(code, payload)):
                        try:
                            data = validate(payload if 200 <= code < 300 else [])
                        except (ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
                            error = (str(exc) if type(exc) is ValueError
                                     else "estrutura de resposta inválida")
                        else:
                            error = None
                stored_json = self.store.attempt(row, error, (code, body, at), raw)
                if raw is not None and stored_json is False:
                    raise Pending("JSON recebido não representável em PostgreSQL")
                if error is None:
                    return data
                if splittable and (
                    code in {413, 414}
                    or (code in {400, 422} and re.search(
                        r"(too (many|large|long)|limite de (dados|localidades)|excesso de dados)",
                        body, re.IGNORECASE,
                    ))
                ):
                    return None
                retry = code == 429 or 500 <= code < 600
                if code == 429:
                    wait = retry_delay(response.headers.get("Retry-After"), at)
            if not retry:
                break
            if attempt < 4:
                self.sleep(wait if wait is not None else 2 ** attempt + self.jitter(0, 1))
        if splittable and timeouts == 5:
            return None
        raise Pending(error)

    def load(self, request, validate, *, empty_response=None, note=None):
        row = self.store.plan(request)
        if row["status"] == "aceito":
            return validate(decode(row["corpo"], strict=True) if 200 <= row["http_status"] < 300 else [])
        result = self._fetch(row, request, validate, empty_response=empty_response)
        self.store.accept(row, note(result) if note else None)
        return result

    def municipal(self, series, year, codes):
        request = series_request(series, year, codes)
        row = self.store.plan(request)
        return self._municipal(row, request, series, year, sorted(codes))

    def replay_municipal(self, row, series, year):
        codes = row["parametros"]["localidades"][3:-1].split(",")
        return self._municipal(row, series_request(series, year, codes), series, year, codes)

    def _municipal(self, row, request, series, year, codes):
        def validate(payload):
            return ibge_values(payload, series, year, codes)

        status = row["status"]
        body = row["corpo"]
        if status == "pendente":
            values = self._fetch(row, request, validate, splittable=len(codes) > 1)
            if values is None:
                middle = len(codes) // 2
                children = [series_request(series, year, part)
                            for part in (codes[:middle], codes[middle:])]
                self.store.children(row, "dividido", children, "divisão por volume")
                status = "dividido"
            else:
                missing = sorted(set(codes) - values.keys())
                if len(codes) > 1 and missing:
                    children = [series_request(series, year, [code]) for code in missing]
                    self.store.children(row, "checando", children, "checagem individual")
                    status = "checando"
                else:
                    self.store.accept(row, "ausência territorial confirmada" if missing else None)
                    return values
        elif status == "aceito" and not self.store.child_rows(row):
            return validate(decode(row["corpo"], strict=True))

        child_rows = self.store.child_rows(row)
        split = status == "dividido" or (
            status == "aceito" and row["erro"] == "lote concluído pelos filhos"
        )
        if split:
            values = {}
        elif row["status"] != "pendente":
            values = validate(decode(body, strict=True))

        pending = False
        for child in child_rows:
            params = child["parametros"]
            group = params["localidades"][3:-1].split(",")
            try:
                collected = self._municipal(
                    child, series_request(series, year, group), series, year, group,
                )
            except Pending:
                pending = True
            else:
                values.update(collected)
        if pending:
            raise Pending("lote municipal com filhos pendentes")
        if split:
            note = "lote concluído pelos filhos"
        elif set(codes) - values.keys():
            note = "ausência territorial confirmada"
        else:
            note = None
        if status != "aceito":
            self.store.accept(row, note)
        return values

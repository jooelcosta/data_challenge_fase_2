"""CLI de publicação da Silver."""

import argparse
import os
import sys
from uuid import UUID

from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError

from src.ingestao.store import Pending, connect

from .publish import Publisher


def main(argv=None):
    parser = argparse.ArgumentParser(description="Publicar lotes Bronze oficiais na Silver.")
    parser.add_argument("--execucao", action="append", type=UUID, required=True)
    args = parser.parse_args(argv)
    load_dotenv()
    url = os.environ.get("SILVER_DB_URL", "").strip()
    if not url:
        print("Configuração ausente: defina SILVER_DB_URL.", file=sys.stderr)
        return 1
    try:
        with connect(url) as connection:
            load_id = Publisher(connection).publish(args.execucao)
    except Pending as exc:
        print(f"Silver falha | execuções {', '.join(map(str, args.execucao))} | {exc}", file=sys.stderr)
        return 1
    except (SQLAlchemyError, ValueError):
        print("Silver falha | conexão PostgreSQL indisponível ou inválida.", file=sys.stderr)
        return 1
    print(f"Silver aceita | carga {load_id} | execuções {', '.join(map(str, args.execucao))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

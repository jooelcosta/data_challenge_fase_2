"""CLI de publicação Silver e Gold."""

import argparse
import os
import sys
from uuid import UUID

from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError

from src.ingestao.store import Pending, connect

from .gold_publish import publish_joint
from .publish import Publisher


def main(argv=None):
    parser = argparse.ArgumentParser(description="Publicar lotes Bronze oficiais na Silver.")
    parser.add_argument("--execucao", action="append", type=UUID, required=True)
    parser.add_argument("--gold", action="store_true", help="Publicar Silver e Gold juntas.")
    args = parser.parse_args(argv)
    layer = "Gold" if args.gold else "Silver"
    load_dotenv()
    url = os.environ.get("SILVER_DB_URL", "").strip()
    if not url:
        print("Configuração ausente: defina SILVER_DB_URL.", file=sys.stderr)
        return 1
    try:
        with connect(url) as connection:
            if args.gold:
                publication, state = publish_joint(connection, args.execucao)
            else:
                load_id = Publisher(connection).publish(args.execucao)
    except Pending as exc:
        print(f"{layer} falha | execuções {', '.join(map(str, args.execucao))} | {exc}", file=sys.stderr)
        return 1
    except (SQLAlchemyError, ValueError):
        print(f"{layer} falha | conexão PostgreSQL indisponível ou inválida.", file=sys.stderr)
        return 1
    if args.gold:
        print(f"Gold {state} | publicação {publication}")
    else:
        print(f"Silver aceita | carga {load_id} | execuções {', '.join(map(str, args.execucao))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

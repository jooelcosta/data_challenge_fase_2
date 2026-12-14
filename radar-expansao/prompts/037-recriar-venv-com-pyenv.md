PROMPT:

pyenv exec venv .venv  isso ta errado pq tenho o python local também

RESPOSTA ENTREGUE PELA IA:

O pyenv-win está instalado com Python 3.12.1 (versão do SPEC). A IA tinha criado o .venv com o Python 3.13 global porque o shell usado não carregava o pyenv. O comando "pyenv exec venv .venv" falha porque venv é um módulo, não um executável; a forma correta é "pyenv exec python -m venv .venv".

O .venv não existia mais. Ações:
- pyenv local 3.12.1 (cria radar-expansao/.python-version, fixando a versão do projeto).
- pyenv exec python -m venv .venv; pyvenv.cfg confirma version = 3.12.1.
- pip install -r requirements.txt: Streamlit 1.68.0, SQLAlchemy 2.1.10, psycopg2 2.9.13.
- python -m unittest tests.test_app: 10 testes, OK (inclui leitura real no Supabase).

A divergência de versão registrada no 035 (Python 3.13) está resolvida.

Ativação no PowerShell: .\.venv\Scripts\Activate.ps1

AJUSTES REALIZADOS:

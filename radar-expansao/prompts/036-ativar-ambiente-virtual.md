PROMPT:

ative o venv

RESPOSTA ENTREGUE PELA IA:

A ativação vale só para o terminal em que é executada; a sessão da IA não ativa o terminal do usuário. Testei a ativação em PowerShell: funciona e aponta para radar-expansao\.venv\Scripts\python.exe (Python 3.13.1).

Comandos, na pasta radar-expansao:
- PowerShell: .\.venv\Scripts\Activate.ps1
- Git Bash: source .venv/Scripts/activate
- cmd: .venv\Scripts\activate.bat

Se o PowerShell bloquear scripts: Set-ExecutionPolicy -Scope Process Bypass (só para a janela atual).
No VS Code: Ctrl+Shift+P → "Python: Select Interpreter" → .venv, para ativar automaticamente nos terminais novos.
Depois: python -m streamlit run src/app/app.py

AJUSTES REALIZADOS:

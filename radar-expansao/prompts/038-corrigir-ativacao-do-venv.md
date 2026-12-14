PROMPT:

pq ta dando erro no meu terminal para ativar o venv

RESPOSTA ENTREGUE PELA IA:

Os comandos foram executados na raiz do repositório (data_challenge_fase_2), mas o .venv está em data_challenge_fase_2/radar-expansao/.venv, por isso o caminho não foi encontrado. No Git Bash, as barras invertidas são removidas ("..venvScriptsActivate"); lá é preciso usar barras normais e source.

PowerShell:
cd radar-expansao
.\.venv\Scripts\Activate.ps1

Ou, sem sair da raiz: .\radar-expansao\.venv\Scripts\Activate.ps1

Git Bash:
cd radar-expansao
source .venv/Scripts/activate

AJUSTES REALIZADOS:

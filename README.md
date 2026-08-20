# API RESTful de Tarefas

Aplicacao web simples e responsiva para organizar uma lista de tarefas. O projeto combina uma API RESTful criada com Flask, persistencia em SQLite via Flask-SQLAlchemy e uma interface em HTML, CSS e JavaScript que consome os endpoints usando `fetch`.

## Funcionalidades

- Criar tarefas com titulo e descricao opcional
- Listar todas as tarefas
- Marcar tarefas como concluidas ou reabertas
- Filtrar tarefas abertas e concluidas
- Atualizar ou remover tarefas
- Acompanhar contadores e progresso no painel web

## Tecnologias

- Python 3
- Flask e Flask-RESTful
- Flask-SQLAlchemy
- SQLite
- HTML, CSS e JavaScript

## Executar

No PowerShell, a partir de `apiPython`:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

A API estará disponível em `http://127.0.0.1:5000`.

Abra esse endereço no navegador para usar o painel web. O banco SQLite e criado automaticamente na primeira execucao.

## Estrutura

```text
apiPython/
|-- app.py                 # Aplicacao Flask, modelo e endpoints
|-- requirements.txt       # Dependencias Python
|-- test_app.py            # Testes automatizados do CRUD
|-- templates/index.html   # Interface web
|-- static/style.css       # Estilos responsivos
`-- static/app.js          # Integracao da interface com a API
```

## Rotas

| Método | Rota | Ação |
| --- | --- | --- |
| GET | `/tasks` | Lista tarefas |
| POST | `/tasks` | Cria tarefa |
| GET | `/tasks/<id>` | Busca tarefa |
| PUT | `/tasks/<id>` | Atualiza tarefa |
| DELETE | `/tasks/<id>` | Remove tarefa |

A rota `GET /` abre a interface web. Os endpoints `/tasks` retornam JSON e usam os codigos `200`, `201`, `400` e `404` conforme o resultado da operacao.

Exemplo de criação:

```json
{
	"titulo": "Estudar Flask",
	"descricao": "Criar uma API RESTful",
	"concluida": false
}
```

Exemplo com PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/tasks `
	-ContentType "application/json" `
	-Body '{"titulo":"Estudar Flask","descricao":"Criar uma API RESTful"}'
```

## Testes

```powershell
pytest
```

Os testes usam um banco SQLite temporario e cobrem criacao, consulta, atualizacao, exclusao e validacao do titulo.
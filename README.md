# inventia-app-template

Gerador [Copier](https://copier.readthedocs.io/) para novos Spokes do ecossistema Inventia.

Scaffolda um app com:
- Arquitetura Hexagonal pragmática (`domain/ application/ infra/ presentation/`)
- Autenticação via `inventia-spoke-sdk` (SpokePrincipal, require_read/write, X-Tenant-Id)
- `db_pool.py` multi-account com `json_serializer` para JSONB
- `hub_client.fetch_spoke_context` para URL de banco por tenant
- `arq_settings.py` para workers (opcional)
- Frontend React + Vite (opcional)
- `import-linter` com contratos hexagonais
- CI GitHub Actions

## Uso

```bash
# Instalar Copier
pip install copier

# Gerar novo app
copier copy gh:maxlbrito/inventia-app-template ./meu-novo-spoke

# Responder às perguntas:
#   app_name        → Nome de exibição (ex.: "Master Data")
#   app_slug        → Slug kebab-case (ex.: "master-data")
#   port_backend    → Porta do backend (ex.: 8010)
#   with_frontend   → true/false
#   with_workers    → true/false
#   sentinel_table  → Tabela sentinela para alembic
#   redis_db        → DB Redis (0-15)
```

## Requisitos

- Python 3.11+
- Copier >= 9.0
- Acesso ao repositório `inventia-spoke-sdk` (GH_SDK_TOKEN)

## Estrutura gerada

```
<app-slug>/
├── backend/
│   ├── app/
│   │   ├── domain/              regras puras
│   │   ├── application/         ports + use cases
│   │   │   ├── ports/
│   │   │   └── use_cases/
│   │   ├── infra/               adapters concretos
│   │   ├── presentation/        FastAPI
│   │   │   ├── api/
│   │   │   └── schemas/
│   │   ├── models/              SQLAlchemy ORM
│   │   ├── auth.py              SpokePrincipal
│   │   ├── hub_client.py        fetch_spoke_context
│   │   ├── db_pool.py           engine multi-account
│   │   ├── arq_settings.py      workers (se with_workers)
│   │   ├── main.py
│   │   └── config.py
│   ├── alembic/
│   ├── tests/
│   └── pyproject.toml
├── frontend/                    (se with_frontend)
├── docs/
├── docker-compose.yml
└── CLAUDE.md
```

## Invariantes obrigatórias

Ver `docs/adr/0022-arquitetura-hexagonal-pragmatica.md` no repositório `central-hub`.
Todo Spoke DEVE:
1. Usar `require_read`/`require_write` em todos os endpoints protegidos.
2. Validar `X-Tenant-Id` contra o JWT.
3. Obter DB URL via `fetch_spoke_context`.
4. Usar `json_serializer=_json_dumps` nos engines SQLAlchemy.
5. Manter `alembic_version_<app>` própria.

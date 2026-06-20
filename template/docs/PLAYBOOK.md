# Playbook de Desenvolvimento — Inventia

> Como conduzimos uma demanda **do requisito ao código rastreável**. Vale para o Hub e
> todos os Spokes. **Versão 2026-06-20 · documento vivo.**
>
> **Documento vivo.** Fonte única: `central-hub/docs/PLAYBOOK.md` (publicado na **wiki do
> central-hub**). Toda mudança entra por **MR**, **bumpa a versão acima** e **propaga ao
> `inventia-app-template`** (e daí aos projetos via `copier update`). Não edite cópias soltas.

## Fluxo em uma figura

```mermaid
flowchart TD
    A[1. Requisitos de Negócio<br/>RF · CR] --> B[2. Requisitos Técnicos<br/>RNF · ADRs]
    B --> C[3. Plano + Validação com IA<br/>loop até validar]
    C -->|plano validado| D[4. Publicação: Wiki + MD do projeto]
    D --> E[5. Backlog: Epics de negócio · Requisitos · Issues]
    E --> F[Sprint = Iteration · cadência do grupo]
    F --> G[6. feature/* → MR + review + CI]
    G -->|merge| M[main]
    M -->|auto| DEV[(DEV)]
    M -->|tag vX.Y.Z| STG[(STAGE · smoke/UAT)]
    STG -->|aprovação manual| PRD[(PROD · smoke + rollback)]
    PRD -->|fecha issue + evidência| H[Atualiza Wiki & docs]
    H -.feedback.-> A
```

Princípio: **nada vira código sem virar issue rastreável**, e **toda issue carrega "o que será implementado" + critérios de aceite**.

---

## Fase 1 — Análise de Requisitos de Negócio

> **Desde o requisito: DoD do Epic + BDD.** Já na captação, todo requisito nasce como **Epic de
> negócio** com sua **Definição de Pronto** e seus **cenários BDD** (Given/When/Then) — não é "texto"
> que ganha aceite depois. Requisito sem DoD + BDD não está *ready*. Ver *Definição de Pronto* e
> *Estratégia de Testes*.

- **Objetivo:** capturar regras de negócio, atores, objetivos e **restrições regulatórias** (EFD-ICMS/IPI, EFD-Contribuições, EFD-Reinf, ECD/ECF, Reforma Tributária).
- **Entradas:** docs de negócio do app (`docs/business/`, `docs/01-negocio/`), normas/leiautes, stakeholders.
- **Saídas:** lista de requisitos de negócio classificados:
  - `RF` — requisito funcional · `CR` — requisito regulatório/compliance.
  - Cada um com um critério de aceite de alto nível.
- **Papel da IA:** estruturar o que está difuso, **apontar lacunas**, cruzar com as normas, sugerir casos de borda.

## Fase 2 — Análise de Requisitos Técnicos

- **Objetivo:** traduzir negócio em **requisitos técnicos** e desenho de solução.
- **Sempre considerar** (referência: wiki **Ecossistema** do central-hub):
  arquitetura hexagonal (domain/application/infra/presentation), isolamento multi-tenant
  (Account/tenant_id/company_id + RLS), integração via **inventia-spoke-sdk** (read-models,
  `MasterDataRepository`, outbox/`enqueue`), Auth/JWT + escopos, observabilidade.
- **Saídas:** requisitos `RNF`, decisões candidatas (futuros **ADRs**), **mapa de impacto por app**.
- **Papel da IA:** propor alternativas com trade-offs, estimar impacto cross-app, levantar riscos.

## Fase 3 — Plano + Validação com IA (loop)

- **Montar o plano** no formato: *Contexto → Abordagem → Fases → Arquivos afetados → Verificação*.
- **Loop de validação com IA:** a IA critica o plano, propõe alternativas, aponta riscos/gaps;
  **o humano decide**. Iterar até o plano estar validado.
- **Boas práticas de interação:**
  - Dar contexto suficiente (docs reais, não memória).
  - Pedir **alternativas + trade-offs**, não só uma resposta.
  - Validar afirmações **contra o código/doc** (revisão adversarial).
  - Registrar decisões à medida que são tomadas.
- **Definição de "plano validado":** escopo claro · decisões registradas · requisitos
  rastreáveis · critérios de verificação definidos · impacto por app conhecido.

## Fase 4 — Publicação do plano validado

Duas frentes, complementares:

**(a) Wiki do projeto no GitLab** — atualizar as páginas afetadas:
`Arquitetura`, `Negócio-e-Funcional`, `Técnico`, `ADRs`, `Roadmap-e-Backlog`, `Mapa-do-Sistema`.
- Fonte versionada em `gitlab-migration/wiki-projects/<app>/*.md`.
- Publicar: `GITLAB_TOKEN=… python3 gitlab-migration/scripts/publish_project_wiki.py <app>` (idempotente).
- **Arquitetura cross-projeto** → wiki `Ecossistema/` do central-hub (não confundir com a página
  `Arquitetura` específica do app).

**(b) MD do projeto (no repo)** — a fonte de verdade técnica:
- Decisão de arquitetura → **ADR** em `docs/adr/NNNN-*.md`.
- Plano detalhado → `docs/plano-*.md`.
- Regras duras/operação → `CLAUDE.md`.

## Fase 5 — Conversão em Epics · Issues · Sprints

> **Regra de ouro — o que é um Epic.** Um **Epic = entregável de NEGÓCIO**, funcional
> **ponta-a-ponta (backend + frontend)**. Ex.: no *escrituração contábil*, **"Plano de Contas"** é
> um epic (cadastro + API + tela, ponta a ponta) — **não** "criar tabela X" nem "endpoint Y".
> Fases técnicas/infra isoladas viram **issues `area::`** dentro de um epic de negócio, ou um epic
> explícito de **Plataforma/Fundação**. Um epic só é **entregue** quando back **e** front estão
> funcionais (ver DoD full-stack).
>
> **Epic-driven (sem desvio).** O Epic **carrega o RF de negócio com o detalhe completo do
> entregável** (escopo, regras, critérios de aceite). O desenvolvimento **começa pelo Epic e o
> entrega sem desvio** — o que surgir fora do escopo vira **nova issue/epic**, nunca *scope creep*.
> Os **critérios de aceite do RF viram testes funcionais executáveis** (ver *Estratégia de Testes*)
> que **gateiam** o "entregue" — a entrega do Epic é garantida por aceitação automatizada, não por texto.
> *Os épicos existentes serão re-alinhados a esta regra após validarmos o processo.*

**Artefato central: o manifesto de backlog** `gitlab-migration/backlog/<app>.yaml`:

```yaml
app: <slug>
project_path: invent-software/invent-apps-2/<squad>/<app>
epics:
  - title: "Sprint/Fase/EPIC …"
    status: entregue | em-andamento | backlog
    start: "YYYY-MM-DD"   # opcional → Roadmap
    due:   "YYYY-MM-DD"
    description_md: "resumo"
    requirements:
      - { title: "RF/RNF/CR …", kind: RF|RNF|CR, status: …, body_md: "**O que será implementado:** …", acceptance: ["…"] }
    issues:
      - { title: "tarefa", status: …, area: backend|frontend|infra|docs, body_md: "**O que será implementado:** … / **Abordagem técnica:** …", acceptance: ["…"], evidence: "PR#/commit (se entregue)" }
```

> **BDD detalhado é OBRIGATÓRIO no Epic.** Como a aceitação é **executável**, o requisito de negócio
> define o Epic **com todas as condicionais (Given/When/Then)** desde o início — não depois. **Epic
> sem cenários BDD não entra no backlog.** Esses cenários são a fonte dos testes funcionais
> (pytest-bdd/Playwright) e o **gate de "entregue"**.

```gherkin
# Epic: Plano de Contas — escrituração contábil  (exemplo)
Funcionalidade: Plano de Contas
  Cenário: Criar conta sintética
    Dado que sou usuário do tenant T
    Quando crio a conta "1.1.01 Caixa" do tipo sintética
    Então a conta aparece no plano e fica disponível para uso
  Cenário: Bloquear incoerência analítica×sintética
    Dada uma conta analítica com lançamentos
    Quando tento marcá-la como sintética
    Então o sistema rejeita com mensagem de validação
```

No manifesto, cada requisito/issue referencia seus cenários (campo `acceptance` em texto e/ou
arquivo `.feature` versionado em `tests/features/`).

**Mapeamento → GitLab (Premium):**

| No manifesto | No GitLab |
|---|---|
| `epics[]` (EPIC/Sprint/Fase) | **Epic** no nível da **SQUAD**, label `app::<app>`, datas → Roadmap |
| `requirements[]` | **Issue** `tipo::requisito` (+ `RF`/`RNF`/`CR`) |
| `issues[]` | **Issue** `tipo::tarefa` (+ `area::…`) |
| `status: entregue` | Issue **fechada** + `status::entregue` |
| **Sprint** | **Iteration** (numa *Iteration Cadence* do grupo — nível de grupo, Premium) |
| **Release / versão** | **Milestone** (`vX.Y.Z`) — complementa a Iteration (uma issue pode ter as duas) |

> **Sprint = Iteration, não Milestone.** No GitLab, sprints são **Iterations** (time-boxed, criadas
> numa *Iteration Cadence* no nível do grupo, que automatiza o agendamento a cada 1/2/3/4 semanas).
> **Milestones** ficam para **releases/versões**. Issues podem ter **iteration + milestone**. O
> Roadmap é alimentado pelas **datas dos Epics**. *(O `gitlab_loader.py` ainda não cria iterations —
> ver follow-up: configurar a cadence por squad e atribuir `iteration_id` às issues.)*

**Carga / sincronização (idempotente, match por título):**
```bash
python3 gitlab-migration/scripts/gitlab_loader.py --dry-run --only <app>   # simula
python3 gitlab-migration/scripts/gitlab_loader.py --only <app>             # cria
python3 gitlab-migration/scripts/gitlab_loader.py --update                 # sincroniza edições
```
> Editou um `.yaml`? Rode com `--update` para refletir no GitLab sem duplicar.

---

## Fase 6 — Ciclo de entrega: branches & ambientes (Trunk-Based / GitLab Flow)

> **Modelo:** Trunk-Based Development com promoção por ambiente (GitLab Flow) — branches curtas,
> integração contínua, lotes pequenos, gates automatizados. Escolhido por maximizar **qualidade e
> cadência de entrega** (DORA/Accelerate); **não** GitFlow (branches longas → mais conflito, menor
> desempenho de entrega).

```mermaid
flowchart LR
    F[feature|fix|chore/*] -->|MR + review + CI verde| MA[main]
    MA -->|auto| DEV[(DEV)]
    MA -->|tag vX.Y.Z · release-please| STG[(STAGE)]
    STG -->|aprovação manual| PRD[(PROD)]
    HF[hotfix/* off main] -->|fast-track| MA
```

| Branch / artefato | Vai para | Gatilho | Aprovação |
|---|---|---|---|
| `feature/*` `fix/*` `chore/*` | — (CI roda no MR) | abertura/push do MR | review ≥1 + CI verde + DoD |
| `main` | **DEV** | merge do MR (automático) | — (deploy contínuo) |
| tag `vX.Y.Z` | **STAGE** | release-please cria a tag | automático + smoke/UAT |
| promoção | **PROD** | job manual no pipeline | **protected environment + approval rule** |
| `hotfix/*` | main → STAGE → PROD | correção urgente a partir de `main` | fast-track + aprovação de prod |

- **`main` sempre entregável**; trabalho incompleto fica atrás de **feature flag** (sem branch longa).
- Branches curtas (**< 1–2 dias**). MR exige ≥1 aprovação, CI verde, DoD marcado, histórico linear.
- **Proteção (GitLab):** `main` protegida (sem push direto / sem force-push); `prod` é *protected
  environment* com *approval rule* (Premium).

## Fase 7 — Pipeline CI/CD no GitLab (dev · stage · prod)

GitLab **Environments** `dev` / `stage` / `prod` (cada um com sua URL). `.gitlab-ci.yml` de referência:

```yaml
stages: [validate, test, security, build, migrate, deploy, functional, smoke]

validate:   # ruff + mypy + eslint + tsc
test:       # pytest --cov-fail-under=70  +  vitest --coverage
security:   # trivy (HIGH,CRITICAL) + gitleaks + SAST
build:      # build + push da imagem para o registry
migrate:    # alembic upgrade head --sql  (dry-run)

deploy:dev:
  environment: { name: dev, url: https://...dev... }
  rules: [{ if: '$CI_COMMIT_BRANCH == "main"' }]               # contínuo
  script: helm upgrade --install <app> ... -n dev

functional:  # BDD/aceitação: pytest-bdd (API) + Playwright (E2E) contra o DEV real
  environment: { name: dev }
  needs: [deploy:dev]
  rules: [{ if: '$CI_COMMIT_BRANCH == "main"' }]
  # gate: STAGE só promove com este job verde

deploy:stage:
  environment: { name: stage, url: https://...stage... }
  rules: [{ if: '$CI_COMMIT_TAG =~ /^v\d+/' }]                 # no tag/release (após functional verde)
  script: helm upgrade --install <app> ... -n stage

deploy:prod:
  environment: { name: prod, url: https://...prod... }
  rules: [{ if: '$CI_COMMIT_TAG =~ /^v\d+/', when: manual }]   # aprovação obrigatória
  script: helm upgrade --install <app> ... -n prod

smoke:      # GET /health, /version, POST /auth/token ; helm rollback em falha
```

**Quality gates (todos blockers):** cobertura ≥70% (back+front) · Trivy HIGH/CRITICAL · gitleaks ·
SAST · migration dry-run · **`functional`/E2E verde (pós-DEV)** · smoke verde. **Rollback:**
`helm rollback` automático se o smoke falhar.

> **Pré-requisito:** este pipeline roda no **GitLab CI/CD** → exige os repositórios **no GitLab**
> (espelhar/migrar). Hoje o CI é GitHub Actions; este é o **alvo** (a implementação por repo +
> protected environments é uma etapa à parte).

## Estratégia de Testes (além do TDD)

TDD/unit é só a **base** da pirâmide — a entrega de negócio exige camadas **funcionais executáveis**:

| Camada | Prova | Ferramenta (nossa stack) |
|---|---|---|
| Unit (TDD) | regra pura (domain) | pytest · vitest |
| **Funcional de API** | request→regra→DB→response com **RLS/multi-tenant** e migrations reais | pytest + httpx + **Postgres efêmero (testcontainers)** + JWT mintado |
| **Contrato** | spokes ↔ Hub/master-data não quebram | schemathesis (OpenAPI) / Pact |
| **E2E / aceitação** | jornada do usuário ponta-a-ponta (login Hub → tela → API → banco) | **Playwright** contra a app rodando |

- **Aceite executável (BDD).** Os critérios de aceite do **RF do Epic viram cenários Gherkin** —
  `pytest-bdd` no backend, **Playwright** no frontend. Rastreabilidade **RF → cenário → resultado**;
  o Epic só é **entregue** quando seus cenários passam.
- **TDD ⟷ BDD (double-loop / outside-in).** O cenário **BDD é o loop externo** (aceitação, começa
  *vermelho*); o **loop interno é TDD unitário** (pytest/vitest sobre `domain`/`use_cases`) que você
  escreve até cada passo do cenário passar — repetindo o interno até o cenário ficar *verde*. Vínculo
  e rastreabilidade: **Epic → RF → `.feature` (tag `@epic-<slug>`) → step definitions → use case →
  unit tests**. Regra: comportamento de negócio não fecha sem **cenário BDD verde** *e* os
  **unit tests (TDD)** que o sustentam. Os `.feature` viram **documentação viva** (relatório de
  aceitação mostra cada RF verde/vermelho).
- **Onde roda.** Stage **`functional`** no pipeline, **após o deploy em DEV**, executando a suíte
  contra o DEV real. **DEV → STAGE exige `functional` verde.**
- *Follow-up: registrar **ADR "Estratégia de Testes"** e acrescentar a seção de testes à arquitetura
  do ecossistema (hoje só prevê TDD/unit) — wiki `Ecossistema/`.*

## Continuidade Planejamento → Repositório (spec handoff)

O Gherkin escrito pelo produto no Epic precisa **virar arquivo executável no repositório** e
permanecer rastreável nos dois sentidos:

```
PRODUTO (GitLab · Planner)                ENGENHARIA + Claude Code (repo)
Epic + RF + BDD (Gherkin)
   │  Claude lê o Epic (glab/API)
   ▼
 import_epic <iid> → tests/features/<slug>.feature   (tag @epic-<iid>)
                     + step definitions (pytest-bdd) + spec Playwright + código full-stack
   │                      │ feature/* → MR ("Related to &<iid>")
   │                      │ CI roda .feature → relatório (doc viva)
   ▼                      ▼
 comentário no Epic ◄──  resultado (verde/vermelho) + link do .feature/MR
```

**Regras de continuidade:**
1. **1 Epic → 1 `.feature`** (mesmo slug); tag **`@epic-<iid>`** liga código↔Epic; o Epic recebe link do `.feature`/MR (rastreabilidade bi-direcional).
2. **Fonte da verdade no handoff:** até o handoff o **Epic** é a fonte do Gherkin (produto); depois, o **`.feature` no repo** é a fonte executável (engenharia). Produto valida no MR/preview e em STAGE.
3. **Drift:** se o produto editar o BDD no Epic, `import_epic` re-roda → **diff** Epic↔`.feature` → **MR de reconciliação** (nunca sobrescreve em silêncio).
4. **CI fecha o ciclo:** relatório BDD publicado no MR e comentado no Epic; o Epic só fecha com cenários verdes.
5. **Lint de consistência:** todo `.feature` tem `@epic-<iid>` válido; todo Epic em desenvolvimento tem `.feature`.

**Ferramenta:** `import_epic.py` (GitLab API) extrai os blocos ```gherkin``` da descrição do Epic e
gera/atualiza o `.feature` + esqueleto de steps; o **Claude Code orquestra** (materializa, scaffolda,
abre MR linkando o Epic). É um **passo padrão da Fase 2**.

## Documentação viva do entregável → Base de Conhecimento (IA)

Último pilar: todo entregável gera **documentação de usuário viva**, que alimenta uma **base de
conhecimento consultável por IA** — fechando o ciclo *do requisito ao conhecimento*.

**Geração automática (a cada release verde):** `gen_user_docs` combina **Epic** (negócio/RF) +
**`.feature`** ("como usar", dos cenários BDD) + **screenshots do Playwright** (do E2E real) → um
**manual por Epic** com **frontmatter** (`app`, `epic_iid`, `version`, `bdd_feature`, `screenshots`,
`source_url`, `updated_at`) e **links diretos**: 🔗 Epic · 🔗 BDD(`.feature`) · 🖼 screenshot · 🏷 versão.

**Vira KB consultável por IA:** o manual é **fonte** do spoke **`inventia-knowledge`** (ver
`central-hub/docs/plano-inventia-knowledge.md`): ingest → chunk → embed (pgvector) → **RAG + MCP**.
A IA consulta via **MCP** (`tenant_id` do JWT · per-account + RLS · `page_size ≤ 100` · sem segredos)
e responde **grounded com citação** (Epic + BDD + screenshot + versão); **sem fonte recuperada →
abstém** (não inventa). Como o conteúdo nasce do **BDD que é o gate de aceitação**, a KB **reflete o
que está em produção** e se mantém viva (re-embed a cada release; versões antigas `deprecated`).

## Papel do Claude Code no ciclo

| Etapa | O que o Claude Code faz | Decisão humana |
|---|---|---|
| Requisitos (1–2) | estrutura RF/CR/RNF, aponta lacunas, mapeia impacto por app | prioriza / valida |
| Plano (3) | **plan mode** + revisão adversarial; alternativas e riscos | **aprova o plano** |
| Implementação | gera código **full-stack** (back + front) na `feature/*` | revisa |
| Teste local | roda testes/preview (CLAUDE.md passo 4) antes do commit | confirma |
| MR | abre MR via `glab` com DoD + `Closes #`; responde ao CI | — |
| Review | `/code-review` + `/security-review` no diff; corrige apontamentos | **aprova o MR** |
| Pós-merge | atualiza **wiki** + `backlog/<app>.yaml`; fecha issue com evidência | — |
| Deploy | acompanha o pipeline (`glab ci`), valida smoke em dev/stage | **aprova PROD** |

## Cadência de planejamento (versões · sprints · daily)

Planejamento em **três loops aninhados** (Versão ⊃ Sprints ⊃ Dailies) que **alimentam o fluxo de
entrega** — cada item do board percorre as Fases 6–7 até PROD:

- **Release / Versão** — **Milestone `vX.Y.Z`**. *Release planning* define **quais Epics entram na
  versão**; a versão **fecha** quando seus Epics chegam a PROD.
- **Sprint** — **Iteration (1–2 semanas)** numa *Iteration Cadence* do grupo. *Sprint planning* puxa
  Epics/issues da versão para a iteration; encerra com **review + retrospectiva**.
- **Backlog refinement / grooming** — ritual recorrente (≈ 1×/sprint) para **refinar os Epics/issues
  do backlog**: detalhar RF + cenários BDD, **fatiar**, estimar e priorizar **até ficarem *ready*
  (DoR)**. Alimenta o *sprint planning* — **só entra na sprint o que está *ready***.
- **Daily** — **standup (planning diária)**: acompanha o board (WIP), remove impedimentos e **puxa o
  próximo item** para o fluxo de entrega.

```
Release / Versão (Milestone vX.Y.Z)            ↺ por release: planeja os Epics
└─ Sprint (Iteration 1–2 sem)                  ↺ por sprint: planning + review/retro
   ├─ Backlog refinement / grooming            deixa itens *ready* (DoR) → alimenta o planning
   └─ Daily (standup)                          ↺ a cada dia: WIP + impedimentos
        │ puxa o próximo Epic/issue *ready*
        ▼  → Fluxo de entrega (Fases 6–7) → DEV → STAGE → PROD → incrementa a versão
```

## Convenções

**Estrutura GitLab:** `Invent Software / Invent Apps 2 / SQUAD {Plataforma | Doc Eletrônicos | Fiscal} / <projeto>`.
Epics vivem **no nível da SQUAD** (Premium não aninha epics) e o app é identificado pelo label `app::`.

**Labels (escopados, no grupo Invent Apps 2):**
`app::<nome>` · `tipo::{epico,requisito,tarefa}` · `status::{entregue,em-andamento,backlog}` ·
`area::{backend,frontend,infra,docs}` · `RF` · `RNF` · `CR`.

**Definition of Ready (antes de começar):**
- [ ] Requisitos (RF/CR/RNF) escritos e priorizados; critérios de aceite definidos.
- [ ] Plano validado com IA (escopo, decisões, impacto por app, verificação).
- [ ] Epic é um **entregável de negócio** com a fatia **back + front** identificada.

**Definição de Pronto (DoD):**
- [ ] **Full-stack funcional:** backend **e** frontend entregam o valor do epic ponta-a-ponta (um epic não fecha com só uma camada).
- [ ] CI verde: ruff + mypy + pytest (≥70%) + ESLint/tsc/vitest (≥70%) + Trivy + gitleaks + SAST + `alembic upgrade --sql` dry-run.
- [ ] `docs/` / ADR atualizados; **wiki do projeto** atualizada (Arquitetura/Técnico/Roadmap).
- [ ] Issue fechada com **evidência** (MR/commit) e critérios de aceite atendidos.
- [ ] **Testes funcionais/aceitação (BDD) verdes** cobrindo os critérios do RF do Epic (pytest-bdd + Playwright contra DEV).
- [ ] **Manual do usuário** gerado (Epic + BDD + screenshot) e **indexado na KB** (`inventia-knowledge`).
- [ ] Deploy em **DEV** ok (smoke verde).

**Critérios de promoção entre ambientes:**
- **DEV → STAGE:** tag de release criada; **suíte `functional`/E2E (BDD) verde** + smoke de dev verde; sem migrations pendentes.
- **STAGE → PROD:** smoke de stage verde + **UAT/validação de negócio** aprovada; sem regressões conhecidas; aprovação no *protected environment* `prod`; rollback ensaiado (`helm rollback`).

**Scripts (em `gitlab-migration/scripts/`):**
| Script | Função |
|---|---|
| `bootstrap.py` | cria SQUADs + projetos |
| `gitlab_loader.py` | cria/sincroniza labels + Epics + Issues a partir dos manifestos (`--update`, `--only`, `--dry-run`) |
| `gen_roadmap_pages.py` | gera as páginas Roadmap & Backlog das wikis |
| `publish_project_wiki.py <app>` | publica a wiki padronizada de um projeto |
| `publish_wiki_sections.py` | publica a arquitetura do ecossistema (1 página/seção) |
| `build_html.py` | gera o relatório `estrutura.html` (validação visual) |

**Padrão da wiki de cada projeto (8 páginas):**
`home` · `Arquitetura` · `Mapa-do-Sistema` · `Negócio-e-Funcional` · `Técnico` · `ADRs` · `ALM-e-CI` · `Roadmap-e-Backlog`.

---

## Nascimento de um projeto & distribuição do playbook

**Fonte da verdade:** `central-hub/docs/PLAYBOOK.md` (+ `playbook.html`), publicado também na
**wiki do central-hub** (página *Playbook*). Atualização sempre por **MR** (versionado).

**O playbook viaja com o template.** O gerador **Copier** (`inventia-app-template`) carrega
`template/docs/PLAYBOOK.md` e embute os **guardrails** no `template/CLAUDE.md.jinja`. Assim, todo
projeto **nasce** com o playbook em `docs/` e com os guardrails no seu `CLAUDE.md` — que o
**Claude Code lê automaticamente desde o primeiro requisito**.

**Dois planos — produto NÃO tem acesso ao repositório:**

| Plano | Quem | Acesso GitLab | Faz |
|---|---|---|---|
| **Produto** | equipe de produto | **Planner** (sem repo/código) | cria/gerencia **Epics, Issues, Iterations, Roadmap** |
| **Engenharia** | dev + Claude Code | Developer/Maintainer | repo, MRs, CI/CD, deploy |

O **artefato de handoff** é o **Epic de negócio com RF + cenários BDD**, criado pelo produto no GitLab.

**Onde o Planner começa — Modelo de Epic (RF + BDD).** Fonte versionada em
`central-hub/docs/templates/epico-negocio.md`; disponibilizado ao produto (que não tem repo) como:
(a) **página de wiki "Modelo de Epic"** no grupo, e (b) **issue description template**
(`.gitlab/issue_templates/epico-negocio.md`) que aparece na UI do GitLab ao criar uma issue/epic.

**Passo a passo (novo projeto):**
1. **Plataforma/Eng — bootstrap (uma vez):** `copier copy gh:maxlbrito/inventia-app-template <novo-app>`
   → repo nasce com `docs/PLAYBOOK.md` + `CLAUDE.md` (guardrails). Cabear CI/CD GitLab, environments
   dev/stage/prod, labels, branch/environment protegidos. Dar **Planner** ao produto.
2. **Produto (sem repo):** a partir do **Modelo de Epic**, cria os **Epics de negócio** no GitLab —
   cada um com **RF detalhado + cenários BDD** (Given/When/Then).
3. **Claude Code (com repo):** lê os guardrails do `CLAUDE.md`, conduz as Fases 1–7 e converte o Epic
   em backlog + testes funcionais (a partir dos cenários BDD) → MR → DEV → STAGE.
4. **Produto valida em STAGE (UAT):** sem repo, vê o app rodando + cenários BDD verdes; aprova → PROD.

**Propagação de atualizações do playbook:** edita a fonte no central-hub (MR) → sincroniza para o
template → **novos projetos já nascem atualizados**; **existentes** recebem via `copier update`.

## Início rápido — nova feature

1. Levante **RF/CR** (negócio) e **RNF** (técnico); registre decisões candidatas.
2. Escreva o plano e **valide com a IA** (loop) até "validado".
3. Atualize `wiki-projects/<app>/*.md` + ADR/`docs/`; publique a wiki (`publish_project_wiki.py`).
4. Adicione os épicos/requisitos/issues em `backlog/<app>.yaml` (com "o que será implementado" + aceite).
5. `gitlab_loader.py --update` → cria/sincroniza no GitLab; agrupe na **Iteration** (sprint) e marque a **Milestone** de release quando aplicável.
6. Execute sob ALM/CI; ao fechar a issue, **atualize a wiki** e registre evidência.

# Branches, CI e CD

Guia operacional do repositório `marciofairabr/django_app`.

## 1. Modelo de branches

| Branch | Papel | Recebe PR de |
|---|---|---|
| `desenvolvimento` | integração contínua | `feature/*`, `bugfix/*` |
| `homologacao` | release candidata | `desenvolvimento` |
| `producao` | release publicada | `homologacao` |

Temporárias: `feature/*`, `bugfix/*`, `hotfix/*`.

Fluxo normal:

```
feature/x -> desenvolvimento -> homologacao -> producao
```

Hotfix:

```
hotfix/x -> producao -> homologacao -> desenvolvimento
```

### Sobre a `main`

Enquanto a migração não for concluída, `main` continua sendo a branch padrão.
Depois do baseline commitado, escolha uma das opções e registre aqui:

- **A (recomendada)** — `main` passa a espelhar `producao` (fast-forward apenas).
- **B** — `producao` vira a branch padrão e `main` é arquivada.
- **C** — `main` é renomeada para `producao` (`git branch -m main producao`).

Nenhuma dessas ações foi executada.

## 2. Criar as branches (somente após o baseline)

```bash
git switch -c desenvolvimento
git push -u origin desenvolvimento

git switch -c homologacao
git push -u origin homologacao

git switch -c producao
git push -u origin producao
```

## 3. Proteções no GitHub (manual, na interface)

`Settings > Branches > Branch protection rules` ou `Rulesets`.

Para `desenvolvimento`, `homologacao` e `producao`:

- Require a pull request before merging
- Require status checks to pass: `Testes (SQLite)` e `Testes (PostgreSQL 16)`
- Require branches to be up to date before merging
- Do not allow force pushes
- Do not allow deletions

Adicional para `producao`:

- Require approvals: 1 a 2
- Restrict who can push
- Dismiss stale approvals on new commits

## 4. Environments (manual)

`Settings > Environments`:

| Environment | Required reviewers | Uso |
|---|---|---|
| `homologacao` | opcional (recomendado 1) | deploy automático após push |
| `producao` | **obrigatório** (1 a 2) | deploy só após aprovação |

Secrets por environment (mesmos nomes, valores diferentes):

| Secret | Descrição |
|---|---|
| `DEPLOY_HOST` | host SSH do servidor |
| `DEPLOY_USER` | usuário SSH |
| `DEPLOY_SSH_KEY` | chave privada SSH (sem passphrase ou com agente) |
| `DEPLOY_PATH` | diretório do projeto no servidor (ex.: `/opt/app`) |
| `HEALTHCHECK_URL` | URL pública de `/health/` |
| `GHCR_USER` | usuário/organização do GHCR |
| `GHCR_PULL_TOKEN` | PAT com `read:packages` para o servidor baixar a imagem |

Variable opcional por environment: `HEALTHCHECK_URL` (usada na URL do deploy).

Nunca reutilize os mesmos valores entre homologação e produção.

## 5. Variáveis no servidor

O arquivo `.env` do servidor precisa conter, no mínimo:

```dotenv
DEBUG=False
SECRET_KEY=<chave longa e aleatória>
ALLOWED_HOSTS=seudominio.com
CSRF_TRUSTED_ORIGINS=https://seudominio.com
POSTGRES_DB=appdb
POSTGRES_USER=appuser
POSTGRES_PASSWORD=<senha forte>
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
LDAP_ADMIN_PASSWORD=<senha forte>
DJANGO_IMAGE=ghcr.io/marciofairabr/django_app
IMAGE_TAG=<sha em execução>
```

O `docker compose` interpola essas variáveis e falha explicitamente quando
`SECRET_KEY`, `POSTGRES_PASSWORD` ou `LDAP_ADMIN_PASSWORD` estiverem ausentes.

## 6. Pipeline

### CI — `.github/workflows/ci.yml`

Dispara em PR e push para as três branches.

- instala dependências;
- bloqueia `.env` versionado;
- `manage.py check`;
- `makemigrations --check --dry-run`;
- `migrate`;
- testes com cobertura (piso de 40%);
- auditoria de dependências (`pip-audit`);
- job adicional com PostgreSQL 16.

### CD homologação — `deploy-homologacao.yml`

Push em `homologacao` → testes → build/push da imagem com tag SHA →
deploy no environment `homologacao`.

### CD produção — `deploy-producao.yml`

Push em `producao` (isto é, PR aprovado) → testes → build/push →
**pausa aguardando aprovação** do environment `producao` → deploy.

### Rollback — `rollback.yml`

`workflow_dispatch` com `image_tag` (SHA) e `ambiente`. Reaplica a imagem
anterior sem rebuild e valida o healthcheck.

## 7. O que o deploy remoto faz

`scripts/deploy_remote.sh <tag>`:

1. carrega o `.env` do servidor;
2. gera backup `backups/db-<data>-<tag>.sql.gz` via `pg_dump`;
3. mantém os 10 backups mais recentes;
4. `docker compose pull` + `up -d --no-build`;
5. healthcheck com até 36 tentativas (5s);
6. em falha, reaplica a tag anterior automaticamente;
7. grava a tag ativa em `.current_tag`.

Rollback manual de emergência no servidor:

```bash
cd /opt/app
cat .current_tag          # tag atual
IMAGE_TAG=<sha-anterior> docker compose up -d --no-build
curl -fsS http://127.0.0.1:8000/health/
```

## 8. Primeiro baseline (pendente de aprovação)

O remoto ainda não contém os 9 apps, templates e workflows atuais.
Antes de criar as branches:

```bash
git status
git add -A
git commit -m "chore: baseline do projeto completo"
git push origin main
```

## 9. Segredos expostos no histórico

`.env-dev` e `.env-prod` estão versionados. Depois de rotacionar as chaves:

```bash
git rm --cached .env-dev .env-prod
git commit -m "chore: remove arquivos de ambiente do versionamento"
```

A remoção do histórico (`git filter-repo`) exige janela de manutenção e
autorização explícita — não foi executada.

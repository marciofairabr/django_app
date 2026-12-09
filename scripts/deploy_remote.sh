#!/usr/bin/env bash
# Deploy remoto com backup, healthcheck e rollback automático.
#
# Uso (executado no servidor pelo GitHub Actions):
#   ./scripts/deploy_remote.sh <image_tag>
#
# Variáveis esperadas no ambiente (vindas do .env do servidor ou do workflow):
#   DEPLOY_PATH        diretório do projeto no servidor
#   HEALTHCHECK_URL    URL usada para validar o deploy
#   POSTGRES_USER      usuário do banco (para o backup)
#   POSTGRES_DB        nome do banco (para o backup)
#   DJANGO_IMAGE       imagem base (ex.: ghcr.io/org/django_app)
#   HEALTHCHECK_RETRIES, HEALTHCHECK_INTERVAL (opcionais)

set -euo pipefail

NEW_TAG="${1:-}"
if [ -z "$NEW_TAG" ]; then
    echo "ERRO: informe a tag da imagem (ex.: SHA do commit)." >&2
    exit 1
fi

DEPLOY_PATH="${DEPLOY_PATH:-/opt/app}"
HEALTHCHECK_URL="${HEALTHCHECK_URL:-http://127.0.0.1:8000/health/}"
RETRIES="${HEALTHCHECK_RETRIES:-36}"
INTERVAL="${HEALTHCHECK_INTERVAL:-5}"

cd "$DEPLOY_PATH"

if [ -f .env ]; then
    set -a
    # shellcheck disable=SC1091
    . ./.env
    set +a
fi

PREVIOUS_TAG=""
if [ -f .current_tag ]; then
    PREVIOUS_TAG="$(cat .current_tag)"
fi

echo "==> Deploy da tag: $NEW_TAG (anterior: ${PREVIOUS_TAG:-nenhuma})"

# ---------------------------------------------------------------------------
# 1. Backup do banco antes de qualquer alteração
# ---------------------------------------------------------------------------
mkdir -p backups
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_FILE="backups/db-${STAMP}-${NEW_TAG}.sql.gz"

if docker compose ps --status running --services 2>/dev/null | grep -qx postgres; then
    echo "==> Gerando backup do banco em $BACKUP_FILE"
    if ! docker compose exec -T postgres \
        pg_dump -U "${POSTGRES_USER:-appuser}" "${POSTGRES_DB:-appdb}" \
        | gzip > "$BACKUP_FILE"; then
        echo "ERRO: falha no backup do banco. Deploy abortado." >&2
        exit 1
    fi
else
    echo "==> Postgres não está rodando; backup ignorado."
fi

# Mantém apenas os 10 backups mais recentes.
ls -1t backups/db-*.sql.gz 2>/dev/null | tail -n +11 | xargs -r rm -f

# ---------------------------------------------------------------------------
# 2. Aplicar a nova imagem
# ---------------------------------------------------------------------------
export IMAGE_TAG="$NEW_TAG"
docker compose pull
docker compose up -d --no-build --remove-orphans

# ---------------------------------------------------------------------------
# 3. Healthcheck com retries
# ---------------------------------------------------------------------------
echo "==> Healthcheck em $HEALTHCHECK_URL"
healthy=""
for i in $(seq 1 "$RETRIES"); do
    if curl -fsS --max-time 5 "$HEALTHCHECK_URL" >/dev/null 2>&1; then
        healthy="yes"
        break
    fi
    echo "    tentativa $i/$RETRIES..."
    sleep "$INTERVAL"
done

if [ -z "$healthy" ]; then
    echo "ERRO: healthcheck falhou. Iniciando rollback." >&2
    if [ -n "$PREVIOUS_TAG" ]; then
        export IMAGE_TAG="$PREVIOUS_TAG"
        docker compose up -d --no-build --remove-orphans
        echo "==> Rollback aplicado para $PREVIOUS_TAG" >&2
    else
        echo "AVISO: não há tag anterior para rollback." >&2
    fi
    exit 1
fi

# ---------------------------------------------------------------------------
# 4. Registrar a tag que está no ar
# ---------------------------------------------------------------------------
echo "$NEW_TAG" > .current_tag
echo "==> Deploy concluído com sucesso: $NEW_TAG"
echo "==> Backup: $BACKUP_FILE"

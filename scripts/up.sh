#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [ -f .env ]; then
  echo "[up] .env existente, reaproveitando segredos"
else
  echo "[up] gerando segredos novos"
  {
    echo "MQTT_USER=clinsense"
    echo "MQTT_PASS=$(openssl rand -base64 24 | tr -dc 'A-Za-z0-9' | cut -c1-24)"
    echo "MINIO_ROOT_USER=clinsense$(openssl rand -hex 3)"
    echo "MINIO_ROOT_PASSWORD=$(openssl rand -base64 32 | tr -dc 'A-Za-z0-9' | cut -c1-28)"
    echo "LOCALSTACK_AUTH_TOKEN=${LOCALSTACK_AUTH_TOKEN:-}"
  } > .env
  chmod 600 .env
fi

set -a; . ./.env; set +a

if [ -z "${LOCALSTACK_AUTH_TOKEN}" ]; then
  echo "[up] ERRO: LOCALSTACK_AUTH_TOKEN vazio." >&2
  echo "[up] Gere um token gratuito em https://app.localstack.cloud/settings/auth-tokens" >&2
  echo "[up] e grave no .env desta pasta: LOCALSTACK_AUTH_TOKEN=seu_token" >&2
  exit 1
fi

mkdir -p infra/mosquitto .localstack

cat > infra/mosquitto/mosquitto.conf <<'CONF'
user root
listener 1883
allow_anonymous false
password_file /mosquitto/config/passwd
persistence true
persistence_location /mosquitto/data/
log_dest stdout
CONF

if [ ! -f infra/mosquitto/passwd ]; then
  MSYS_NO_PATHCONV=1 docker run --rm -v "$PWD/infra/mosquitto:/cfg" --entrypoint mosquitto_passwd \
    eclipse-mosquitto:2 -b -c /cfg/passwd "$MQTT_USER" "$MQTT_PASS"
  echo "[up] password file criado"
else
  echo "[up] password file mantido"
fi

docker compose up -d --wait

echo "[up] aguardando MinIO na porta 9000"
for i in $(seq 1 60); do
  if (exec 3<>/dev/tcp/127.0.0.1/9000) 2>/dev/null; then
    exec 3>&-
    echo "[up] MinIO respondendo"
    break
  fi
  sleep 1
done

docker compose ps

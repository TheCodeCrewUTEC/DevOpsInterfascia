#!/usr/bin/env bash
# Da de alta a Google como proveedor de identidad del realm interfascia.
#
# realm-interfascia.json ya trae el proveedor, pero Keycloak solo importa el
# realm cuando todavía no existe. Este script aplica lo mismo sobre el realm
# que ya está en la base.
#
# Antes, en Google Cloud (APIs y servicios → Credenciales → ID de cliente OAuth,
# tipo Aplicación web), el URI de redirección autorizado tiene que ser:
#   http://localhost:8080/realms/interfascia/broker/google/endpoint
#
# Uso (desde la raíz del repo, con el contenedor levantado y las variables en .env):
#   bash keycloak/configurar-google.sh

set -euo pipefail

CONTENEDOR="${KEYCLOAK_CONTAINER:-interfascia-keycloak}"
R=interfascia
CFG=/tmp/kcadm-google.config

kc() {
  docker exec -i "$CONTENEDOR" /opt/keycloak/bin/kcadm.sh "$@" --config "$CFG"
}

echo "Autenticando en Keycloak..."
docker exec -i "$CONTENEDOR" bash -c '
  /opt/keycloak/bin/kcadm.sh config credentials \
    --server http://localhost:8080 --realm master \
    --user "$KC_BOOTSTRAP_ADMIN_USERNAME" \
    --password "$KC_BOOTSTRAP_ADMIN_PASSWORD" \
    --config '"$CFG"' >/dev/null
'

if ! docker exec -i "$CONTENEDOR" bash -c '[ -n "${GOOGLE_CLIENT_ID:-}" ] && [ -n "${GOOGLE_CLIENT_SECRET:-}" ]'; then
  if kc get "identity-provider/instances/google" -r "$R" >/dev/null 2>&1; then
    echo "Faltan GOOGLE_CLIENT_ID o GOOGLE_CLIENT_SECRET: desactivo el botón de Google."
    kc update "identity-provider/instances/google" -r "$R" -s enabled=false >/dev/null
  else
    echo "Faltan GOOGLE_CLIENT_ID o GOOGLE_CLIENT_SECRET en el contenedor."
    echo "Agregalas al .env, recreá keycloak y volvé a correr este script."
  fi
  docker exec -i "$CONTENEDOR" rm -f "$CFG"
  exit 0
fi

echo "Configurando el proveedor Google..."
# El id y el secreto se leen dentro del contenedor para no dejarlos en la línea de comandos del host.
docker exec -i "$CONTENEDOR" bash -c '
  set -euo pipefail
  existe=0
  /opt/keycloak/bin/kcadm.sh get identity-provider/instances/google -r '"$R"' --config '"$CFG"' >/dev/null 2>&1 && existe=1
  json=$(cat <<EOF
{
  "alias": "google",
  "displayName": "Google",
  "providerId": "google",
  "enabled": true,
  "trustEmail": true,
  "storeToken": false,
  "linkOnly": false,
  "hideOnLogin": false,
  "firstBrokerLoginFlowAlias": "primer-ingreso-google",
  "config": {
    "clientId": "$GOOGLE_CLIENT_ID",
    "clientSecret": "$GOOGLE_CLIENT_SECRET",
    "defaultScope": "openid email profile",
    "syncMode": "IMPORT",
    "guiOrder": "1",
    "prompt": "select_account",
    "useJwksUrl": "true"
  }
}
EOF
)
  if [ "$existe" -eq 1 ]; then
    printf "%s" "$json" | /opt/keycloak/bin/kcadm.sh update identity-provider/instances/google -r '"$R"' --config '"$CFG"' -f -
  else
    printf "%s" "$json" | /opt/keycloak/bin/kcadm.sh create identity-provider/instances -r '"$R"' --config '"$CFG"' -f -
  fi
'

docker exec -i "$CONTENEDOR" rm -f "$CFG"
echo "Listo. En el login de Keycloak aparece «Continuar con Google»."
echo "URI de redirección en Google Cloud: http://localhost:8080/realms/interfascia/broker/google/endpoint"

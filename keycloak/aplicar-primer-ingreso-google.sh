#!/bin/sh
set -eu
kcadm() { /opt/keycloak/bin/kcadm.sh "$@" --config /tmp/kcadm.config; }
kcadm config credentials --server http://localhost:8080 --realm master \
  --user "$KC_BOOTSTRAP_ADMIN_USERNAME" --password "$KC_BOOTSTRAP_ADMIN_PASSWORD" >/dev/null

R=interfascia
if ! kcadm get authentication/flows/primer-ingreso-google -r "$R" >/dev/null 2>&1; then
  kcadm create authentication/flows -r "$R" \
    -s alias=primer-ingreso-google \
    -s description="Si el correo de Google ya tiene cuenta, la vincula. Si no, pide el perfil." \
    -s providerId=basic-flow -s topLevel=true -s builtIn=false
  kcadm create authentication/flows/primer-ingreso-google/executions/flow -r "$R" \
    -s alias=primer-ingreso-google-existente \
    -s description="El correo ya pertenece a un usuario." \
    -s provider=basic-flow -s type=basic-flow
  kcadm create authentication/flows/primer-ingreso-google/executions/flow -r "$R" \
    -s alias=primer-ingreso-google-nuevo \
    -s description="No hay cuenta con ese correo." \
    -s provider=basic-flow -s type=basic-flow
  kcadm create authentication/flows/primer-ingreso-google-existente/executions/execution -r "$R" \
    -s provider=idp-detect-existing-broker-user
  kcadm create authentication/flows/primer-ingreso-google-existente/executions/execution -r "$R" \
    -s provider=idp-auto-link
  kcadm create authentication/flows/primer-ingreso-google-nuevo/executions/execution -r "$R" \
    -s provider=idp-review-profile
  kcadm create authentication/flows/primer-ingreso-google-nuevo/executions/execution -r "$R" \
    -s provider=idp-create-user-if-unique
fi

exigir() {
  flujo="$1"
  proveedor="$2"
  requisito="$3"
  kcadm get "authentication/flows/${flujo}/executions" -r "$R" > /tmp/execuciones.json
  id=""
  candidato=""
  while IFS= read -r linea; do
    case "$linea" in
      *'"id" :'*)
        candidato=$(printf '%s' "$linea" | sed 's/.*"id" : "\([^"]*\)".*/\1/')
        ;;
      *'"providerId" :'*|*' "displayName" :'*)
        valor=$(printf '%s' "$linea" | sed 's/.* : "\([^"]*\)".*/\1/')
        if [ "$valor" = "$proveedor" ]; then
          id=$candidato
          break
        fi
        ;;
    esac
  done < /tmp/execuciones.json
  if [ -z "$id" ]; then
    echo "No encontre $proveedor en $flujo" >&2
    exit 1
  fi
  kcadm update "authentication/flows/${flujo}/executions" -r "$R" -b "{\"id\":\"$id\",\"requirement\":\"$requisito\"}"
  echo "$flujo $proveedor $requisito"
}

exigir primer-ingreso-google primer-ingreso-google-existente ALTERNATIVE
exigir primer-ingreso-google primer-ingreso-google-nuevo ALTERNATIVE
exigir primer-ingreso-google-existente idp-detect-existing-broker-user REQUIRED
exigir primer-ingreso-google-existente idp-auto-link REQUIRED
exigir primer-ingreso-google-nuevo idp-review-profile REQUIRED
exigir primer-ingreso-google-nuevo idp-create-user-if-unique REQUIRED

kcadm update identity-provider/instances/google -r "$R" -s firstBrokerLoginFlowAlias=primer-ingreso-google
echo LISTO

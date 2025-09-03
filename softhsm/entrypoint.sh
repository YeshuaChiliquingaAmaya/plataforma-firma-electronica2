#!/bin/bash
set -e

TOKEN_INIT_FLAG="/var/lib/softhsm/tokens/token_initialized"

if [ ! -f "$TOKEN_INIT_FLAG" ]; then
  echo ">>> Iniciando token de SoftHSM por primera vez..."

  softhsm2-util --init-token --slot 0 --label "signing-token" \
    --so-pin "${SO_PIN}" --pin "${USER_PIN}"

  echo ">>> Token inicializado. Generando par de claves RSA 2048..."
  
  # Usamos la herramienta pkcs11-tool para generar una clave directamente en el HSM.
  # Es necesario instalar 'opensc' para tener esta herramienta.
  pkcs11-tool --module /usr/lib/x86_64-linux-gnu/softhsm/libsofthsm2.so \
    --login --pin "${USER_PIN}" \
    --keypairgen --key-type rsa:2048 --label "signing-key" --id 01

  touch "$TOKEN_INIT_FLAG"
  echo ">>> Par de claves generado. Inicialización completa."
else
  echo ">>> El token de SoftHSM ya existe, no se necesita inicialización."
fi

exec "$@"
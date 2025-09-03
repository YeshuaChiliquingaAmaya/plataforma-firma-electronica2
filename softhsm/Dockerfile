# Usar una imagen base de Debian (bullseye-slim es pequeña y estable).
FROM debian:bullseye-slim

# Instalar dependencias:
# - softhsm2: El propio HSM de software.
# - openssl: Una herramienta útil para tareas criptográficas que podríamos necesitar.
# - procps: Contiene 'ps', necesario para que 'tail' funcione correctamente en el CMD.
# - opensc: Proporciona herramientas de cliente para tarjetas inteligentes y tokens PKCS#11,
#           incluyendo la muy útil 'pkcs11-tool'.
RUN apt-get update && apt-get install -y \
    softhsm2 \
    openssl \
    procps \
    opensc \
    && rm -rf /var/lib/apt/lists/*

# Crear el directorio donde SoftHSM guardará sus tokens (almacenes de claves).
RUN mkdir -p /var/lib/softhsm/tokens

# Copiar nuestro script de inicialización
COPY entrypoint.sh /entrypoint.sh

# Darle permisos de ejecución al script.
RUN chmod +x /entrypoint.sh

# Establecer nuestro script como el punto de entrada.
ENTRYPOINT ["/entrypoint.sh"]

# El comando por defecto para mantener el contenedor corriendo.
CMD ["tail", "-f", "/dev/null"]
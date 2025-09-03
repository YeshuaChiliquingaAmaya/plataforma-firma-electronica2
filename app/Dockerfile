# Usar una imagen oficial de Python. La versión 3.9 es una base sólida y moderna.
FROM python:3.9-slim

# === SECCIÓN MODIFICADA ===
# Antes de instalar los paquetes de Python, instalamos las herramientas
# necesarias para COMPILAR PyKCS11 y la PROPIA LIBRERÍA de SoftHSM.
RUN apt-get update && apt-get install -y \
    build-essential \
    swig \
    softhsm2 \
    && rm -rf /var/lib/apt/lists/*

# Establecer el directorio de trabajo dentro del contenedor.
WORKDIR /code

# Copiar primero el archivo de dependencias.
COPY ./requirements.txt /code/requirements.txt

# Instalar las dependencias de Python.
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# Ahora, copiar todo el resto del código de nuestra aplicación al contenedor.
COPY ./ /code/

# El comando que se ejecutará cuando el contenedor inicie.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
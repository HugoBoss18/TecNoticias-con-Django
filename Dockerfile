# Imagen base
FROM python:3.12-slim

# Variables de entorno
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Librerías del sistema para compilar mysqlclient (conector de MariaDB)
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential default-libmysqlclient-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Usuario con el mismo UID/GID que el de WSL: lo que se cree desde el contenedor
# (migraciones, archivos subidos) queda a tu nombre y no de root.
ARG UID=1000
ARG GID=1000
RUN groupadd -g ${GID} app && useradd -m -u ${UID} -g ${GID} app

# Carpeta de trabajo
WORKDIR /code

# Dependencias
COPY ./requirements.txt .
RUN pip install -r requirements.txt

# Código del proyecto
COPY . .

USER app

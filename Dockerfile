# 1. Imagen base de Python (La "plantilla" de tu entorno)
FROM python:3.11-slim

# 2. Directorio de trabajo dentro del contenedor
WORKDIR /app

# 3. Instalamos dependencias del sistema para PostgreSQL
# Esto es necesario para que Python pueda "hablar" con la DB
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 4. Instalamos las librerías que exige el Nivel 1
# Pandas para datos y SQLAlchemy para conectar con SQL
RUN pip install --no-cache-dir pandas sqlalchemy psycopg2-binary

# 5. Mantenemos el contenedor encendido para poder entrar después
CMD ["tail", "-f", "/dev/null"]


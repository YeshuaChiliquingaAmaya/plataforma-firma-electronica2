import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Leemos la URL de conexión a la base de datos desde las variables de entorno
# que definimos en docker-compose.yml.
DATABASE_URL = os.getenv("DATABASE_URL")

# El "engine" es el punto de entrada principal de SQLAlchemy a la base de datos.
# Se encarga de manejar la conexión real.
engine = create_engine(DATABASE_URL)

# Cada instancia de SessionLocal será una sesión de base de datos.
# Esta es la que usaremos en nuestros endpoints para interactuar con la BD.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Creamos una clase Base. Nuestras clases de modelo (las tablas) heredarán de esta clase.
Base = declarative_base()
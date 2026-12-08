import os
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

DATA_RAW_DIR = Path(os.getenv("DATA_RAW_DIR", "./data/raw"))

# 1. Comprobamos si el secreto de la nube está disponible
if hasattr(st, "secrets") and "database" in st.secrets and "url" in st.secrets["database"]:
    DB_URL = st.secrets["database"]["url"]
    print("✅ Conectado a la base de datos en la nube.")
else:
    # 2. Si no, usamos los datos locales del .env
    print("⚠️ Usando configuración de base de datos local.")
    PG = {
        "host": os.getenv("PG_HOST", "localhost"),
        "port": int(os.getenv("PG_PORT", "5434")),
        "db": os.getenv("PG_DB", "sugeridor"),
        "user": os.getenv("PG_USER", "postgres"),
        "password": os.getenv("PG_PASSWORD", "postgres"),
    }
    DB_URL = f"postgresql+psycopg2://{PG['user']}:{PG['password']}@{PG['host']}:{PG['port']}/{PG['db']}"

def get_engine():
    # Aseguramos que la URL use el driver correcto para SQLAlchemy
    if DB_URL.startswith("postgres://"):
        DB_URL = DB_URL.replace("postgres://", "postgresql+psycopg2://", 1)
    elif DB_URL.startswith("postgresql://") and "+psycopg2" not in DB_URL:
        DB_URL = DB_URL.replace("postgresql://", "postgresql+psycopg2://", 1)
        
    return create_engine(DB_URL, future=True)
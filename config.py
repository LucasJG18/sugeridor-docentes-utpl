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
else:
    # 2. Si no, usamos los datos locales del .env
    PG = {
        "host": os.getenv("PG_HOST", "localhost"),
        "port": int(os.getenv("PG_PORT", "5434")),
        "db": os.getenv("PG_DB", "sugeridor"),
        "user": os.getenv("PG_USER", "postgres"),
        "password": os.getenv("PG_PASSWORD", "postgres"),
    }
    DB_URL = f"postgresql+psycopg2://{PG['user']}:{PG['password']}@{PG['host']}:{PG['port']}/{PG['db']}"

def get_engine():
    # 🔥 EL FIX: Usamos una variable local auxiliar (_db_url)
    _db_url = DB_URL
    
    # Aseguramos que la URL use el driver correcto para SQLAlchemy
    if _db_url.startswith("postgres://"):
        _db_url = _db_url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif _db_url.startswith("postgresql://") and "+psycopg2" not in _db_url:
        _db_url = _db_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        
    return create_engine(_db_url, future=True)
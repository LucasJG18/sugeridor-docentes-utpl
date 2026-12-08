import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

# Rutas
DATA_RAW_DIR = Path(os.getenv("DATA_RAW_DIR", "./data/raw"))

# Archivos
F_GRADOS = DATA_RAW_DIR / "grados.xlsx"
F_EXPERIENCIA = DATA_RAW_DIR / "experiencia.xlsx"
F_LISTADO = DATA_RAW_DIR / "listado.xlsx"

# DB
PG = {
    "host": os.getenv("PG_HOST", "localhost"),
    "port": int(os.getenv("PG_PORT", "5433")),
    "db": os.getenv("PG_DB", "sugeridor"),
    "user": os.getenv("PG_USER", "postgres"),
    "password": os.getenv("PG_PASSWORD", "postgres"),
}

# Intentamos con psycopg2 (funciona en la mayoría de casos)
DB_URL = (
    f"postgresql+psycopg2://{PG['user']}:{PG['password']}"
    f"@{PG['host']}:{PG['port']}/{PG['db']}"
)

def get_engine():
    return create_engine(DB_URL, future=True)
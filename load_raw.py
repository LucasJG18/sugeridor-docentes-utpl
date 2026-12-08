"""Carga los xlsx a tablas raw en Postgres, con los fixes validados."""
from config import get_engine, F_GRADOS, F_EXPERIENCIA, F_LISTADO
import pandas as pd


def load_grados(engine):
    df = pd.read_excel(F_GRADOS, header=2)   # fix header fila 3
    df.to_sql("raw_grados", engine, if_exists="replace", index=False)
    print(f"raw_grados: {len(df)} filas")


def load_experiencia(engine):
    df = pd.read_excel(F_EXPERIENCIA)
    df.to_sql("raw_experiencia", engine, if_exists="replace", index=False)
    print(f"raw_experiencia: {len(df)} filas")


def load_listado(engine):
    df = pd.read_excel(F_LISTADO)
    df.to_sql("raw_listado", engine, if_exists="replace", index=False)
    print(f"raw_listado: {len(df)} filas")


if __name__ == "__main__":
    engine = get_engine()
    load_grados(engine)
    load_experiencia(engine)
    load_listado(engine)
    print("✅ Carga raw completa")
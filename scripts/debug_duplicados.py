import pandas as pd
from sqlalchemy import text
from config import get_engine

engine = get_engine()
nombre = 'ALVAREZ SALAMEA FANNY IRENE'

with engine.connect() as conn:
    print("=== 1. REVISANDO LA DIMENSIÓN DOCENTE ===")
    query_dim = text(f"SELECT cedula, nombre, dedicacion FROM dim_docente WHERE nombre ILIKE '%{nombre}%'")
    print(pd.read_sql(query_dim, conn))

    print("\n=== 2. REVISANDO LA VISTA FINAL ===")
    query_vista = text(f"SELECT cedula, docente, dedicacion, afinidad, ciclos_dictados FROM vw_sugerencia_docente WHERE docente ILIKE '%{nombre}%'")
    print(pd.read_sql(query_vista, conn))
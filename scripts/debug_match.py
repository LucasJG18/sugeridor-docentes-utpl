import pandas as pd
from rapidfuzz import process, fuzz

# Leemos directo de los Excel en crudo
df_grados = pd.read_excel('data/raw/grados.xlsx', header=2)
df_lis = pd.read_excel('data/raw/listado.xlsx')

print("=== ÁREAS DE CONOCIMIENTO (Títulos) ===")
areas_titulos = df_grados['Área de conocimiento'].dropna().unique()
for a in areas_titulos:
    print(f"- {a}")

print("\n=== CAMPOS AMPLIOS UNESCO (Asignaturas) ===")
campos_asignaturas = df_lis['CAMPO AMPLIO'].dropna().unique()
for c in campos_asignaturas:
    print(f"- {c}")

print("\n=== INTENTO DE FUZZY MATCHING ===")
for area in areas_titulos:
    # Buscamos el campo UNESCO más parecido
    match = process.extractOne(str(area), [str(c) for c in campos_asignaturas], scorer=fuzz.token_sort_ratio)
    print(f"'{area}' -> '{match[0]}' (Score: {match[1]}%)")
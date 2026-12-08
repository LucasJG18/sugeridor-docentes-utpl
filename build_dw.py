import pandas as pd
import re
import unicodedata
from sqlalchemy import text
from rapidfuzz import process, fuzz
from config import get_engine

def norm_text(s):
    if pd.isna(s): return ""
    s = str(s).upper()
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    return re.sub(r'[^A-Z0-9 ]', '', s).strip()

def clean_ced(x):
    if pd.isna(x): return None
    s = str(x).strip()
    if s.endswith('.0'): s = s[:-2]
    
    # 1. Si contiene letras, es pasaporte/extranjero. No tocar.
    if not s.isdigit():
        return s.upper() # Estandarizamos a mayúsculas (ej. 'ac315663' -> 'AC315663')
    
    # 2. Si es numérico y tiene 9 dígitos, es una cédula a la que se le perdió el cero
    if len(s) == 9:
        s = s.zfill(10)
    
    # 3. Si tiene 10 dígitos, verificar si es una cédula ecuatoriana válida
    if len(s) == 10:
        # Validación básica de provincia (01-24) y tercer dígito (0-5)
        provincia = int(s[:2])
        tercer_digito = int(s[2])
        if 1 <= provincia <= 24 and 0 <= tercer_digito <= 5:
            # Algoritmo Módulo 10 para el dígito verificador
            coeficientes = [2, 1, 2, 1, 2, 1, 2, 1, 2]
            suma = 0
            for i in range(9):
                producto = int(s[i]) * coeficientes[i]
                if producto >= 10:
                    producto -= 9
                suma += producto
            
            residuo = suma % 10
            digito_verificador = 0 if residuo == 0 else 10 - residuo
            
            if digito_verificador == int(s[9]):
                return s # Cédula ecuatoriana válida
    
    # 4. Si no pasó la validación (ej. RUC antiguo, cédula de otra región), lo dejamos tal cual
    return s

def parse_periodo(p):
    raw = str(p).strip()
    if raw.startswith('PE'):
        match = re.search(r'(\d{4})', raw)
        year = int(match.group(1)) if match else 0
        return raw, year, 4, True
    match = re.search(r'([A-Z]{3})/(\d{4})', raw)
    if match:
        mes, year = match.group(1), int(match.group(2))
        orden = 1 if mes in ['ABR', 'ENE', 'MAY'] else 2 if mes in ['OCT', 'SEP'] else 3
        return raw, year, orden, False
    return raw, 0, 0, False

def main():
    engine = get_engine()

    print("1. Aplicando schema.sql...")
    with open("sql/schema.sql", "r", encoding="utf-8") as f:
        sql = f.read()
    with engine.begin() as conn:
        conn.execute(text(sql))

    print("2. Leyendo tablas raw...")
    df_grados = pd.read_sql("SELECT * FROM raw_grados", engine)
    df_exp = pd.read_sql("SELECT * FROM raw_experiencia", engine)
    df_lis = pd.read_sql("SELECT * FROM raw_listado", engine)

    # --- DIM DOCENTE ---
    print("3. Construyendo dim_docente...")
    
    # 1. Extraemos Grados (Prioridad 1)
    doc_grados = df_grados[['Cédula', 'Nombre', 'Apellido', 'Estado', 'Modalidad contractual']].copy()
    doc_grados['nombre'] = doc_grados['Apellido'].fillna('') + ' ' + doc_grados['Nombre'].fillna('')
    doc_grados = doc_grados.rename(columns={'Cédula': 'cedula', 'Estado': 'estado', 'Modalidad contractual': 'dedicacion'})
    doc_grados = doc_grados[['cedula', 'nombre', 'estado', 'dedicacion']]
    doc_grados['prioridad'] = 1

    # 2. Extraemos Experiencia (Prioridad 2)
    doc_exp = df_exp[['Identificación del docente', 'Nombres del docente']].copy()
    doc_exp = doc_exp.rename(columns={'Identificación del docente': 'cedula', 'Nombres del docente': 'nombre'})
    doc_exp['estado'] = 'DESCONOCIDO'
    doc_exp['dedicacion'] = 'No registrada'
    doc_exp['prioridad'] = 2

    # 3. Unimos TODO primero
    dim_docente = pd.concat([doc_grados, doc_exp])
    
    # 4. LIMPIAMOS LAS CÉDULAS (con la nueva función)
    dim_docente['cedula'] = dim_docente['cedula'].apply(clean_ced)
    
    # 5. Eliminamos nulos y duplicados REALES (ahora que '102549490' y '0102549490' son iguales)
    dim_docente = dim_docente.dropna(subset=['cedula'])
    dim_docente = dim_docente.sort_values('prioridad').drop_duplicates(subset=['cedula'], keep='first')
    dim_docente = dim_docente.drop(columns=['prioridad'])
    
    # 6. Limpieza final de columnas
    dim_docente['estado'] = dim_docente['estado'].fillna('DESCONOCIDO')
    dim_docente['dedicacion'] = dim_docente['dedicacion'].fillna('No registrada').astype(str).str.strip()
    
    # 7. Insertar
    dim_docente.to_sql('dim_docente', engine, if_exists='append', index=False)
    print(f"   -> {len(dim_docente)} docentes insertados.")

    # --- DIM ASIGNATURA ---
    print("4. Construyendo dim_asignatura...")
    dim_asignatura = df_lis[['ASIGNATURA', 'CAMPO AMPLIO', 'CAMPO ESPECÍFICO', 'FACULTAD RESPONSABLE', 'DEPARTAMENTO RESPONSABLE']].copy()
    dim_asignatura.columns = ['nombre', 'campo_amplio', 'campo_especifico', 'facultad', 'departamento']
    dim_asignatura = dim_asignatura.drop_duplicates(subset=['nombre'])
    
    dim_asignatura.to_sql('dim_asignatura', engine, if_exists='append', index=False)
    
    dim_asignatura_db = pd.read_sql("SELECT asignatura_id, nombre, campo_amplio, campo_especifico FROM dim_asignatura", engine)
    dim_asignatura_db['nombre_clean'] = dim_asignatura_db['nombre'].apply(norm_text)
    print(f"   -> {len(dim_asignatura_db)} asignaturas insertadas.")

    # --- DIM PERIODO ---
    print("5. Construyendo dim_periodo...")
    periodos_unicos = df_exp['Periodo académico'].dropna().unique()
    dim_periodo_data = []
    for p in periodos_unicos:
        nombre, year, orden, es_pe = parse_periodo(p)
        dim_periodo_data.append({'nombre': nombre, 'year': year, 'orden': orden, 'es_pe': es_pe})
    dim_periodo = pd.DataFrame(dim_periodo_data).drop_duplicates(subset=['nombre'])
    dim_periodo.to_sql('dim_periodo', engine, if_exists='append', index=False)
    
    periodos_db = pd.read_sql("SELECT periodo_id, nombre FROM dim_periodo", engine)
    print(f"   -> {len(periodos_db)} periodos insertados.")

    # --- DIM AREA CONOCIMIENTO ---
    print("6. Construyendo dim_area_conocimiento...")
    areas = df_grados[['Área de conocimiento', 'Subárea de conocimiento', 'Área de conocimiento específica']].dropna(how='all').drop_duplicates()
    areas.columns = ['area', 'subarea', 'especifica']
    
    areas['area'] = areas['area'].fillna('').astype(str).str.strip()
    areas['subarea'] = areas['subarea'].fillna('').astype(str).str.strip()
    areas['especifica'] = areas['especifica'].fillna('').astype(str).str.strip()
    
    areas.to_sql('dim_area_conocimiento', engine, if_exists='append', index=False)
    areas_db = pd.read_sql("SELECT id, area, subarea, especifica FROM dim_area_conocimiento", engine)
    print(f"   -> {len(areas_db)} combinaciones de áreas insertadas.")

    # --- MAPEO AUTO: SUBAREAS -> CAMPOS ESPECIFICOS ---
    print("7. Mapeando Subáreas a Campos Específicos UNESCO (Fuzzy)...")
    subareas_unicas = areas_db['subarea'].dropna().unique()
    campos_especificos = dim_asignatura_db['campo_especifico'].dropna().unique()
    
    subareas_norm = [norm_text(a) for a in subareas_unicas]
    campos_norm = [norm_text(c) for c in campos_especificos]
    
    mapeos = []
    for sub_orig, sub_clean in zip(subareas_unicas, subareas_norm):
        if not sub_clean: continue
        match = process.extractOne(sub_clean, campos_norm, scorer=fuzz.token_sort_ratio)
        
        if match and match[1] >= 80:
            idx_original = campos_norm.index(match[0])
            campo_original = campos_especificos[idx_original]
            mapeos.append({'subarea': sub_orig, 'campo_especifico': campo_original})
            
    df_mapeo = pd.DataFrame(mapeos)
    df_mapeo.to_sql('map_subarea_campo', engine, if_exists='append', index=False)
    print(f"   -> {len(df_mapeo)} mapeos generados.")

    # --- FUZZY MATCHING DE ASIGNATURAS ---
    print("8. Haciendo Fuzzy Matching de nombres de asignaturas...")
    hist_names = df_exp['Asignatura'].unique()
    curr_names = dim_asignatura_db['nombre_clean'].unique()
    
    matches = process.cdist(hist_names, curr_names, scorer=fuzz.token_sort_ratio, workers=-1)
    best_match_idx = matches.argmax(axis=1)
    best_score = matches.max(axis=1)

    mapeo_nombres = {}
    coincidencias = 0
    for hist, idx, score in zip(hist_names, best_match_idx, best_score):
        if score >= 85:
            mapeo_nombres[hist] = curr_names[idx]
            coincidencias += 1
            
    print(f"   -> De {len(hist_names)} materias históricas, {coincidencias} coincidieron (>=85%).")

    # --- FACT EXPERIENCIA ---
    print("9. Construyendo fact_experiencia...")
    df_exp['asignatura_match'] = df_exp['Asignatura'].map(mapeo_nombres)
    df_exp_clean = df_exp.dropna(subset=['asignatura_match']).copy()
    df_exp_clean['cedula'] = df_exp_clean['Identificación del docente'].apply(clean_ced)
    
    df_exp_clean = df_exp_clean.merge(dim_asignatura_db[['asignatura_id', 'nombre_clean']], left_on='asignatura_match', right_on='nombre_clean')
    df_exp_clean = df_exp_clean.merge(periodos_db, left_on='Periodo académico', right_on='nombre')
    
    fact_exp = df_exp_clean[['cedula', 'asignatura_id', 'periodo_id']].drop_duplicates()
    doc_validos = set(dim_docente['cedula'])
    fact_exp = fact_exp[fact_exp['cedula'].isin(doc_validos)]
    
    fact_exp.to_sql('fact_experiencia', engine, if_exists='append', index=False)
    print(f"   -> {len(fact_exp)} registros de experiencia.")

    # --- FACT FORMACION ---
    print("10. Construyendo fact_formacion...")
    form = df_grados.dropna(subset=['Área de conocimiento', 'Cédula']).copy()
    form['cedula'] = form['Cédula'].apply(clean_ced)
    
    form['Subárea de conocimiento'] = form['Subárea de conocimiento'].fillna('')
    form['Área de conocimiento específica'] = form['Área de conocimiento específica'].fillna('')
    
    form = form.merge(
        areas_db, 
        left_on=['Área de conocimiento', 'Subárea de conocimiento', 'Área de conocimiento específica'], 
        right_on=['area', 'subarea', 'especifica']
    )
    
    fact_form = form[['cedula', 'id', 'Denominación del título', 'Tipo de título']].copy()
    fact_form.columns = ['cedula', 'area_id', 'tipo_titulo', 'nivel']
    fact_form = fact_form[fact_form['cedula'].isin(doc_validos)]
    
    fact_form.to_sql('fact_formacion', engine, if_exists='append', index=False)
    print(f"   -> {len(fact_form)} registros de formación insertados.")
    print("\n✅ DW construido exitosamente.")

if __name__ == "__main__":
    main()
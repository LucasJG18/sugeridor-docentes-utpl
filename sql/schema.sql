-- Limpieza total
DROP VIEW IF EXISTS vw_sugerencia_docente CASCADE;
DROP VIEW IF EXISTS vw_score_experiencia CASCADE;
DROP VIEW IF EXISTS vw_score_afinidad CASCADE;
DROP TABLE IF EXISTS fact_experiencia CASCADE;
DROP TABLE IF EXISTS fact_formacion CASCADE;
DROP TABLE IF EXISTS map_subarea_campo CASCADE; -- 🔥 ESTA ES LA QUE FALTABA
DROP TABLE IF EXISTS map_area_campo CASCADE;    -- (puedes dejar esta por si acaso)
DROP TABLE IF EXISTS dim_docente CASCADE;
DROP TABLE IF EXISTS dim_asignatura CASCADE;
DROP TABLE IF EXISTS dim_periodo CASCADE;
DROP TABLE IF EXISTS dim_area_conocimiento CASCADE;

-- DIMENSIONES
CREATE TABLE dim_docente (
    cedula VARCHAR(20) PRIMARY KEY,
    nombre VARCHAR(255),
    estado VARCHAR(50),
    dedicacion VARCHAR(100) -- NUEVO
);

CREATE TABLE dim_asignatura (
    asignatura_id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) UNIQUE NOT NULL,
    campo_amplio VARCHAR(150),
    campo_especifico VARCHAR(150), -- AHORA IMPORTANTE
    facultad VARCHAR(150),
    departamento VARCHAR(150)
);

CREATE TABLE dim_periodo (
    periodo_id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    year INT,
    orden INT,
    es_pe BOOLEAN DEFAULT FALSE
);

CREATE TABLE dim_area_conocimiento (
    id SERIAL PRIMARY KEY,
    area VARCHAR(150),
    subarea VARCHAR(150), -- AHORA IMPORTANTE
    especifica VARCHAR(150)
);

-- HECHOS
CREATE TABLE fact_experiencia (
    cedula VARCHAR(20) REFERENCES dim_docente(cedula),
    asignatura_id INT REFERENCES dim_asignatura(asignatura_id),
    periodo_id INT REFERENCES dim_periodo(periodo_id),
    PRIMARY KEY (cedula, asignatura_id, periodo_id)
);

CREATE TABLE fact_formacion (
    id SERIAL PRIMARY KEY,
    cedula VARCHAR(20) REFERENCES dim_docente(cedula),
    area_id INT REFERENCES dim_area_conocimiento(id),
    tipo_titulo VARCHAR(255),
    nivel VARCHAR(100)
);

-- MAPEO
CREATE TABLE map_subarea_campo (
    subarea VARCHAR(150),
    campo_especifico VARCHAR(150)
);

-- VISTAS ANALÍTICAS
CREATE OR REPLACE VIEW vw_score_experiencia AS
SELECT 
    e.cedula,
    a.asignatura_id,
    a.nombre AS asignatura,
    COUNT(DISTINCT e.periodo_id) AS ciclos_dictados,
    ROUND(COUNT(DISTINCT e.periodo_id) / 2.0, 1) AS anios_aprox
FROM fact_experiencia e
JOIN dim_asignatura a ON e.asignatura_id = a.asignatura_id
GROUP BY e.cedula, a.asignatura_id, a.nombre;

-- AFINIDAD GRANULAR: Subárea (Título) = Campo Específico (Materia)
CREATE OR REPLACE VIEW vw_score_afinidad AS
SELECT DISTINCT
    f.cedula,
    a.asignatura_id,
    1 AS afinidad
FROM fact_formacion f
JOIN dim_area_conocimiento dac ON f.area_id = dac.id
JOIN map_subarea_campo m ON dac.subarea = m.subarea
JOIN dim_asignatura a ON a.campo_especifico = m.campo_especifico;

CREATE OR REPLACE VIEW vw_sugerencia_docente AS
WITH base AS (
    SELECT asignatura_id, cedula FROM vw_score_experiencia
    UNION
    SELECT asignatura_id, cedula FROM vw_score_afinidad
)
SELECT 
    a.asignatura_id,
    a.nombre AS asignatura,
    d.cedula,
    MAX(d.nombre) AS docente, 
    MAX(d.dedicacion) AS dedicacion, 
    MAX(COALESCE(af.afinidad, 0)) AS afinidad,
    MAX(COALESCE(exp.ciclos_dictados, 0)) AS ciclos_dictados,
    MAX(COALESCE(exp.anios_aprox, 0)) AS anios_aprox
FROM base b
JOIN dim_asignatura a ON b.asignatura_id = a.asignatura_id
JOIN dim_docente d ON b.cedula = d.cedula
LEFT JOIN vw_score_afinidad af 
    ON b.asignatura_id = af.asignatura_id AND b.cedula = af.cedula
LEFT JOIN vw_score_experiencia exp 
    ON b.asignatura_id = exp.asignatura_id AND b.cedula = exp.cedula
GROUP BY a.asignatura_id, a.nombre, d.cedula 
HAVING MAX(COALESCE(af.afinidad, 0)) = 1 OR MAX(COALESCE(exp.ciclos_dictados, 0)) > 0
ORDER BY a.nombre, afinidad DESC, ciclos_dictados DESC;
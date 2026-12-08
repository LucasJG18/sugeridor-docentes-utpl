# 🎓 Sistema Sugeridor de Docentes - UTPL

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://sugeridor-docentes-utpl.streamlit.app/)
[![Python 3.14](https://img.shields.io/badge/python-3.14-blue.svg)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg)](https://www.postgresql.org/)

Herramienta analítica diseñada para el Vicerrectorado Académico que automatiza la asignación de docentes a asignaturas, garantizando la idoneidad mediante el cruce de **formación académica** y **experiencia histórica**.

🔗 **[Ver Demo en Vivo (Producción)](https://sugeridor-docentes-utpl-6e4sxxzwokza5eziy9c9cy.streamlit.app/)**

## 🎯 El Desafío
La asignación de materias se realizaba de forma manual, lo que dificultaba evaluar objetivamente si el perfil profesional de un docente (sus títulos) era afín al campo de conocimiento de la asignatura. Además, la experiencia estaba registrada en múltiples archivos Excel con formatos inconsistentes a lo largo de 5 años.

## 🏗️ Arquitectura de Datos
El proyecto implementa un pipeline ETL completo con un modelo de **Esquema Estrella**:

1. **Ingesta:** Extracción de 4 archivos Excel históricos (Oferta académica, Títulos, Experiencia).
2. **Transformación (Python/Pandas):** 
   - Normalización de cédulas ecuatorianas (validación de dígito verificador y manejo de ceros a la izquierda).
   - Parseo de periodos académicos y periodos extraordinarios.
   - **Fuzzy Matching:** Uso de `RapidFuzz` para homologar materias históricas con la malla actual (sin código único disponible).
3. **Almacenamiento (PostgreSQL):** Modelado dimensional (`dim_docente`, `dim_asignatura`, `fact_experiencia`, `fact_formacion`).
4. **Capa de Visualización (Streamlit):** Dashboard interactivo con cálculo de *Score de Idoneidad* en SQL.

## 🛠️ Stack Tecnológico
- **Backend / ETL:** Python (Pandas, SQLAlchemy, RapidFuzz)
- **Base de Datos:** PostgreSQL (Alojada en Neon Serverless)
- **Frontend / BI:** Streamlit y Plotly
- **Despliegue:** Streamlit Community Cloud

## ✨ Características Principales
- **Score de Idoneidad:** Algoritmo que pondera la afinidad del título (50%), ciclos dictados (30%) y años de experiencia (20%).
- **Clasificación de Candidatos:** Segmentación automática en *Recomendados Ideales*, *Solo Título* y *Solo Experiencia*.
- **Filtros Dinámicos:** Búsqueda por Facultad, Asignatura, Dedicación Docente (Tiempo completo/parcial) y años de experiencia.
- **Exportación:** Descarga de resultados filtrados a CSV para uso de Secretarías.

## ⚙️ Ejecución Local
```bash
git clone https://github.com/LucasJG18/sugeridor-docentes-utpl.git
cd sugeridor-docentes-utpl
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Configurar variables en .env (ver .env.example)
streamlit run app.py

import time

import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy.exc import OperationalError
from config import get_engine

# Configuración de la página
st.set_page_config(
    page_title="Sugeridor de Docentes | UTPL",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- PALETA OFICIAL UTPL ---
UTPL_NAVY = "#003C71"      
UTPL_BLUE = "#005A9C"      
UTPL_GOLD = "#FFCB00"      
UTPL_GOLD_DARK = "#B45309" 
UTPL_SLATE = "#64748B"     

# --- CSS COMPLETO ---
st.markdown(f"""
    <style>
    [data-testid="stAppViewContainer"], .stApp {{
        background-color: {UTPL_NAVY} !important;
    }}
    [data-testid="stHeader"] {{
        background-color: transparent !important;
    }}
    
    /* Sidebar */
    section[data-testid="stSidebar"] {{
        background-color: {UTPL_NAVY} !important;
    }}
    section[data-testid="stSidebar"] > div {{
        padding-top: 1rem;
    }}
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4,
    section[data-testid="stSidebar"] label p,
    section[data-testid="stSidebar"] .stCaption {{
        color: #FFFFFF !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: rgba(255, 255, 255, 0.18) !important;
    }}
    
    /* Main Body */
    [data-testid="stMain"] {{
        background-color: #F4F7FA !important;
        border-radius: 28px !important;
        margin: 14px 14px 14px 0px !important;
        box-shadow: -6px 0 28px rgba(0, 0, 0, 0.22);
    }}
    [data-testid="stMainBlockContainer"] {{
        padding: 2rem 2.2rem 2.5rem 2.2rem !important;
        max-width: 100% !important;
    }}

    /* Contenedores */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stDataFrame"],
    [data-testid="stAlert"] {{
        border-radius: 14px !important;
    }}
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04) !important;
    }}

    /* Header */
    .utpl-header {{
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 6px solid {UTPL_GOLD};
        border-radius: 14px;
        padding: 1.25rem 1.6rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }}
    .utpl-badge {{
        display: inline-block;
        background-color: #FEF3C7;
        color: #92400E;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.07em;
        padding: 3px 10px;
        border-radius: 20px;
        margin-bottom: 6px;
    }}
    .utpl-header h1 {{
        color: {UTPL_NAVY};
        font-size: 1.75rem;
        font-weight: 800;
        margin: 0;
    }}
    .utpl-header p {{
        color: #475569;
        font-size: 0.93rem;
        margin: 0.25rem 0 0 0;
    }}

    /* KPI */
    .kpi-card {{
        background-color: #FFFFFF;
        border-radius: 14px;
        padding: 18px 20px;
        border: 1px solid #E2E8F0;
        border-top: 4px solid {UTPL_NAVY};
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }}
    .kpi-ideal {{ border-top-color: {UTPL_GOLD}; }}
    .kpi-titulo {{ border-top-color: {UTPL_BLUE}; }}
    .kpi-exp {{ border-top-color: {UTPL_SLATE}; }}
    .kpi-total {{ border-top-color: {UTPL_NAVY}; }}
    .kpi-label {{
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748B;
        font-weight: 700;
    }}
    .kpi-val {{
        font-size: 2.05rem;
        font-weight: 800;
        color: {UTPL_NAVY};
        line-height: 1.15;
        margin: 6px 0;
    }}
    .kpi-sub {{
        font-size: 0.82rem;
        color: #475569;
    }}

    /* Contexto */
    .context-bar {{
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 5px solid {UTPL_NAVY};
        border-radius: 14px;
        padding: 11px 18px;
        margin-bottom: 1.2rem;
        font-size: 0.92rem;
        color: #334155;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    }}

    /* Top Candidato */
    .top-candidate {{
        background-color: #FFFDF0;
        border: 1px solid #FDE047;
        border-left: 6px solid {UTPL_GOLD};
        border-radius: 14px;
        padding: 15px 20px;
        margin-bottom: 1.3rem;
        box-shadow: 0 2px 8px rgba(255, 203, 0, 0.12);
    }}

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px !important;
        background-color: #FFFFFF !important;
        padding: 6px !important;
        border-radius: 14px !important;
        border: 1px solid #E2E8F0 !important;
    }}
    .stTabs button[data-baseweb="tab"] {{
        height: 40px !important;
        border-radius: 10px !important;
        padding: 0 18px !important;
        color: #475569 !important;
        background-color: transparent !important;
        font-weight: 600 !important;
    }}
    .stTabs button[data-baseweb="tab"][aria-selected="true"] {{
        background-color: {UTPL_NAVY} !important;
        color: #FFFFFF !important;
    }}

    /* Sidebar Note */
    .sidebar-note {{
        background-color: rgba(255, 255, 255, 0.09);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-left: 4px solid {UTPL_GOLD};
        border-radius: 12px;
        padding: 12px 14px;
        color: #F1F5F9;
        font-size: 0.83rem;
        line-height: 1.45;
    }}
    </style>
""", unsafe_allow_html=True)

# --- CONEXIÓN ---
@st.cache_resource
def get_db_connection():
    return get_engine()

# 🔥 NUEVA FUNCIÓN PARA MANEJAR EL DESPERTAR DE NEON
def fetch_data(query, engine, params=None):
    """Ejecuta una consulta SQL. Si la BD está dormida, reintenta hasta 3 veces."""
    max_retries = 3
    for intento in range(max_retries):
        try:
            with engine.connect() as conn:
                return pd.read_sql(query, conn, params=params)
        except OperationalError:
            if intento < max_retries - 1:
                # Si falla, muestra un mensaje y espera 2 segundos
                st.toast(f"⏳ Despertando base de datos (Intento {intento+1}/{max_retries})...", icon="🔄")
                time.sleep(2)
            else:
                st.error("🚨 No se pudo conectar a la base de datos. Recarga la página.")
                st.stop()

engine = get_db_connection()

@st.cache_data
def cargar_asignaturas():
    query = "SELECT asignatura_id, nombre, facultad FROM dim_asignatura ORDER BY facultad, nombre"
    return fetch_data(query, engine)

df_asignaturas = cargar_asignaturas()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown(f"""
        <div style="padding-bottom: 6px;">
            <span style="color:{UTPL_GOLD}; font-weight:800; font-size:0.74rem; letter-spacing:0.1em;">UNIVERSIDAD TÉCNICA PARTICULAR DE LOJA</span>
            <h2 style="margin:2px 0 4px 0; font-size:1.35rem; color:#FFFFFF;">Panel de Consulta</h2>
            <p style="color:#CBD5E1; font-size:0.84rem; margin:0;">Filtre por facultad y asignatura para evaluar perfiles docentes.</p>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    facultades = df_asignaturas['facultad'].dropna().unique()
    facultad_seleccionada = st.selectbox("Facultad:", options=["Todas las facultades"] + list(facultades))

    if facultad_seleccionada != "Todas las facultades":
        opciones = df_asignaturas[df_asignaturas['facultad'] == facultad_seleccionada]['nombre'].tolist()
    else:
        opciones = df_asignaturas['nombre'].tolist()

    asignatura_seleccionada = st.selectbox(
        "Asignatura:", options=opciones, index=None, placeholder="Escriba para buscar..."
    )

    if asignatura_seleccionada:
        st.markdown("---")
        st.markdown("#### Criterios Mínimos")
        min_ciclos = st.slider("Ciclos dictados mínimos", 0, 15, 0)
        min_anios = st.slider("Años de experiencia mínimos", 0.0, 15.0, 0.0, 0.5)
        filtro_nombre = st.text_input("Buscar docente:", placeholder="Apellido o nombre...")

    st.markdown("---")
    st.markdown("""
        <div class="sidebar-note">
            <strong>Nota metodológica:</strong> El criterio <em>Título Afín</em> evalúa el campo amplio y específico de formación del docente, vinculando cada asignatura con sus titulaciones pertinentes.
        </div>
    """, unsafe_allow_html=True)

# --- HEADER ---
st.markdown("""
    <div class="utpl-header">
        <span class="utpl-badge">GESTIÓN ACADÉMICA • UTPL</span>
        <h1>Sistema Sugeridor de Docentes</h1>
        <p>Evaluación de idoneidad docente mediante cruce de afinidad de título profesional e historial de cátedra.</p>
    </div>
""", unsafe_allow_html=True)

# --- VISTA 1: PANORAMA GENERAL ---
if not asignatura_seleccionada:
    total_asig = len(df_asignaturas)
    total_fac = df_asignaturas['facultad'].nunique()
    fac_top = df_asignaturas['facultad'].value_counts().idxmax() if total_asig > 0 else "N/A"
    cant_top = df_asignaturas['facultad'].value_counts().max() if total_asig > 0 else 0

    g1, g2, g3 = st.columns(3)
    g1.markdown(f"""<div class="kpi-card kpi-total"><div class="kpi-label">Total Asignaturas</div><div class="kpi-val">{total_asig:,}</div><div class="kpi-sub">Registradas en catálogo académico</div></div>""", unsafe_allow_html=True)
    g2.markdown(f"""<div class="kpi-card kpi-titulo"><div class="kpi-label">Facultades</div><div class="kpi-val">{total_fac}</div><div class="kpi-sub">Unidades académicas activas</div></div>""", unsafe_allow_html=True)
    g3.markdown(f"""<div class="kpi-card kpi-ideal"><div class="kpi-label">Mayor Oferta Curricular</div><div class="kpi-val">{cant_top}</div><div class="kpi-sub">{fac_top}</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(f"<h4 style='color:{UTPL_NAVY}; margin-top:0;'>Distribución de Asignaturas por Facultad</h4>", unsafe_allow_html=True)
        df_fac_counts = df_asignaturas['facultad'].value_counts().reset_index()
        df_fac_counts.columns = ['Facultad', 'Asignaturas']
        fig_overview = px.bar(df_fac_counts.sort_values('Asignaturas', ascending=True), x='Asignaturas', y='Facultad', orientation='h', text='Asignaturas', template="plotly_white")
        fig_overview.update_traces(marker_color=UTPL_NAVY, textposition='outside')
        fig_overview.update_layout(height=380, margin=dict(t=10, b=10, l=10, r=40), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#1E293B"), xaxis=dict(showgrid=True, gridcolor="#E2E8F0"), yaxis=dict(title=""))
        st.plotly_chart(fig_overview, width="stretch")

    st.info("Seleccione una asignatura en el panel izquierdo para analizar la disponibilidad docente y el ranking de idoneidad.")

# --- VISTA 2: DASHBOARD DETALLADO ---
else:
    asig_info = df_asignaturas[df_asignaturas['nombre'] == asignatura_seleccionada].iloc[0]

    @st.cache_data
    def cargar_sugerencias(asig_id):
        query = f"""
            SELECT 
                docente AS "Docente", 
                dedicacion AS "Dedicación",
                afinidad,
                ciclos_dictados AS "Ciclos dictados",
                anios_aprox AS "Años exp."
            FROM vw_sugerencia_docente 
            WHERE asignatura_id = {int(asig_id)}
            ORDER BY afinidad DESC, ciclos_dictados DESC
        """
        return fetch_data(query, engine)

    df_raw = cargar_sugerencias(asig_info['asignatura_id'])

    st.markdown(f"""
        <div class="context-bar">
            <strong style="color:{UTPL_NAVY};">Asignatura seleccionada:</strong> {asignatura_seleccionada}
            &nbsp;&nbsp;|&nbsp;&nbsp;
            <strong style="color:{UTPL_NAVY};">Facultad:</strong> {asig_info['facultad']}
        </div>
    """, unsafe_allow_html=True)

    if len(df_raw) > 0:
        df = df_raw.copy()
        df['Categoría'] = df.apply(lambda row: "Ideales" if row['afinidad'] == 1 and row['Ciclos dictados'] > 0 else "Solo Título" if row['afinidad'] == 1 and row['Ciclos dictados'] == 0 else "Solo Experiencia", axis=1)

        # Score Absoluto (No depende de los demás candidatos)
        # 50 pts por tener título afín
        # 30 pts por experiencia (tope 10 ciclos)
        # 20 pts por años de exp (tope 5 años)
        df['Score'] = (
            (df['afinidad'] * 50) + 
            ((df['Ciclos dictados'].clip(upper=10) / 10) * 30) + 
            ((df['Años exp.'].clip(upper=5) / 5) * 20)
        ).round(0).astype(int)

        df = df[(df['Ciclos dictados'] >= min_ciclos) & (df['Años exp.'] >= min_anios)]
        if filtro_nombre.strip():
            df = df[df['Docente'].str.contains(filtro_nombre.strip(), case=False, na=False)]

        total_filtrado = len(df)
        n_ideal = len(df[df['Categoría'] == "Ideales"])
        n_titulo = len(df[df['Categoría'] == "Solo Título"])
        n_exp = len(df[df['Categoría'] == "Solo Experiencia"])

        pct_ideal = (n_ideal / total_filtrado * 100) if total_filtrado else 0
        pct_titulo = (n_titulo / total_filtrado * 100) if total_filtrado else 0
        pct_exp = (n_exp / total_filtrado * 100) if total_filtrado else 0

        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(f"""<div class="kpi-card kpi-total"><div class="kpi-label">Total Candidatos</div><div class="kpi-val">{total_filtrado}</div><div class="kpi-sub">Docentes elegibles filtrados</div></div>""", unsafe_allow_html=True)
        k2.markdown(f"""<div class="kpi-card kpi-ideal"><div class="kpi-label">Ideales (Título + Exp.)</div><div class="kpi-val">{n_ideal}</div><div class="kpi-sub">{pct_ideal:.1f}% del total</div></div>""", unsafe_allow_html=True)
        k3.markdown(f"""<div class="kpi-card kpi-titulo"><div class="kpi-label">Solo Título Afín</div><div class="kpi-val">{n_titulo}</div><div class="kpi-sub">{pct_titulo:.1f}% sin historial</div></div>""", unsafe_allow_html=True)
        k4.markdown(f"""<div class="kpi-card kpi-exp"><div class="kpi-label">Solo Experiencia</div><div class="kpi-val">{n_exp}</div><div class="kpi-sub">{pct_exp:.1f}% histórico previo</div></div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        if total_filtrado == 0:
            st.warning("Ningún docente cumple con los filtros mínimos seleccionados.")
        else:
            df_ideales_all = df[df['Categoría'] == "Ideales"].sort_values(by=['Score', 'Ciclos dictados'], ascending=False)
            if not df_ideales_all.empty:
                top_doc = df_ideales_all.iloc[0]
                st.markdown(f"""
                    <div class="top-candidate">
                        <span style="color:{UTPL_GOLD_DARK}; font-weight:800; font-size:0.8rem; letter-spacing:0.04em;">
                            🏆 CANDIDATO PRINCIPAL RECOMENDADO • ÍNDICE DE IDONEIDAD: {top_doc['Score']}%
                        </span><br>
                        <span style="font-size:1.25rem; font-weight:800; color:{UTPL_NAVY};">{top_doc['Docente']}</span>
                        <span style="color:#334155; margin-left:14px; font-size:0.92rem;">
                            • <b>{top_doc['Dedicación']}</b> &nbsp;|&nbsp;
                            <b>{int(top_doc['Ciclos dictados'])}</b> ciclos dictados &nbsp;|&nbsp;
                            <b>{top_doc['Años exp.']}</b> años exp.
                        </span>
                    </div>
                """, unsafe_allow_html=True)

            col_chart1, col_chart2 = st.columns([1.1, 1.9])
            color_map_utpl = {"Ideales": UTPL_GOLD, "Solo Título": UTPL_BLUE, "Solo Experiencia": UTPL_SLATE}

            with col_chart1:
                with st.container(border=True):
                    st.markdown(f"<h4 style='color:{UTPL_NAVY}; margin-top:0;'>Distribución de Perfiles</h4>", unsafe_allow_html=True)
                    df_pie = pd.DataFrame({"Categoría": ["Ideales", "Solo Título", "Solo Experiencia"], "Cantidad": [n_ideal, n_titulo, n_exp]})
                    df_pie = df_pie[df_pie["Cantidad"] > 0]
                    fig_donut = px.pie(df_pie, values="Cantidad", names="Categoría", hole=0.58, color="Categoría", color_discrete_map=color_map_utpl, template="plotly_white")
                    fig_donut.update_traces(textposition='inside', textinfo='percent+value')
                    fig_donut.update_layout(height=300, margin=dict(t=10, b=10, l=10, r=10), paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#1E293B"), legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5))
                    st.plotly_chart(fig_donut, width="stretch")

            with col_chart2:
                with st.container(border=True):
                    st.markdown(f"<h4 style='color:{UTPL_NAVY}; margin-top:0;'>Top 10 Candidatos por Trayectoria</h4>", unsafe_allow_html=True)
                    df_rank = df.sort_values(by=['Score', 'Ciclos dictados', 'Años exp.'], ascending=False).head(10)
                    metrica_x = "Ciclos dictados" if df_rank["Ciclos dictados"].sum() > 0 else "Score"
                    fig_bar = px.bar(df_rank.sort_values(metrica_x, ascending=True), x=metrica_x, y="Docente", orientation="h", color="Categoría", text=metrica_x, hover_data=["Años exp.", "Score"], color_discrete_map=color_map_utpl, template="plotly_white")
                    fig_bar.update_traces(textposition='outside')
                    fig_bar.update_layout(height=300, margin=dict(t=10, b=10, l=10, r=35), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#1E293B"), xaxis=dict(showgrid=True, gridcolor="#E2E8F0"), yaxis=dict(title=""), legend=dict(title="", orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
                    st.plotly_chart(fig_bar, width="stretch")

            max_ciclos_col = max(int(df['Ciclos dictados'].max()), 1)
            col_config_comun = {
                "Docente": st.column_config.TextColumn("Docente", width="large"),
                "Dedicación": st.column_config.TextColumn("Dedicación", width="small"),
                "Score": st.column_config.ProgressColumn("Índice Idoneidad", format="%d%%", min_value=0, max_value=100),
                "Ciclos dictados": st.column_config.ProgressColumn("Ciclos dictados", format="%d ciclos", min_value=0, max_value=max_ciclos_col),
                "Años exp.": st.column_config.NumberColumn("Años exp.", format="%.1f años")
            }

            tab1, tab2, tab3 = st.tabs([f"Recomendados Ideales ({n_ideal})", f"Solo Título Afín ({n_titulo})", f"Solo Experiencia ({n_exp})"])

            with tab1:
                df_ideal = df[df['Categoría'] == "Ideales"][['Docente', 'Dedicación', 'Score', 'Ciclos dictados', 'Años exp.']].sort_values(by='Score', ascending=False)
                if not df_ideal.empty:
                    st.dataframe(df_ideal, width="stretch", hide_index=True, column_config=col_config_comun)
                    st.download_button("Exportar CSV — Ideales", df_ideal.to_csv(index=False).encode('utf-8'), "ideales_utpl.csv", "text/csv", key='dl1')
                else:
                    st.warning("No hay docentes con título afín y experiencia previa en esta asignatura.")

            with tab2:
                df_titulo = df[df['Categoría'] == "Solo Título"][['Docente', 'Dedicación', 'Score', 'Ciclos dictados', 'Años exp.']].sort_values(by='Docente')
                if not df_titulo.empty:
                    st.dataframe(df_titulo, width="stretch", hide_index=True, column_config=col_config_comun)
                    st.download_button("Exportar CSV — Solo Título", df_titulo.to_csv(index=False).encode('utf-8'), "solo_titulo_utpl.csv", "text/csv", key='dl2')
                else:
                    st.info("No hay docentes registrados únicamente por título afín.")

            with tab3:
                df_exp = df[df['Categoría'] == "Solo Experiencia"][['Docente', 'Dedicación', 'Score', 'Ciclos dictados', 'Años exp.']].sort_values(by='Score', ascending=False)
                if not df_exp.empty:
                    st.dataframe(df_exp, width="stretch", hide_index=True, column_config=col_config_comun)
                    st.download_button("Exportar CSV — Solo Experiencia", df_exp.to_csv(index=False).encode('utf-8'), "experiencia_utpl.csv", "text/csv", key='dl3')
                else:
                    st.success("Todos los docentes con experiencia en esta materia poseen además título afín registrado.")
    else:
        st.warning("No se encontraron docentes asociados a esta asignatura en la base de datos.")
import streamlit as st
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="RCL Scouting Intelligence", layout="wide", page_icon="⚽")

# --- ESTILOS ---
st.markdown("""
    <style>
    .stApp { background-color: #f8f9fa; }
    .team-card {
        background-color: #ffffff; border-radius: 12px; padding: 10px;
        text-align: center; border: 1px solid #e0e0e0; transition: 0.3s;
    }
    .team-card:hover { border-color: #007bff; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
    .stats-subtle { color: #666 !important; font-size: 0.9rem; margin-top: -10px; }
    .ia-card {
        background-color: #e3f2fd; border-radius: 10px; padding: 8px;
        border: 1px solid #90caf9; text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

# --- CARGA Y LIMPIEZA (Datos 2025) ---
@st.cache_data
def load_data():
    # Ruta de tu archivo local
    df = pd.read_csv("datos_scouting_final.csv")
    df.columns = df.columns.str.strip()
    
    # Limpieza de valores nulos o "0" en descriptivos
    for col in ['Posición', 'Categoria']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df = df[~df[col].isin(['0', 'nan', '', 'None'])]
    
    # Conversión numérica
    cols_num = ['Edad', 'Goles Marcados', 'Amarillas', 'Rojas', 'Amarillas p90', 'Goles p90', '% Titularidad', 'Minutos Jugados', 'Goles Encajados']
    for col in cols_num:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    return df

df_raw = load_data()

# --- MOTOR IA ---
def buscar_clones_ia(nombre_jugador, top_n=4):
    try:
        jug_ref = df_raw[df_raw['Nombre'] == nombre_jugador].iloc[0]
        candidatos = df_raw[df_raw['Posición'] == jug_ref['Posición']].copy()
        features = ['Edad', 'Goles Marcados', 'Amarillas p90', '% Titularidad', 'Minutos Jugados']
        scaler = StandardScaler()
        scaled = scaler.fit_transform(candidatos[features])
        sim = cosine_similarity(scaled)
        idx = candidatos.index.get_loc(candidatos[candidatos['Nombre'] == nombre_jugador].index[0])
        scores = sorted(list(enumerate(sim[idx])), key=lambda x: x[1], reverse=True)[1:top_n+1]
        return [ {**candidatos.iloc[i].to_dict(), 'match': round(s*100, 1)} for i, s in scores ]
    except: return []

# --- SIDEBAR (CON LOGO RCL EN LA ESQUINA) ---
with st.sidebar:
    # AQUÍ PONES LA RUTA DE TU LOGO RCL
    # st.image(r"RUTA_DE_TU_LOGO\logo_rcl.png", width=150) 
    # Usaremos un placeholder por ahora para que veas la posición
    st.image("rcl_scout_group_logo.png", width=180) 
    st.title("Panel de Scouting")
    
    
    st.divider()
    cat_sel = st.selectbox("Categoría:", ["Todas"] + sorted(df_raw['Categoria'].unique()))
    pos_sel = st.selectbox("Posición:", ["Todas"] + sorted(df_raw['Posición'].unique()))
    min_min = st.slider("Minutos Mínimos:", 0, 3000, 200)
    
    st.divider()
    
# --- SELECTOR DE CLUBES (ESTÁTICO) ---
st.title("⚽ Panel de Clubes - 3FREF Grupo IX")
equipos_todos = sorted(df_raw['Equipo Actual'].unique())
cols_eq = st.columns(6)

if 'eq_sel' not in st.session_state: st.session_state.eq_sel = None
if 'jug_sel' not in st.session_state: st.session_state.jug_sel = None

for i, eq in enumerate(equipos_todos):
    with cols_eq[i % 6]:
        logo_url = df_raw[df_raw['Equipo Actual'] == eq]['URL Escudo'].iloc[0]
        st.markdown(f'<div class="team-card">', unsafe_allow_html=True)
        st.image(logo_url, width=70)
        if st.button(f"{eq[:12]}", key=f"btn_{eq}"):
            st.session_state.eq_sel = eq
            st.session_state.jug_sel = None
        st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# --- CONTENIDO PRINCIPAL ---
if st.session_state.eq_sel:
    t_scout, t_rival = st.tabs(["🔍 Scouting Individual", "📊 Informe Pre-Partido"])

    with t_scout:
        # Filtrado solo afecta a la lista de jugadores, no a los equipos de arriba
        df_p = df_raw[df_raw['Equipo Actual'] == st.session_state.eq_sel]
        if cat_sel != "Todas": df_p = df_p[df_p['Categoria'] == cat_sel]
        if pos_sel != "Todas": df_p = df_p[df_p['Posición'] == pos_sel]
        df_p = df_p[df_p['Minutos Jugados'] >= min_min]
        
        st.subheader(f"Plantilla: {st.session_state.eq_sel}")
        if df_p.empty:
            st.warning("No hay jugadores que coincidan con los filtros en este club.")
        else:
            p_cols = st.columns(6)
            for i, (_, p) in enumerate(df_p.iterrows()):
                with p_cols[i % 6]:
                    st.image(p['URL Imagen'], width=80)
                    if st.button(p['Nombre'], key=f"p_{p['Nombre']}"):
                        st.session_state.jug_sel = p['Nombre']

        if st.session_state.jug_sel:
            j = df_raw[df_raw['Nombre'] == st.session_state.jug_sel].iloc[0]
            st.divider()
            c1, c2 = st.columns([1, 2])
            with c1: st.image(j['URL Imagen'], width=220)
            with c2:
                st.header(j['Nombre'])
                st.markdown(f'<p class="stats-subtle">⚽ {int(j["Goles Marcados"])} Goles | 🟨 {int(j["Amarillas"])} Am. | 🟥 {int(j["Rojas"])} Rojas</p>', unsafe_allow_html=True)
                st.write(f"**{j['Posición']}** | {int(j['Edad'])} años")
                m1, m2, m3 = st.columns(3)
                m1.metric("Goles p90", j['Goles p90'])
                m2.metric("Amarillas p90", j['Amarillas p90'])
                m3.metric("% Titular", f"{j['% Titularidad']}%")
            
            # IA Scouting
            st.markdown("### 🤖 Jugadores Similares (IA)")
            clones = buscar_clones_ia(j['Nombre'])
            if clones:
                cl_cols = st.columns(len(clones))
                for idx, cl in enumerate(clones):
                    with cl_cols[idx]:
                        st.markdown(f'<div class="ia-card"><b>{cl["match"]}% Match</b></div>', unsafe_allow_html=True)
                        st.image(cl['URL Imagen'], width=70)
                        st.write(f"**{cl['Nombre']}**")
                        if st.button("Ver Perfil", key=f"cl_{cl['Nombre']}"):
                            st.session_state.jug_sel = cl['Nombre']
                            st.session_state.eq_sel = cl['Equipo Actual']
                            st.rerun()
    with t_rival:
        df_riv = df_raw[df_raw['Equipo Actual'] == st.session_state.eq_sel]
        st.header(f"Análisis Rival: {st.session_state.eq_sel}")
        
        c1, c2, c3 = st.columns(3)
        with c1:
            st.subheader("👑 Goleador")
            gol = df_riv.sort_values('Goles Marcados', ascending=False).iloc[0]
            st.image(gol['URL Imagen'], width=100)
            st.write(f"**{gol['Nombre']}**")
            st.success(f"{int(gol['Goles Marcados'])} Goles Marcados")
        
        with c2:
            st.subheader("⚠️ Amarillas p90")
            st.table(df_riv.sort_values('Amarillas p90', ascending=False).head(5)[['Nombre', 'Amarillas p90']])
            
        with c3:
            st.subheader("🟥 Disciplina (Rojas)")
            df_rojas = df_riv[df_riv['Rojas'] > 0].sort_values('Rojas', ascending=False)
            if not df_rojas.empty:
                st.table(df_rojas[['Nombre', 'Rojas']])
            else:
                st.info("Sin rojas registradas")
            
        st.divider()
        
        # --- NUEVA SECCIÓN: COMPARATIVA DE MEDIAS ---
        st.subheader("🎯 Resumen Defensivo vs. Liga")
        
        # 1. Calculamos los goles totales del equipo actual
        goles_equipo = int(df_riv['Goles Encajados'].sum())
        
        # 2. Calculamos la media de la liga (Goles encajados totales / número de equipos)
        # Agrupamos por equipo para tener el total de cada uno y luego sacamos el promedio
        media_liga = df_raw.groupby('Equipo Actual')['Goles Encajados'].sum().mean()
        
        # 3. Calculamos la diferencia porcentual
        diferencia = goles_equipo - media_liga
        # Si la diferencia es negativa, es bueno (encaja menos que la media)
        delta_color = "normal" if diferencia > 0 else "inverse" 
        
        col_m1, col_m2 = st.columns(2)
        
        with col_m1:
            st.metric(
                label="Goles Totales Encajados", 
                value=goles_equipo, 
                delta=f"{diferencia:.1f} vs Media Liga ({media_liga:.1f})",
                delta_color=delta_color
            )
            
        with col_m2:
            if goles_equipo < media_liga:
                st.success(f"🛡️ Esta defensa es un **{abs((diferencia/media_liga)*100):.1f}% más sólida** que el promedio.")
            else:
                st.warning(f"⚠️ Encaja un **{((diferencia/media_liga)*100):.1f}% más** que el promedio de la liga.")

else:

    st.info("Selecciona un club arriba para ver los informes estratégicos.")


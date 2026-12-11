import math
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Simulador Cable Preensamblado",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Simulador de Producción: Cable Preensamblado")
st.subheader("Comparativa de Fabricación: Receta Actual vs. Compactado")
st.markdown(
    "Selecciona el calibre del conductor, ingresa el metraje a fabricar y ajusta recetas, tiempos, costos o presentación en vivo."
)
st.divider()

# ---------------------------------------------------------
# VALORES PREDETERMINADOS POR CALIBRE Y PROCESO
# ---------------------------------------------------------
RECETAS_BASE = {
    "CABLE PREENSAMBLADO ASC - AAAC 2 X 50 + 1 X 50 MM2": [
        {
            "Componente": "Fase ASC (x2) - Al 1350",
            "Actual (kg/km)": 135.97,
            "Compactado (kg/km)": 135.97,
        },
        {
            "Componente": "Fase ASC (x2) - XLPE NEG",
            "Actual (kg/km)": 53.60,
            "Compactado (kg/km)": 41.00,
        },
        {
            "Componente": "Neutro AAAC (x1) - Al 6201",
            "Actual (kg/km)": 134.17,
            "Compactado (kg/km)": 134.17,
        },
        {
            "Componente": "Neutro AAAC (x1) - XLPE NEG",
            "Actual (kg/km)": 53.73,
            "Compactado (kg/km)": 53.73,
        },
    ],
    "CABLE PREENSAMBLADO ASC - AAAC 3 X 50 + 1 X 50 MM2": [
        {
            "Componente": "Fase ASC (x3) - Al 1350",
            "Actual (kg/km)": 135.97,
            "Compactado (kg/km)": 135.97,
        },
        {
            "Componente": "Fase ASC (x3) - XLPE NEG",
            "Actual (kg/km)": 53.60,
            "Compactado (kg/km)": 41.00,
        },
        {
            "Componente": "Neutro AAAC (x1) - Al 6201",
            "Actual (kg/km)": 134.17,
            "Compactado (kg/km)": 134.17,
        },
        {
            "Componente": "Neutro AAAC (x1) - XLPE NEG",
            "Actual (kg/km)": 53.73,
            "Compactado (kg/km)": 53.73,
        },
    ],
}

TIEMPOS_BASE = {
    "CABLE PREENSAMBLADO ASC - AAAC 2 X 50 + 1 X 50 MM2": [
        {
            "Proceso": "Trefilado",
            "Actual (hrs/km)": 1.00,
            "Compactado (hrs/km)": 0.85,
            "Observación": "Tiempo total trefilado por km (2x50+50)",
        },
        {
            "Proceso": "Cableado",
            "Actual (hrs/km)": 2.27,
            "Compactado (hrs/km)": 2.52,
            "Observación": "Tiempo total cableado por km (2x50+50)",
        },
        {
            "Proceso": "Extrusado",
            "Actual (hrs/km)": 1.59,
            "Compactado (hrs/km)": 1.59,
            "Observación": "Tiempo total extrusión XLPE por km (2x50+50)",
        },
        {
            "Proceso": "Trenzado",
            "Actual (hrs/km)": 0.80,
            "Compactado (hrs/km)": 0.80,
            "Observación": "Tiempo total reunido/trenzado por km (2x50+50)",
        },
    ],
    "CABLE PREENSAMBLADO ASC - AAAC 3 X 50 + 1 X 50 MM2": [
        {
            "Proceso": "Trefilado",
            "Actual (hrs/km)": 1.50,
            "Compactado (hrs/km)": 1.27,
            "Observación": "Tiempo total trefilado por km (3x50+50)",
        },
        {
            "Proceso": "Cableado",
            "Actual (hrs/km)": 2.89,
            "Compactado (hrs/km)": 3.26,
            "Observación": "Tiempo total cableado por km (3x50+50)",
        },
        {
            "Proceso": "Extrusado",
            "Actual (hrs/km)": 2.11,
            "Compactado (hrs/km)": 2.11,
            "Observación": "Tiempo total extrusión XLPE por km (3x50+50)",
        },
        {
            "Proceso": "Trenzado",
            "Actual (hrs/km)": 0.80,
            "Compactado (hrs/km)": 0.80,
            "Observación": "Tiempo total reunido/trenzado por km (3x50+50)",
        },
    ],
}

PROCESOS_COSTOS_BASE = [
    {
        "Proceso": "Trefilado",
        "Costo Mano de Obra Directa": 3.7560,
        "Costo Mano de Obra Indirecta": 6.1984,
        "Costos Indirectos de Fabricación": 6.6130,
    },
    {
        "Proceso": "Cableado",
        "Costo Mano de Obra Directa": 4.4137,
        "Costo Mano de Obra Indirecta": 5.7342,
        "Costos Indirectos de Fabricación": 15.2870,
    },
    {
        "Proceso": "Extrusado",
        "Costo Mano de Obra Directa": 4.6950,
        "Costo Mano de Obra Indirecta": 7.7480,
        "Costos Indirectos de Fabricación": 10.2380,
    },
    {
        "Proceso": "Trenzado",
        "Costo Mano de Obra Directa": 7.5120,
        "Costo Mano de Obra Indirecta": 12.3968,
        "Costos Indirectos de Fabricación": 61.1548,
    },
]

HIST_BASE_2X50 = [
    {"Año": "2024", "Metros Producidos": 697098},
    {"Año": "2025", "Metros Producidos": 571272},
    {"Año": "2026 (YTD)", "Metros Producidos": 411499},
]

HIST_BASE_3X50 = [
    {"Año": "2024", "Metros Producidos": 83765},
    {"Año": "2025", "Metros Producidos": 62869},
    {"Año": "2026 (YTD)", "Metros Producidos": 59976},
]


# ---------------------------------------------------------
# INICIALIZAR MEMORIA PERSISTENTE (SESSION STATE)
# ---------------------------------------------------------
def inicializar_datos(forzar=False):
    if forzar or "store_recetas" not in st.session_state:
        st.session_state.store_recetas = {
            k: pd.DataFrame(v) for k, v in RECETAS_BASE.items()
        }
    if forzar or "store_tiempos" not in st.session_state:
        st.session_state.store_tiempos = {
            k: pd.DataFrame(v) for k, v in TIEMPOS_BASE.items()
        }
    if forzar or "store_procesos" not in st.session_state:
        st.session_state.store_procesos = pd.DataFrame(PROCESOS_COSTOS_BASE)
    if forzar or "store_hist_2x50" not in st.session_state:
        st.session_state.store_hist_2x50 = pd.DataFrame(HIST_BASE_2X50)
    if forzar or "store_hist_3x50" not in st.session_state:
        st.session_state.store_hist_3x50 = pd.DataFrame(HIST_BASE_3X50)
    if forzar or "metros_presentacion" not in st.session_state:
        st.session_state.metros_presentacion = 1000
    if forzar or "costo_carrete" not in st.session_state:
        st.session_state.costo_carrete = 65.4559


inicializar_datos(forzar=False)


# Callbacks para guardar cambios en vivo sin perderlos al cambiar de calibre
def sync_recetas():
    prod = st.session_state.producto_sel
    ed = st.session_state.ed_recetas
    df = st.session_state.store_recetas[prod].copy()
    for idx, changes in ed.get("edited_rows", {}).items():
        for col, val in changes.items():
            df.at[int(idx), col] = val
    st.session_state.store_recetas[prod] = df


def sync_tiempos():
    prod = st.session_state.producto_sel
    ed = st.session_state.ed_tiempos
    df = st.session_state.store_tiempos[prod].copy()
    for idx, changes in ed.get("edited_rows", {}).items():
        for col, val in changes.items():
            df.at[int(idx), col] = val
    st.session_state.store_tiempos[prod] = df


def sync_procesos():
    ed = st.session_state.ed_procesos
    df = st.session_state.store_procesos.copy()
    for idx, changes in ed.get("edited_rows", {}).items():
        for col, val in changes.items():
            df.at[int(idx), col] = val
    st.session_state.store_procesos = df


def sync_hist_2x50():
    ed = st.session_state.ed_hist_2x50
    df = st.session_state.store_hist_2x50.copy()
    for idx, changes in ed.get("edited_rows", {}).items():
        for col, val in changes.items():
            df.at[int(idx), col] = val
    st.session_state.store_hist_2x50 = df


def sync_hist_3x50():
    ed = st.session_state.ed_hist_3x50
    df = st.session_state.store_hist_3x50.copy()
    for idx, changes in ed.get("edited_rows", {}).items():
        for col, val in changes.items():
            df.at[int(idx), col] = val
    st.session_state.store_hist_3x50 = df


# ---------------------------------------------------------
# 1. PANEL LATERAL: PRODUCTO, VOLUMEN, COSTOS Y REINICIO
# ---------------------------------------------------------
st.sidebar.header("🔌 1. Selección de Producto")
producto_seleccionado = st.sidebar.selectbox(
    "Modelo de Cable Preensamblado:",
    options=[
        "CABLE PREENSAMBLADO ASC - AAAC 2 X 50 + 1 X 50 MM2",
        "CABLE PREENSAMBLADO ASC - AAAC 3 X 50 + 1 X 50 MM2",
    ],
    key="producto_sel",
)

num_fases = 2 if "2 X 50" in producto_seleccionado else 3

st.sidebar.divider()
st.sidebar.header("📏 2. Orden de Producción")
metros = st.sidebar.number_input(
    "Cantidad a fabricar (Metros):",
    min_value=1,
    max_value=2000000,
    value=1000,
    step=100,
)
km = metros / 1000.0
st.sidebar.caption(f"Equivalente a: **{km:,.3f} km**")

st.sidebar.divider()
st.sidebar.header("💲 3. Costos de Materia Prima ($/kg)")
costo_al_1350 = st.sidebar.number_input(
    "ALAMBRE DE ALUMINIO 1350 9.50 MM H14 ($/kg):",
    min_value=0.0,
    value=4.2700,
    step=0.01,
    format="%.4f",
)
costo_al_6201 = st.sidebar.number_input(
    "ALAMBRE DE ALUMINIO 6201 3.00 MM ($/kg):",
    min_value=0.0,
    value=5.2416,
    step=0.01,
    format="%.4f",
)
costo_xlpe = st.sidebar.number_input(
    "XLPE NEG ($/kg):", min_value=0.0, value=2.2865, step=0.01, format="%.4f"
)

st.sidebar.divider()
if st.sidebar.button(
    "🔄 Restablecer Valores Predeterminados",
    use_container_width=True,
    help="Vuelve a cargar todos los tiempos, tarifas, presentación y recetas iniciales",
):
    inicializar_datos(forzar=True)
    for k in [
        "ed_recetas",
        "ed_tiempos",
        "ed_procesos",
        "ed_hist_2x50",
        "ed_hist_3x50",
    ]:
        if k in st.session_state:
            del st.session_state[k]
    st.rerun()

# ---------------------------------------------------------
# ENCABEZADO DE PRODUCTO ACTIVO (IZQUIERDA) + PRESENTACIÓN (DERECHA)
# ---------------------------------------------------------
col_izq, col_der = st.columns([1.4, 1])

with col_izq:
    st.info(
        f"📌 **Producto Activo en Simulación:** {producto_seleccionado} ({num_fases} Fases + 1 Neutro)"
    )

with col_der:
    with st.container(border=True):
        st.markdown("#### 🪵 Presentación y Embalaje")
        c_pres1, c_pres2 = st.columns(2)
        with c_pres1:
            metros_presentacion = st.number_input(
                "Metros por presentación:",
                min_value=1,
                max_value=50000,
                step=100,
                key="metros_presentacion",
                help="Cantidad de metros de cable enrollados por cada carrete",
            )
        with c_pres2:
            costo_carrete = st.number_input(
                "Costo Carrete 1.30 x 0.9 ($):",
                min_value=0.0,
                step=0.5,
                format="%.4f",
                key="costo_carrete",
                help="Costo unitario del carrete de madera/embalaje 1.30 x 0.9",
            )

        cantidad_carretes = math.ceil(metros / metros_presentacion)
        costo_total_carretes = cantidad_carretes * costo_carrete
        st.caption(
            f"📦 Carretes requeridos para {metros:,} m: **{cantidad_carretes}** unid. | "
            f"Costo total embalaje: **${costo_total_carretes:,.2f}**"
        )

# ---------------------------------------------------------
# 2. CONFIGURACIÓN DE RECETAS DE MATERIA PRIMA (PERSISTENTE)
# ---------------------------------------------------------
with st.expander(
    f"📦 Ver / Editar Recetas de Materia Prima para {num_fases}x50 + 1x50 (kg/km)",
    expanded=False,
):
    st.data_editor(
        st.session_state.store_recetas[producto_seleccionado],
        key="ed_recetas",
        on_change=sync_recetas,
        hide_index=True,
        use_container_width=True,
        disabled=["Componente"],
        column_config={
            "Actual (kg/km)": st.column_config.NumberColumn(
                "Actual (kg/km)", min_value=0.0, format="%.2f", required=True
            ),
            "Compactado (kg/km)": st.column_config.NumberColumn(
                "Compactado (kg/km)", min_value=0.0, format="%.2f", required=True
            ),
        },
    )

# ---------------------------------------------------------
# 3. ESTRUCTURA DE PESTAÑAS
# ---------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "🏭 Tiempos y Costos Indirectos (Modificable)",
    "⏱️ Comparativa Tiempos y Costos Totales",
    "📋 Comparativa Materia Prima",
    "📈 Gráficos Ejecutivos e Histórico (2024–2026)",
])

# PESTAÑA 1: CONFIGURACIÓN MODIFICABLE DE TIEMPOS Y COSTOS POR PROCESO
with tab1:
    st.markdown(
        f"### ⏱️ 1. Tiempos Totales por Proceso para **{num_fases}x50 + 1x50** (hrs/km)"
    )
    st.markdown(
        "Edita el tiempo total (`hrs/km`) que toma cada proceso. Los cambios quedan guardados automáticamente aunque cambies de producto."
    )

    st.data_editor(
        st.session_state.store_tiempos[producto_seleccionado],
        key="ed_tiempos",
        on_change=sync_tiempos,
        use_container_width=True,
        hide_index=True,
        disabled=["Proceso"],
        column_config={
            "Proceso": st.column_config.TextColumn("Proceso"),
            "Actual (hrs/km)": st.column_config.NumberColumn(
                "Tiempo Total Actual (hrs/km)",
                min_value=0.0,
                format="%.2f",
                required=True,
            ),
            "Compactado (hrs/km)": st.column_config.NumberColumn(
                "Tiempo Total Compactado (hrs/km)",
                min_value=0.0,
                format="%.2f",
                required=True,
            ),
            "Observación": st.column_config.TextColumn("Observación"),
        },
    )

    st.divider()
    st.markdown(
        "### 🏭 2. Costos Indirectos y Mano de Obra por Proceso ($/Hora-Máquina)"
    )
    st.markdown(
        "Edita los valores por hora para cada proceso. La columna **Total ($/hr)** se calcula automáticamente y se conserva entre productos."
    )

    st.data_editor(
        st.session_state.store_procesos,
        key="ed_procesos",
        on_change=sync_procesos,
        use_container_width=True,
        hide_index=True,
        disabled=["Proceso"],
        column_config={
            "Proceso": st.column_config.TextColumn("Proceso / Línea"),
            "Costo Mano de Obra Directa": st.column_config.NumberColumn(
                "Costo Mano de Obra Directa ($/hr)",
                min_value=0.0,
                format="$%.4f",
                required=True,
            ),
            "Costo Mano de Obra Indirecta": st.column_config.NumberColumn(
                "Costo Mano de Obra Indirecta ($/hr)",
                min_value=0.0,
                format="$%.4f",
                required=True,
            ),
            "Costos Indirectos de Fabricación": st.column_config.NumberColumn(
                "Costos Indirectos de Fabricación ($/hr)",
                min_value=0.0,
                format="$%.4f",
                required=True,
            ),
        },
    )

    procesos_calc = st.session_state.store_procesos.copy()
    for col in [
        "Costo Mano de Obra Directa",
        "Costo Mano de Obra Indirecta",
        "Costos Indirectos de Fabricación",
    ]:
        procesos_calc[col] = pd.to_numeric(
            procesos_calc[col], errors="coerce"
        ).fillna(0.0)

    procesos_calc["Total ($/hr)"] = (
        procesos_calc["Costo Mano de Obra Directa"]
        + procesos_calc["Costo Mano de Obra Indirecta"]
        + procesos_calc["Costos Indirectos de Fabricación"]
    )

    tarifas_dict = procesos_calc.set_index("Proceso").to_dict(orient="index")

    st.markdown(
        f"#### ⏱️ Tiempo Requerido por Proceso para Fabricar {metros:,} metros ({km:,.2f} km)"
    )
    df_t_activo = st.session_state.store_tiempos[producto_seleccionado]
    cols_proc = st.columns(4)
    for idx, row in df_t_activo.iterrows():
        hrs_req_act = float(row["Actual (hrs/km)"]) * km
        hrs_req_comp = float(row["Compactado (hrs/km)"]) * km
        diff_hrs_proc = hrs_req_comp - hrs_req_act
        cols_proc[idx].metric(
            label=f"⚙️ {row['Proceso']} (Compactado)",
            value=f"{hrs_req_comp:,.2f} hrs",
            delta=f"{diff_hrs_proc:+,.2f} hrs vs Actual ({hrs_req_act:,.2f}h)",
            delta_color="inverse",
        )

# Resumen en barra lateral
st.sidebar.divider()
st.sidebar.header("🏭 4. Tarifas Activas ($/hr)")
for proc_nombre, datos_p in tarifas_dict.items():
    st.sidebar.text(f"• {proc_nombre}: ${datos_p['Total ($/hr)']:,.4f}/hr")


# ---------------------------------------------------------
# 4. MOTOR DE CÁLCULO REUTILIZABLE PARA CUALQUIER CALIBRE Y METRAJE
# ---------------------------------------------------------
def calcular_escenario_modelo(nombre_modelo, tipo_receta, metros_calc):
    km_calc = metros_calc / 1000.0
    fases = 2 if "2 X 50" in nombre_modelo else 3

    df_rec = st.session_state.store_recetas[nombre_modelo]
    df_tie = st.session_state.store_tiempos[nombre_modelo]

    col_val = f"{tipo_receta} (kg/km)"

    al_1350_fase = float(df_rec.loc[0, col_val])
    xlpe_fase = float(df_rec.loc[1, col_val])
    al_6201_neutro = float(df_rec.loc[2, col_val])
    xlpe_neutro = float(df_rec.loc[3, col_val])

    kg_km_1350 = al_1350_fase * fases
    kg_km_6201 = al_6201_neutro * 1
    kg_km_xlpe = (xlpe_fase * fases) + (xlpe_neutro * 1)

    tot_kg_1350 = kg_km_1350 * km_calc
    tot_kg_6201 = kg_km_6201 * km_calc
    tot_kg_xlpe = kg_km_xlpe * km_calc
    peso_total_kg = tot_kg_1350 + tot_kg_6201 + tot_kg_xlpe

    costo_tot_1350 = tot_kg_1350 * costo_al_1350
    costo_tot_6201 = tot_kg_6201 * costo_al_6201
    costo_tot_xlpe = tot_kg_xlpe * costo_xlpe
    costo_mp_total = costo_tot_1350 + costo_tot_6201 + costo_tot_xlpe

    # Cálculo de carretes según presentación
    num_carretes = (
        math.ceil(metros_calc / metros_presentacion)
        if metros_presentacion > 0
        else 0
    )
    costo_embalaje = num_carretes * costo_carrete

    col_t = f"{tipo_receta} (hrs/km)"
    procesos_detalle = []
    horas_totales = 0.0

    tot_mod = 0.0
    tot_moi = 0.0
    tot_cif = 0.0
    costo_indirecto_total = 0.0

    for _, row in df_tie.iterrows():
        proc = row["Proceso"]
        tarifas_p = tarifas_dict.get(
            proc,
            {
                "Costo Mano de Obra Directa": 0,
                "Costo Mano de Obra Indirecta": 0,
                "Costos Indirectos de Fabricación": 0,
                "Total ($/hr)": 0,
            },
        )

        hrs_proc = float(row[col_t]) * km_calc
        c_mod = hrs_proc * tarifas_p["Costo Mano de Obra Directa"]
        c_moi = hrs_proc * tarifas_p["Costo Mano de Obra Indirecta"]
        c_cif = hrs_proc * tarifas_p["Costos Indirectos de Fabricación"]
        c_tot_proc = hrs_proc * tarifas_p["Total ($/hr)"]

        horas_totales += hrs_proc
        tot_mod += c_mod
        tot_moi += c_moi
        tot_cif += c_cif
        costo_indirecto_total += c_tot_proc

        procesos_detalle.append({
            "Proceso": proc,
            "Horas": hrs_proc,
            "Tarifa_Hr": tarifas_p["Total ($/hr)"],
            "MOD": c_mod,
            "MOI": c_moi,
            "CIF": c_cif,
            "Costo_Total_Proc": c_tot_proc,
        })

    costo_gran_total = costo_mp_total + costo_indirecto_total + costo_embalaje
    costo_por_metro = costo_gran_total / metros_calc if metros_calc > 0 else 0

    df_mp = pd.DataFrame([
        {
            "Materia Prima": (
                f"ALAMBRE DE ALUMINIO 1350 9.50 MM H14 ({fases} Fases)"
            ),
            "Kg/Km Cable": kg_km_1350,
            "Consumo Total (kg)": tot_kg_1350,
            "Costo Total ($)": costo_tot_1350,
        },
        {
            "Materia Prima": "ALAMBRE DE ALUMINIO 6201 3.00 MM (1 Neutro)",
            "Kg/Km Cable": kg_km_6201,
            "Consumo Total (kg)": tot_kg_6201,
            "Costo Total ($)": costo_tot_6201,
        },
        {
            "Materia Prima": f"XLPE NEG ({fases} Fases + 1 Neutro)",
            "Kg/Km Cable": kg_km_xlpe,
            "Consumo Total (kg)": tot_kg_xlpe,
            "Costo Total ($)": costo_tot_xlpe,
        },
    ])

    return {
        "df_mp": df_mp,
        "df_procesos": pd.DataFrame(procesos_detalle),
        "peso_total": peso_total_kg,
        "costo_mp": costo_mp_total,
        "num_carretes": num_carretes,
        "costo_embalaje": costo_embalaje,
        "horas_totales": horas_totales,
        "tot_mod": tot_mod,
        "tot_moi": tot_moi,
        "tot_cif": tot_cif,
        "costo_ind_total": costo_indirecto_total,
        "costo_total": costo_gran_total,
        "costo_metro": costo_por_metro,
        "kg_xlpe": tot_kg_xlpe,
        "costo_xlpe": costo_tot_xlpe,
    }


act = calcular_escenario_modelo(producto_seleccionado, "Actual", metros)
comp = calcular_escenario_modelo(producto_seleccionado, "Compactado", metros)

diff_costo_tot = comp["costo_total"] - act["costo_total"]
diff_pct_tot = (
    (diff_costo_tot / act["costo_total"]) * 100 if act["costo_total"] > 0 else 0
)
diff_xlpe_kg = comp["kg_xlpe"] - act["kg_xlpe"]
diff_xlpe_usd = comp["costo_xlpe"] - act["costo_xlpe"]
diff_horas = comp["horas_totales"] - act["horas_totales"]
diff_ind_tot = comp["costo_ind_total"] - act["costo_ind_total"]

# ---------------------------------------------------------
# 5. TARJETAS DE IMPACTO EJECUTIVO (KPIs)
# ---------------------------------------------------------
st.subheader(
    f"📊 Resultados de Simulación para {metros:,} metros ({km:,.2f} km) — Incluye Carretes"
)

k1, k2, k3, k4 = st.columns(4)
k1.metric(
    "💰 Costo Total: ACTUAL",
    f"${act['costo_total']:,.2f}",
    f"${act['costo_metro']:,.4f} / metro",
    delta_color="off",
)
k2.metric(
    "🚀 Costo Total: COMPACTADO",
    f"${comp['costo_total']:,.2f}",
    f"{diff_costo_tot:+,.2f} ({diff_pct_tot:+.2f}%)",
    delta_color="inverse",
)
k3.metric(
    "🛢️ Ahorro XLPE NEG",
    f"{abs(diff_xlpe_kg):,.2f} kg",
    f"{diff_xlpe_usd:+,.2f} USD en aislamiento",
    delta_color="inverse",
)
k4.metric(
    "🪵 Costo Carretes (1.30x0.9)",
    f"${act['costo_embalaje']:,.2f}",
    f"{act['num_carretes']} carrete(s) de {metros_presentacion:,} m",
    delta_color="off",
)

t1, t2, t3, t4 = st.columns(4)
t1.metric(
    "⏱️ Tiempo Total ACTUAL",
    f"{act['horas_totales']:,.2f} hrs",
    "Suma de los 4 procesos",
    delta_color="off",
)
t2.metric(
    "⏱️ Tiempo Total COMPACTADO",
    f"{comp['horas_totales']:,.2f} hrs",
    f"{diff_horas:+,.2f} hrs vs Actual",
    delta_color="inverse",
)
t3.metric(
    "🏭 Costo Indirecto ACTUAL",
    f"${act['costo_ind_total']:,.2f}",
    "MOD + MOI + CIF (Actual)",
    delta_color="off",
)
t4.metric(
    "🏭 Costo Indirecto COMPACTADO",
    f"${comp['costo_ind_total']:,.2f}",
    f"{diff_ind_tot:+,.2f} USD vs Actual",
    delta_color="inverse",
)

st.divider()

# ---------------------------------------------------------
# 6. PESTAÑA 2: COMPARATIVA DETALLADA DE TIEMPOS Y COSTOS INDIRECTOS
# ---------------------------------------------------------
with tab2:
    st.markdown(
        f"### ⏱️ Comparativa por Proceso ({num_fases}x50 + 1x50): Tiempos Totales vs. Costos Indirectos Totales"
    )

    df_comp_proc = pd.DataFrame({
        "Proceso": act["df_procesos"]["Proceso"],
        "Tarifa ($/hr)": act["df_procesos"]["Tarifa_Hr"],
        "Horas Actual": act["df_procesos"]["Horas"],
        "Horas Compactado": comp["df_procesos"]["Horas"],
        "Dif. Horas": (
            comp["df_procesos"]["Horas"] - act["df_procesos"]["Horas"]
        ),
        "Costo Total Actual ($)": act["df_procesos"]["Costo_Total_Proc"],
        "Costo Total Compactado ($)": comp["df_procesos"]["Costo_Total_Proc"],
        "Dif. Costo ($)": (
            comp["df_procesos"]["Costo_Total_Proc"]
            - act["df_procesos"]["Costo_Total_Proc"]
        ),
    })

    fila_total = pd.DataFrame([{
        "Proceso": "TOTAL PROCESOS",
        "Tarifa ($/hr)": None,
        "Horas Actual": df_comp_proc["Horas Actual"].sum(),
        "Horas Compactado": df_comp_proc["Horas Compactado"].sum(),
        "Dif. Horas": df_comp_proc["Dif. Horas"].sum(),
        "Costo Total Actual ($)": df_comp_proc["Costo Total Actual ($)"].sum(),
        "Costo Total Compactado ($)": df_comp_proc[
            "Costo Total Compactado ($)"
        ].sum(),
        "Dif. Costo ($)": df_comp_proc["Dif. Costo ($)"].sum(),
    }])

    df_comp_proc_final = pd.concat(
        [df_comp_proc, fila_total], ignore_index=True
    )

    st.dataframe(
        df_comp_proc_final.style.format({
            "Tarifa ($/hr)": lambda x: f"${x:,.4f}" if pd.notnull(x) else "—",
            "Horas Actual": "{:,.2f} hrs",
            "Horas Compactado": "{:,.2f} hrs",
            "Dif. Horas": "{:+,.2f} hrs",
            "Costo Total Actual ($)": "${:,.2f}",
            "Costo Total Compactado ($)": "${:,.2f}",
            "Dif. Costo ($)": "${:+,.2f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown(
        "#### 🧾 Desglose Acumulado por Elemento de Costo (MOD, MOI, CIF y Embalaje)"
    )
    df_res_conv = pd.DataFrame([
        {
            "Rubro": "Costo Mano de Obra Directa (MOD)",
            "Actual ($)": act["tot_mod"],
            "Compactado ($)": comp["tot_mod"],
            "Diferencia ($)": comp["tot_mod"] - act["tot_mod"],
        },
        {
            "Rubro": "Costo Mano de Obra Indirecta (MOI)",
            "Actual ($)": act["tot_moi"],
            "Compactado ($)": comp["tot_moi"],
            "Diferencia ($)": comp["tot_moi"] - act["tot_moi"],
        },
        {
            "Rubro": "Costos Indirectos de Fabricación (CIF)",
            "Actual ($)": act["tot_cif"],
            "Compactado ($)": comp["tot_cif"],
            "Diferencia ($)": comp["tot_cif"] - act["tot_cif"],
        },
        {
            "Rubro": (
                f"Embalaje: Carrete 1.30 x 0.9 ({act['num_carretes']} unid.)"
            ),
            "Actual ($)": act["costo_embalaje"],
            "Compactado ($)": comp["costo_embalaje"],
            "Diferencia ($)": comp["costo_embalaje"] - act["costo_embalaje"],
        },
        {
            "Rubro": "TOTAL COSTOS INDIRECTOS, MANO DE OBRA Y EMBALAJE",
            "Actual ($)": act["costo_ind_total"] + act["costo_embalaje"],
            "Compactado ($)": comp["costo_ind_total"] + comp["costo_embalaje"],
            "Diferencia ($)": (
                (comp["costo_ind_total"] + comp["costo_embalaje"])
                - (act["costo_ind_total"] + act["costo_embalaje"])
            ),
        },
    ])
    st.dataframe(
        df_res_conv.style.format({
            "Actual ($)": "${:,.2f}",
            "Compactado ($)": "${:,.2f}",
            "Diferencia ($)": "${:+,.2f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

# ---------------------------------------------------------
# 7. PESTAÑA 3: COMPARATIVA MATERIA PRIMA
# ---------------------------------------------------------
with tab3:
    st.markdown(
        f"### Desglose de Materia Prima ({num_fases} Fases ASC + 1 Neutro AAAC)"
    )

    df_comp_mp = pd.DataFrame({
        "Materia Prima": act["df_mp"]["Materia Prima"],
        "Actual (kg/km)": act["df_mp"]["Kg/Km Cable"],
        "Compactado (kg/km)": comp["df_mp"]["Kg/Km Cable"],
        "Consumo Actual (kg)": act["df_mp"]["Consumo Total (kg)"],
        "Consumo Compactado (kg)": comp["df_mp"]["Consumo Total (kg)"],
        "Costo Actual ($)": act["df_mp"]["Costo Total ($)"],
        "Costo Compactado ($)": comp["df_mp"]["Costo Total ($)"],
        "Diferencia ($)": (
            comp["df_mp"]["Costo Total ($)"] - act["df_mp"]["Costo Total ($)"]
        ),
    })

    st.dataframe(
        df_comp_mp.style.format({
            "Actual (kg/km)": "{:,.2f}",
            "Compactado (kg/km)": "{:,.2f}",
            "Consumo Actual (kg)": "{:,.2f}",
            "Consumo Compactado (kg)": "{:,.2f}",
            "Costo Actual ($)": "${:,.2f}",
            "Costo Compactado ($)": "${:,.2f}",
            "Diferencia ($)": "${:+,.2f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

# ---------------------------------------------------------
# 8. PESTAÑA 4: GRÁFICOS EJECUTIVOS E HISTÓRICO CONSOLIDADO
# ---------------------------------------------------------
with tab4:
    st.markdown(
        f"### 📊 1. Análisis de la Orden Actual ({metros:,} m - {num_fases}x50 + 1x50)"
    )
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.markdown("**Comparativa de Costos Indirectos por Proceso ($)**")
        df_g_proc = pd.concat([
            act["df_procesos"][["Proceso", "Costo_Total_Proc"]].assign(
                Escenario="Actual"
            ),
            comp["df_procesos"][["Proceso", "Costo_Total_Proc"]].assign(
                Escenario="Compactado"
            ),
        ])
        fig_proc = px.bar(
            df_g_proc,
            x="Proceso",
            y="Costo_Total_Proc",
            color="Escenario",
            barmode="group",
            text_auto=".2f",
            labels={"Costo_Total_Proc": "Costo Total ($)"},
            color_discrete_map={"Actual": "#EF553B", "Compactado": "#00CC96"},
        )
        fig_proc.update_layout(xaxis_title="", legend_title="")
        st.plotly_chart(fig_proc, use_container_width=True)

    with col_g2:
        st.markdown("**Comparativa de Tiempos Totales por Proceso (hrs)**")
        df_g_hrs = pd.concat([
            act["df_procesos"][["Proceso", "Horas"]].assign(Escenario="Actual"),
            comp["df_procesos"][["Proceso", "Horas"]].assign(
                Escenario="Compactado"
            ),
        ])
        fig_hrs = px.bar(
            df_g_hrs,
            x="Proceso",
            y="Horas",
            color="Escenario",
            barmode="group",
            text_auto=".2f",
            labels={"Horas": "Tiempo Total (hrs)"},
            color_discrete_map={"Actual": "#EF553B", "Compactado": "#00CC96"},
        )
        fig_hrs.update_layout(xaxis_title="", legend_title="")
        st.plotly_chart(fig_hrs, use_container_width=True)

    st.divider()
    st.markdown(
        "### 💰 2. Consolidado Histórico de Ahorro (2024 – 2026): 2x50+50 + 3x50+50"
    )
    st.markdown(
        "Simulación de cuánto dinero se habría ahorrado en total si ambos calibres se hubieran fabricado compactados desde 2024, usando los tiempos y costos configurados en el simulador."
    )

    col_h1, col_h2 = st.columns(2)
    with col_h1:
        st.markdown("**Metraje Histórico: 2 X 50 + 1 X 50 MM2**")
        st.data_editor(
            st.session_state.store_hist_2x50,
            key="ed_hist_2x50",
            on_change=sync_hist_2x50,
            hide_index=True,
            use_container_width=True,
            disabled=["Año"],
            column_config={
                "Metros Producidos": st.column_config.NumberColumn(
                    "Metros Producidos", min_value=0, step=1000, format="%d"
                )
            },
        )
    with col_h2:
        st.markdown("**Metraje Histórico: 3 X 50 + 1 X 50 MM2**")
        st.data_editor(
            st.session_state.store_hist_3x50,
            key="ed_hist_3x50",
            on_change=sync_hist_3x50,
            hide_index=True,
            use_container_width=True,
            disabled=["Año"],
            column_config={
                "Metros Producidos": st.column_config.NumberColumn(
                    "Metros Producidos", min_value=0, step=1000, format="%d"
                )
            },
        )

    # Calcular ahorro por metro de cada modelo con las configuraciones activas del usuario
    mod_2x50 = "CABLE PREENSAMBLADO ASC - AAAC 2 X 50 + 1 X 50 MM2"
    mod_3x50 = "CABLE PREENSAMBLADO ASC - AAAC 3 X 50 + 1 X 50 MM2"

    ahorro_m_2x50 = (
        calcular_escenario_modelo(mod_2x50, "Actual", 1000)["costo_metro"]
        - calcular_escenario_modelo(mod_2x50, "Compactado", 1000)["costo_metro"]
    )
    ahorro_m_3x50 = (
        calcular_escenario_modelo(mod_3x50, "Actual", 1000)["costo_metro"]
        - calcular_escenario_modelo(mod_3x50, "Compactado", 1000)["costo_metro"]
    )

    df_h2 = st.session_state.store_hist_2x50.copy()
    df_h3 = st.session_state.store_hist_3x50.copy()

    df_consolidado = pd.DataFrame({
        "Año": df_h2["Año"],
        "Metros 2x50+50": pd.to_numeric(
            df_h2["Metros Producidos"], errors="coerce"
        ).fillna(0),
        "Metros 3x50+50": pd.to_numeric(
            df_h3["Metros Producidos"], errors="coerce"
        ).fillna(0),
    })
    df_consolidado["Metros Totales"] = (
        df_consolidado["Metros 2x50+50"] + df_consolidado["Metros 3x50+50"]
    )
    df_consolidado["Ahorro 2x50+50 ($)"] = (
        df_consolidado["Metros 2x50+50"] * ahorro_m_2x50
    )
    df_consolidado["Ahorro 3x50+50 ($)"] = (
        df_consolidado["Metros 3x50+50"] * ahorro_m_3x50
    )
    df_consolidado["Ahorro Total Combinado ($)"] = (
        df_consolidado["Ahorro 2x50+50 ($)"]
        + df_consolidado["Ahorro 3x50+50 ($)"]
    )
    df_consolidado["Ahorro Acumulado ($)"] = df_consolidado[
        "Ahorro Total Combinado ($)"
    ].cumsum()

    tot_ahorro_2x50 = df_consolidado["Ahorro 2x50+50 ($)"].sum()
    tot_ahorro_3x50 = df_consolidado["Ahorro 3x50+50 ($)"].sum()
    tot_ahorro_global = df_consolidado["Ahorro Total Combinado ($)"].sum()
    tot_metros_global = df_consolidado["Metros Totales"].sum()

    kh1, kh2, kh3, kh4 = st.columns(4)
    kh1.metric(
        "📏 Metraje Total (2024–2026)",
        f"{tot_metros_global:,.0f} m",
        f"{tot_metros_global/1000:,.2f} km producidos",
        delta_color="off",
    )
    kh2.metric(
        "💵 Ahorro 2x50 + 50",
        f"${tot_ahorro_2x50:,.2f}",
        f"Ahorro unitario: ${ahorro_m_2x50:,.4f}/m",
        delta_color="off",
    )
    kh3.metric(
        "💵 Ahorro 3x50 + 50",
        f"${tot_ahorro_3x50:,.2f}",
        f"Ahorro unitario: ${ahorro_m_3x50:,.4f}/m",
        delta_color="off",
    )
    kh4.metric(
        "🏆 AHORRO TOTAL COMBINADO",
        f"${tot_ahorro_global:,.2f}",
        "Suma 2x50+50 y 3x50+50 (2024–2026)",
        delta_color="off",
    )

    col_gh1, col_gh2 = st.columns(2)
    with col_gh1:
        st.markdown("**Ahorro Anual Combinado por Calibre (USD)**")
        df_stack = pd.concat([
            pd.DataFrame({
                "Año": df_consolidado["Año"],
                "Calibre": "2x50 + 1x50 mm²",
                "Ahorro ($)": df_consolidado["Ahorro 2x50+50 ($)"],
            }),
            pd.DataFrame({
                "Año": df_consolidado["Año"],
                "Calibre": "3x50 + 1x50 mm²",
                "Ahorro ($)": df_consolidado["Ahorro 3x50+50 ($)"],
            }),
        ])
        fig_hist_stack = px.bar(
            df_stack,
            x="Año",
            y="Ahorro ($)",
            color="Calibre",
            barmode="stack",
            text_auto="$,.0f",
            color_discrete_map={
                "2x50 + 1x50 mm²": "#00CC96",
                "3x50 + 1x50 mm²": "#636EFA",
            },
        )
        for _, r in df_consolidado.iterrows():
            fig_hist_stack.add_annotation(
                x=r["Año"],
                y=r["Ahorro Total Combinado ($)"],
                text=f"<b>Total: ${r['Ahorro Total Combinado ($)']:,.0f}</b>",
                showarrow=False,
                yshift=12,
            )
        fig_hist_stack.update_layout(
            xaxis_title="",
            legend_title="",
            yaxis_range=[
                0,
                df_consolidado["Ahorro Total Combinado ($)"].max() * 1.18
                if df_consolidado["Ahorro Total Combinado ($)"].max() > 0
                else 100,
            ],
        )
        st.plotly_chart(fig_hist_stack, use_container_width=True)

    with col_gh2:
        st.markdown("**Curva de Ahorro Acumulado Combinado (2024 – 2026)**")
        fig_acum = px.area(
            df_consolidado,
            x="Año",
            y="Ahorro Acumulado ($)",
            markers=True,
            text="Ahorro Acumulado ($)",
            color_discrete_sequence=["#00CC96"],
        )
        fig_acum.update_traces(texttemplate="$%{y:,.0f}", textposition="top center")
        fig_acum.update_layout(
            xaxis_title="",
            yaxis_range=[
                0,
                df_consolidado["Ahorro Acumulado ($)"].max() * 1.18
                if df_consolidado["Ahorro Acumulado ($)"].max() > 0
                else 100,
            ],
        )
        st.plotly_chart(fig_acum, use_container_width=True)

    st.markdown("#### 📋 Tabla Consolidada de Ahorro Histórico (2024 – 2026)")
    st.dataframe(
        df_consolidado.style.format({
            "Metros 2x50+50": "{:,.0f} m",
            "Metros 3x50+50": "{:,.0f} m",
            "Metros Totales": "{:,.0f} m",
            "Ahorro 2x50+50 ($)": "${:,.2f}",
            "Ahorro 3x50+50 ($)": "${:,.2f}",
            "Ahorro Total Combinado ($)": "${:,.2f}",
            "Ahorro Acumulado ($)": "${:,.2f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

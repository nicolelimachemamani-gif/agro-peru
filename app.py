import html
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Producción Agrícola del Perú",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

VERDE_OSCURO = "#14532D"
VERDE = "#1B5E20"
VERDE_MEDIO = "#2E7D32"
VERDE_CLARO = "#66BB6A"
AMBAR = "#D97706"
ROJO = "#C62828"
GRIS_PIZARRA = "#64748B"
COLOR_TENDENCIA = {
    "Creciente": VERDE_MEDIO,
    "Decreciente": ROJO,
    "Sin tendencia": "#94A3B8",
}
MESES_ORDEN = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Set", "Oct", "Nov", "Dic"]
PLOT_CFG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.stApp {
    background-color: #F3F6F3;
}

.block-container {
    padding-top: 1.15rem;
    padding-bottom: 2.2rem;
    max-width: 1380px;
}

/* Styled native containers (border=True) */
div[data-testid="stVerticalBlockBorderWrapper"] > div {
    background: #FFFFFF;
    border-radius: 16px !important;
    border: 1px solid #DDE7DF !important;
    box-shadow: 0 3px 14px rgba(15, 23, 42, 0.035);
    padding: 4px 6px;
}

/* Hero Banner */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, #0D3B20 0%, #1B5E20 52%, #2E7D32 100%);
    color: #FFFFFF;
    padding: 26px 30px;
    border-radius: 20px;
    margin-bottom: 18px;
    box-shadow: 0 14px 30px -12px rgba(13, 59, 32, 0.42);
    border: 1px solid rgba(255, 255, 255, 0.12);
}
.hero::before {
    content: "";
    position: absolute;
    left: -40px;
    bottom: -70px;
    width: 190px;
    height: 190px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(251, 191, 36, 0.14) 0%, rgba(255, 255, 255, 0) 70%);
    pointer-events: none;
}
.hero::after {
    content: "";
    position: absolute;
    right: -55px;
    top: -55px;
    width: 240px;
    height: 240px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255, 255, 255, 0.16) 0%, rgba(255, 255, 255, 0) 70%);
    pointer-events: none;
}
.hero-eyebrow {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: #BBF7D0;
    margin-bottom: 6px;
}
.hero-title {
    margin: 0;
    font-size: 1.9rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    line-height: 1.18;
}
.hero-sub {
    margin: 6px 0 14px 0;
    font-size: 0.95rem;
    color: rgba(255, 255, 255, 0.88);
}
.badge-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.13);
    border: 1px solid rgba(255, 255, 255, 0.22);
    font-size: 0.78rem;
    font-weight: 600;
    color: #FFFFFF;
}

/* KPI Cards */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #DDE7DF;
    border-radius: 15px;
    padding: 15px 18px;
    box-shadow: 0 3px 12px rgba(15, 23, 42, 0.035);
    border-top: 4px solid #1B5E20;
    height: 100%;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 22px rgba(20, 83, 45, 0.09);
}
.kpi-label {
    font-size: 0.76rem;
    font-weight: 700;
    color: #55685D;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 6px;
}
.kpi-value {
    font-size: 1.62rem;
    font-weight: 800;
    color: #132A1E;
    line-height: 1.15;
    margin-bottom: 7px;
    font-variant-numeric: tabular-nums;
}
.kpi-delta {
    display: inline-block;
    font-size: 0.77rem;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 999px;
    font-variant-numeric: tabular-nums;
}
.kpi-delta.up { background: #DCFCE7; color: #166534; }
.kpi-delta.down { background: #FEE2E2; color: #991B1B; }
.kpi-delta.flat { background: #F1F5F9; color: #475569; }
.kpi-delta.warn { background: #FEF3C7; color: #92400E; }

/* Section Headers & Panels */
.sec-head {
    margin: 6px 0 10px 0;
}
.sec-head h3 {
    margin: 0;
    font-size: 1.06rem;
    font-weight: 700;
    color: #132A1E;
}
.sec-head p {
    margin: 2px 0 0 0;
    font-size: 0.84rem;
    color: #5A6B60;
}

.info-panel {
    background: #FFFFFF;
    border: 1px solid #DDE7DF;
    border-radius: 15px;
    padding: 18px 20px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
    margin-bottom: 10px;
}

.pill-callout {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    background: linear-gradient(90deg, #ECFDF5 0%, #F8FAFC 100%);
    border: 1px solid #CBE7D4;
    border-radius: 12px;
    padding: 10px 16px;
    margin: 8px 0 12px 0;
    font-size: 0.86rem;
    color: #1E3A2A;
}

.footer-note {
    margin-top: 22px;
    padding-top: 12px;
    border-top: 1px solid #DCE5DD;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 8px;
    font-size: 0.79rem;
    color: #64748B;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: #E4ECE5;
    padding: 5px;
    border-radius: 13px;
    margin-bottom: 16px;
    overflow-x: auto;
}
.stTabs [data-baseweb="tab"] {
    height: 40px;
    border-radius: 9px;
    padding: 0 16px;
    font-weight: 600;
    font-size: 0.88rem;
    color: #364B3F;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    background: #FFFFFF !important;
    color: #14532D !important;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08);
}

@media (max-width: 768px) {
    .block-container { padding: 0.7rem 0.65rem 1.8rem 0.65rem; }
    .hero { padding: 18px 18px; border-radius: 16px; }
    .hero-title { font-size: 1.38rem; }
    .kpi-value { font-size: 1.38rem; }
}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def cargar_datos():
    leer = lambda nombre, **kwargs: pd.read_csv(f"datos/{nombre}", encoding="utf-8-sig", **kwargs)
    men = leer("produccion_mensual.csv", parse_dates=["fecha"])
    anu = leer("produccion_anual.csv")
    cul = leer("cultivos.csv")
    est = leer("estacionalidad.csv")
    met = leer("metricas_modelos.csv")
    pron = leer("pronostico.csv", parse_dates=["fecha"])
    return men, anu, cul, est, met, pron


def kpi_card(col, titulo, valor, delta="", kind="flat", accent=VERDE):
    delta_html = f'<span class="kpi-delta {kind}">{html.escape(delta)}</span>' if delta else ""
    col.markdown(
        f"""<div class="kpi-card" style="border-top-color:{accent};">
            <div class="kpi-label">{html.escape(titulo)}</div>
            <div class="kpi-value">{html.escape(valor)}</div>
            {delta_html}
        </div>""",
        unsafe_allow_html=True,
    )


def section_header(titulo, subtitulo=""):
    sub = f"<p>{html.escape(subtitulo)}</p>" if subtitulo else ""
    st.markdown(f'<div class="sec-head"><h3>{html.escape(titulo)}</h3>{sub}</div>', unsafe_allow_html=True)


def style_fig(fig, title="", height=None, xaxis_title="", yaxis_title="", hovermode="closest"):
    layout_kwargs = dict(
        template="plotly_white",
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#1E293B", size=12),
        title=dict(text=title, font=dict(size=15, color="#132A1E"), x=0.01, xanchor="left") if title else None,
        margin=dict(t=48 if title else 22, b=32, l=14, r=14),
        hovermode=hovermode,
        xaxis=dict(title=xaxis_title, showgrid=False, linecolor="#CBD5E1", automargin=True),
        yaxis=dict(title=yaxis_title, gridcolor="#EDF2EE", zerolinecolor="#CBD5E1", automargin=True),
    )
    if height:
        layout_kwargs["height"] = height
    fig.update_layout(**{k: v for k, v in layout_kwargs.items() if v is not None})
    return fig


def fmt_pvalor(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


men, anu, cul, est, met, pron = cargar_datos()
ult_anio = int(anu["anio"].max())
anios_men_max = int(men["anio"].max())
mes_max_2026 = int(men[men["anio"] == anios_men_max]["mes"].max())
cultivos_orden = cul.sort_values("produccion_ultimo_anio", ascending=False)["cultivo"].tolist()

# Precalcular agregados globales y proyecciones 2026-2027
tot_anual = anu.groupby("anio", as_index=False)["produccion_miles_t"].sum()
prod_ult = float(tot_anual.loc[tot_anual["anio"] == ult_anio, "produccion_miles_t"].iloc[0])
prod_prev = float(tot_anual.loc[tot_anual["anio"] == ult_anio - 1, "produccion_miles_t"].iloc[0])
var_anual_pct = (prod_ult / prod_prev - 1) * 100

ytd_actual = float(men[(men["anio"] == anios_men_max) & (men["mes"] <= mes_max_2026)]["produccion_miles_t"].sum())
ytd_prev = float(men[(men["anio"] == anios_men_max - 1) & (men["mes"] <= mes_max_2026)]["produccion_miles_t"].sum())
var_ytd_pct = (ytd_actual / ytd_prev - 1) * 100 if ytd_prev else 0.0

real_26_crop = men[men["anio"] == 2026].groupby("cultivo")["produccion_miles_t"].sum()
pron_26_crop = pron[pron["fecha"].dt.year == 2026].groupby("cultivo")["pronostico_miles_t"].sum()
pron_27_crop = pron[pron["fecha"].dt.year == 2027].groupby("cultivo")["pronostico_miles_t"].sum()
cierre_26_crop = real_26_crop.add(pron_26_crop, fill_value=0)

tot_cierre_26 = float(cierre_26_crop.sum())
tot_pron_27 = float(pron_27_crop.sum())
var_26_pct = (tot_cierre_26 / prod_ult - 1) * 100

cul_stats = cul.copy()
cul_stats["tasa_anual_pct"] = (cul_stats["pendiente_sen_miles_t_anio"] / cul_stats["produccion_ultimo_anio"]) * 100
cul_stats["participacion_pct"] = (cul_stats["produccion_ultimo_anio"] / prod_ult) * 100
cul_stats["proyeccion_2026"] = cul_stats["cultivo"].map(cierre_26_crop)
cul_stats["proyeccion_2027"] = cul_stats["cultivo"].map(pron_27_crop)

n_crec = int((cul["tendencia"] == "Creciente").sum())

# Hero header
st.markdown(
    f"""<div class="hero">
        <div class="hero-eyebrow">Observatorio Estadístico · BCRPData Perú</div>
        <div class="hero-title">🌾 Producción Agropecuaria del Perú</div>
        <div class="hero-sub">Análisis interactivo de tendencias históricas, calendario estacional y pronósticos mensuales para {len(cultivos_orden)} productos clave.</div>
        <div class="badge-row">
            <span class="badge">📦 {len(cultivos_orden)} productos</span>
            <span class="badge">📅 Histórico {men['fecha'].min():%b %Y} – {men['fecha'].max():%b %Y}</span>
            <span class="badge">🔮 Pronóstico {pron['fecha'].min():%b %Y} – {pron['fecha'].max():%b %Y}</span>
            <span class="badge">📈 {n_crec}/{len(cul)} con tendencia creciente</span>
        </div>
    </div>""",
    unsafe_allow_html=True,
)

t1, t2, t3, t4, t5 = st.tabs([
    "📊 Panorama",
    "📈 Tendencias",
    "🌱 Por cultivo",
    "🔮 Pronóstico",
    "ℹ️ Proyecto",
])

# ---------------------------------------------------------------------------
# TAB 1: PANORAMA EJECUTIVO
# ---------------------------------------------------------------------------
with t1:
    k = st.columns(4)
    kpi_card(
        k[0],
        f"Producción real {ult_anio}",
        f"{prod_ult / 1000:,.1f} M t",
        f"{var_anual_pct:+.1f} % vs {ult_anio - 1}",
        "up" if var_anual_pct >= 0 else "down",
        VERDE,
    )
    mes_fin_lbl = MESES_ORDEN[mes_max_2026 - 1]
    kpi_card(
        k[1],
        "Cierre proyectado 2026",
        f"{tot_cierre_26 / 1000:,.1f} M t",
        f"{var_26_pct:+.1f} % vs {ult_anio} (Ene–{mes_fin_lbl} real: {var_ytd_pct:+.1f} %)",
        "up" if var_26_pct >= 0 else "down",
        VERDE_MEDIO,
    )
    kpi_card(
        k[2],
        "Tendencia creciente",
        f"{n_crec} de {len(cul)}",
        f"{n_crec / len(cul) * 100:.0f} % del portafolio (p < 0.05)",
        "up",
        VERDE_CLARO,
    )
    lider = cul_stats.sort_values("produccion_ultimo_anio", ascending=False).iloc[0]
    kpi_card(
        k[3],
        "Producto líder",
        lider["cultivo"],
        f"{lider['produccion_ultimo_anio']:,.0f} mil t · {lider['participacion_pct']:.1f} % del total",
        "flat",
        AMBAR,
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    c_left, c_right = st.columns([1.02, 1.18], gap="medium")

    with c_left:
        with st.container(border=True):
            top10 = cul_stats.nlargest(10, "produccion_ultimo_anio").sort_values("produccion_ultimo_anio")
            fig_top = px.bar(
                top10,
                x="produccion_ultimo_anio",
                y="cultivo",
                orientation="h",
                color="produccion_ultimo_anio",
                color_continuous_scale=["#A5D6A7", "#2E7D32", "#14532D"],
                text="produccion_ultimo_anio",
                custom_data=["participacion_pct", "tendencia"],
            )
            fig_top.update_traces(
                texttemplate="%{text:,.0f}",
                textposition="outside",
                cliponaxis=False,
                hovertemplate="<b>%{y}</b><br>Producción: %{x:,.1f} mil t<br>Participación: %{customdata[0]:.1f} %<br>Tendencia: %{customdata[1]}<extra></extra>",
            )
            fig_top.update_coloraxes(showscale=False)
            style_fig(fig_top, title=f"Top 10 productos por volumen ({ult_anio})", height=400, xaxis_title="Miles de toneladas")
            fig_top.update_xaxes(range=[0, top10["produccion_ultimo_anio"].max() * 1.17])
            st.plotly_chart(fig_top, config=PLOT_CFG, width="stretch")

    with c_right:
        with st.container(border=True):
            tot_anual["millones_t"] = tot_anual["produccion_miles_t"] / 1000
            proy_macro = pd.DataFrame(
                {
                    "anio": [ult_anio, 2026, 2027],
                    "millones_t": [prod_ult / 1000, tot_cierre_26 / 1000, tot_pron_27 / 1000],
                    "etiqueta": ["Real 2025", "2026 (Real + Pronóstico)", "Pronóstico 2027"],
                }
            )
            fig_macro = go.Figure()
            fig_macro.add_trace(
                go.Scatter(
                    x=tot_anual["anio"],
                    y=tot_anual["millones_t"],
                    mode="lines+markers",
                    name="Real BCRP (2007–2025)",
                    line=dict(color=VERDE, width=3),
                    marker=dict(size=7, color=VERDE_OSCURO),
                    fill="tozeroy",
                    fillcolor="rgba(46, 125, 50, 0.10)",
                    hovertemplate="<b>Año %{x}</b> (Real)<br>%{y:,.2f} M t<extra></extra>",
                )
            )
            fig_macro.add_trace(
                go.Scatter(
                    x=proy_macro["anio"],
                    y=proy_macro["millones_t"],
                    mode="lines+markers+text",
                    name="Proyección agregada (2026–2027)",
                    line=dict(color=AMBAR, width=3, dash="dash"),
                    marker=dict(size=8, color=AMBAR),
                    text=[None, f"{tot_cierre_26 / 1000:,.1f}M", f"{tot_pron_27 / 1000:,.1f}M"],
                    textposition="top center",
                    hovertemplate="<b>%{customdata}</b><br>%{y:,.2f} M t<extra></extra>",
                    customdata=proy_macro["etiqueta"],
                )
            )
            style_fig(
                fig_macro,
                title=f"Producción nacional agregada (2007–2027)",
                height=400,
                xaxis_title="Año",
                yaxis_title="Millones de toneladas",
            )
            y_min = tot_anual["millones_t"].min() * 0.88
            y_max = max(tot_anual["millones_t"].max(), tot_pron_27 / 1000) * 1.10
            fig_macro.update_yaxes(range=[y_min, y_max])
            fig_macro.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0))
            st.plotly_chart(fig_macro, config=PLOT_CFG, width="stretch")

    with st.container(border=True):
        section_header(
            "Comparativa histórica de productos",
            "Alterna entre volumen absoluto y crecimiento relativo (Base 2007 = 100) para comparar cultivos tradicionales y emergentes.",
        )
        f1, f2, f3 = st.columns([2.2, 1.3, 1.1])
        grupo = f2.selectbox(
            "Grupo rápido",
            [
                "Top 4 volumen",
                "Agroexportación destacada",
                "Sector pecuario",
                "Alto crecimiento relativo",
            ],
            key="pano_grupo",
        )
        grupos_map = {
            "Top 4 volumen": cultivos_orden[:4],
            "Agroexportación destacada": [c for c in ["Uva", "Mango", "Mandarina", "Cacao", "Café", "Espárrago"] if c in cultivos_orden],
            "Sector pecuario": [c for c in ["Ave", "Leche", "Huevos", "Vacuno", "Porcino"] if c in cultivos_orden],
            "Alto crecimiento relativo": cul_stats.sort_values("tasa_anual_pct", ascending=False)["cultivo"].head(5).tolist(),
        }
        sel_comp = f1.multiselect(
            "Productos seleccionados",
            cultivos_orden,
            default=grupos_map[grupo],
            key=f"pano_sel_{grupo}",
        )
        modo_comp = f3.radio("Escala", ["Miles de t", "Índice (2007=100)"], horizontal=True, key="pano_modo")

        if sel_comp:
            df_comp = anu[anu["cultivo"].isin(sel_comp)].copy().sort_values(["cultivo", "anio"])
            if modo_comp == "Índice (2007=100)":
                base = df_comp.groupby("cultivo")["produccion_miles_t"].transform("first")
                df_comp["valor"] = (df_comp["produccion_miles_t"] / base) * 100
                y_lbl = "Índice (2007 = 100)"
            else:
                df_comp["valor"] = df_comp["produccion_miles_t"]
                y_lbl = "Miles de toneladas"

            fig_comp = px.line(
                df_comp,
                x="anio",
                y="valor",
                color="cultivo",
                markers=True,
                color_discrete_sequence=px.colors.qualitative.Safe,
            )
            fig_comp.update_traces(line=dict(width=2.6), marker=dict(size=6))
            style_fig(fig_comp, height=360, xaxis_title="Año", yaxis_title=y_lbl, hovermode="x unified")
            fig_comp.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=""))
            st.plotly_chart(fig_comp, config=PLOT_CFG, width="stretch")
        else:
            st.info("Selecciona al menos un producto para visualizar su evolución.")

    with st.container(border=True):
        section_header(
            f"Estructura productiva del año {ult_anio}",
            f"Participación proporcional de los {len(cul_stats)} productos agrupados por tendencia de largo plazo.",
        )
        fig_tree = px.treemap(
            cul_stats,
            path=[px.Constant(f"Perú {ult_anio}"), "tendencia", "cultivo"],
            values="produccion_ultimo_anio",
            color="tendencia",
            color_discrete_map={**COLOR_TENDENCIA, "(?)": "#E8EFEA"},
            custom_data=["participacion_pct", "pendiente_sen_miles_t_anio"],
        )
        fig_tree.update_traces(
            textinfo="label+percent root",
            hovertemplate="<b>%{label}</b><br>Producción: %{value:,.1f} mil t<br>Participación: %{customdata[0]:.1f} %<br>Pendiente Sen: %{customdata[1]:+.1f} mil t/año<extra></extra>",
        )
        fig_tree.update_layout(margin=dict(t=8, b=8, l=6, r=6), height=370)
        st.plotly_chart(fig_tree, config=PLOT_CFG, width="stretch")

# ---------------------------------------------------------------------------
# TAB 2: TENDENCIAS (MANN-KENDALL Y PENDIENTE DE SEN)
# ---------------------------------------------------------------------------
with t2:
    top_sen = cul_stats.sort_values("pendiente_sen_miles_t_anio", ascending=False).iloc[0]
    top_tau = cul_stats.sort_values("tau", ascending=False).iloc[0]
    top_pct = cul_stats.sort_values("tasa_anual_pct", ascending=False).iloc[0]
    n_sin = int((cul["tendencia"] == "Sin tendencia").sum())

    k = st.columns(4)
    kpi_card(k[0], "Tendencia creciente", f"{n_crec} productos", "Prueba Mann-Kendall (α = 5 %)", "up", VERDE)
    kpi_card(k[1], "Estables / sin tendencia", f"{n_sin} productos", "Sin cambio monotónico significativo", "flat", GRIS_PIZARRA)
    kpi_card(
        k[2],
        "Mayor expansión en volumen",
        top_sen["cultivo"],
        f"+{top_sen['pendiente_sen_miles_t_anio']:,.1f} mil t/año",
        "up",
        VERDE_MEDIO,
    )
    kpi_card(
        k[3],
        "Mayor ritmo relativo",
        top_pct["cultivo"],
        f"+{top_pct['tasa_anual_pct']:.1f} % anual · τ máx: {top_tau['cultivo']} ({top_tau['tau']:.2f})",
        "up",
        AMBAR,
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        ft1, ft2 = st.columns([1.15, 1.55])
        filtro_tend = ft1.multiselect(
            "Filtrar por clasificación",
            ["Creciente", "Sin tendencia", "Decreciente"],
            default=["Creciente", "Sin tendencia"],
            key="tend_filtro",
        )
        metrica_tend = ft2.radio(
            "Ordenar y graficar según",
            ["Pendiente de Sen (mil t/año)", "Tasa anual (% sobre 2025)", "Coeficiente τ de Kendall"],
            horizontal=True,
            key="tend_metrica",
        )

    df_t = cul_stats[cul_stats["tendencia"].isin(filtro_tend)].copy() if filtro_tend else cul_stats.copy()
    col_map = {
        "Pendiente de Sen (mil t/año)": ("pendiente_sen_miles_t_anio", "Pendiente de Sen (miles de t/año)"),
        "Tasa anual (% sobre 2025)": ("tasa_anual_pct", "Crecimiento anual estimado (%)"),
        "Coeficiente τ de Kendall": ("tau", "Tau de Mann-Kendall (τ)"),
    }
    col_val, lbl_val = col_map[metrica_tend]
    df_t = df_t.sort_values(col_val)

    c1, c2 = st.columns([1.08, 1.02], gap="medium")
    with c1:
        with st.container(border=True):
            fig_tbar = px.bar(
                df_t,
                x=col_val,
                y="cultivo",
                orientation="h",
                color="tendencia",
                color_discrete_map=COLOR_TENDENCIA,
                custom_data=["pendiente_sen_miles_t_anio", "tau", "p_valor", "produccion_ultimo_anio"],
            )
            fig_tbar.add_vline(x=0, line_color="#64748B", line_width=1)
            fig_tbar.update_traces(
                hovertemplate="<b>%{y}</b><br>Pendiente Sen: %{customdata[0]:+.2f} mil t/año<br>Tau: %{customdata[1]:.3f} · p-valor: %{customdata[2]:.4f}<br>Prod. 2025: %{customdata[3]:,.1f} mil t<extra></extra>"
            )
            style_fig(fig_tbar, title=f"Ranking: {metrica_tend}", height=630, xaxis_title=lbl_val)
            fig_tbar.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title=""))
            st.plotly_chart(fig_tbar, config=PLOT_CFG, width="stretch")

    with c2:
        with st.container(border=True):
            destacados = {"Papa", "Caña de Azúcar", "Alfalfa", "Palma Aceitera", "Uva", "Cebolla", "Ave", "Quinua", "Mandarina"}
            df_t["etiqueta"] = df_t["cultivo"].where(df_t["cultivo"].isin(destacados), "")
            fig_scat = px.scatter(
                df_t,
                x="tau",
                y="tasa_anual_pct",
                size="produccion_ultimo_anio",
                color="tendencia",
                text="etiqueta",
                color_discrete_map=COLOR_TENDENCIA,
                size_max=44,
                custom_data=["cultivo", "pendiente_sen_miles_t_anio", "p_valor", "produccion_ultimo_anio"],
            )
            fig_scat.add_vline(x=0.5, line_dash="dot", line_color="#94A3B8")
            fig_scat.add_hline(y=0, line_dash="dot", line_color="#94A3B8")
            fig_scat.add_annotation(
                x=0.98, y=df_t["tasa_anual_pct"].max() * 0.96,
                text="Alta consistencia y expansión", showarrow=False,
                xanchor="right", font=dict(size=11, color=VERDE),
                bgcolor="rgba(220,252,231,0.7)", borderpad=4,
            )
            fig_scat.update_traces(
                textposition="top center",
                hovertemplate="<b>%{customdata[0]}</b><br>Tau (τ): %{x:.3f}<br>Ritmo anual: %{y:+.2f} %<br>Pendiente Sen: %{customdata[1]:+.1f} mil t/año<br>Prod. 2025: %{customdata[3]:,.0f} mil t<extra></extra>",
            )
            style_fig(
                fig_scat,
                title="Mapa estratégico: Consistencia (τ) vs. Ritmo (%)",
                height=630,
                xaxis_title="Consistencia de tendencia (Tau de Kendall)",
                yaxis_title="Tasa anual (% respecto a 2025)",
            )
            fig_scat.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title=""))
            st.plotly_chart(fig_scat, config=PLOT_CFG, width="stretch")

    with st.expander("📋 Ver tabla estadística completa (Mann-Kendall & Sen)", expanded=False):
        tabla_t = cul_stats[
            ["cultivo", "tendencia", "pendiente_sen_miles_t_anio", "tasa_anual_pct", "tau", "p_valor", "produccion_ultimo_anio", "mes_pico", "mes_bajo"]
        ].sort_values("pendiente_sen_miles_t_anio", ascending=False)
        st.dataframe(
            tabla_t,
            hide_index=True,
            width="stretch",
            column_config={
                "cultivo": "Producto",
                "tendencia": "Tendencia",
                "pendiente_sen_miles_t_anio": st.column_config.NumberColumn("Pendiente Sen (mil t/año)", format="%+.2f"),
                "tasa_anual_pct": st.column_config.NumberColumn("Ritmo anual (%)", format="%+.2f %%"),
                "tau": st.column_config.NumberColumn("Tau (τ)", format="%.3f"),
                "p_valor": st.column_config.NumberColumn("p-valor", format="%.4f"),
                "produccion_ultimo_anio": st.column_config.NumberColumn(f"Prod. {ult_anio} (mil t)", format="%,.1f"),
                "mes_pico": "Mes pico",
                "mes_bajo": "Mes bajo",
            },
        )

# ---------------------------------------------------------------------------
# TAB 3: POR CULTIVO (SERIE MENSUAL Y ESTACIONALIDAD)
# ---------------------------------------------------------------------------
with t3:
    with st.container(border=True):
        fc1, fc2, fc3 = st.columns([1.6, 1.4, 0.9])
        cs = fc1.selectbox("Elige un producto", cultivos_orden, key="c2")
        ventana = fc2.radio("Ventana histórica", ["Todo (2007–2026)", "Últimos 5 años", "Últimos 2 años"], horizontal=True, key="c2_win")
        mostrar_ma = fc3.checkbox("Media móvil 12m", value=True, key="c2_ma")

    info = cul_stats.set_index("cultivo").loc[cs]
    est_c = est[est["cultivo"] == cs].copy()
    est_c["mes"] = pd.Categorical(est_c["mes"], categories=MESES_ORDEN, ordered=True)
    est_c = est_c.sort_values("mes")
    idx_pico = float(est_c.loc[est_c["mes"] == info["mes_pico"], "indice_estacional"].iloc[0])
    idx_bajo = float(est_c.loc[est_c["mes"] == info["mes_bajo"], "indice_estacional"].iloc[0])
    ratio_est = idx_pico / idx_bajo if idx_bajo > 0.01 else float("inf")
    perfil_est = "Estacionalidad muy marcada" if ratio_est >= 3 else ("Estacionalidad moderada" if ratio_est >= 1.5 else "Oferta estable todo el año")

    k = st.columns(4)
    kpi_card(
        k[0],
        f"Producción {ult_anio}",
        f"{info['produccion_ultimo_anio']:,.0f} mil t",
        f"{info['participacion_pct']:.1f} % del total nacional",
        "flat",
        VERDE,
    )
    t_kind = "up" if info["tendencia"] == "Creciente" else ("down" if info["tendencia"] == "Decreciente" else "flat")
    kpi_card(
        k[1],
        "Tendencia histórica",
        info["tendencia"],
        f"{info['pendiente_sen_miles_t_anio']:+.1f} mil t/año · p {fmt_pvalor(info['p_valor'])}",
        t_kind,
        COLOR_TENDENCIA[info["tendencia"]],
    )
    kpi_card(k[2], "Mes de mayor cosecha", info["mes_pico"], f"Índice estacional: {idx_pico:.2f}x", "up", VERDE_MEDIO)
    kpi_card(k[3], "Mes de menor oferta", info["mes_bajo"], f"Índice estacional: {idx_bajo:.2f}x", "warn", AMBAR)

    st.markdown(
        f"""<div class="pill-callout">
            <span>🌱 <b>Perfil estacional de {html.escape(cs)}:</b> {perfil_est}</span>
            <span>📊 Pico ({html.escape(info['mes_pico'])}) vs. Valle ({html.escape(info['mes_bajo'])}): <b>{"Alta concentración" if ratio_est > 50 else f"{ratio_est:.1f}x"}</b> · Modelo recomendado: <b>{html.escape(info['modelo'])}</b></span>
        </div>""",
        unsafe_allow_html=True,
    )

    s_full = men[men["cultivo"] == cs].sort_values("fecha").copy()
    s_full["ma12"] = s_full["produccion_miles_t"].rolling(12).mean()
    if ventana == "Últimos 5 años":
        s_plot = s_full[s_full["fecha"] >= s_full["fecha"].max() - pd.DateOffset(years=5)]
    elif ventana == "Últimos 2 años":
        s_plot = s_full[s_full["fecha"] >= s_full["fecha"].max() - pd.DateOffset(years=2)]
    else:
        s_plot = s_full

    with st.container(border=True):
        fig_ser = go.Figure()
        fig_ser.add_trace(
            go.Scatter(
                x=s_plot["fecha"],
                y=s_plot["produccion_miles_t"],
                name="Producción mensual",
                mode="lines",
                line=dict(color="#66BB6A", width=1.9),
                fill="tozeroy",
                fillcolor="rgba(102, 187, 106, 0.16)",
                hovertemplate="<b>%{x|%b %Y}</b><br>Producción: %{y:,.1f} mil t<extra></extra>",
            )
        )
        if mostrar_ma:
            fig_ser.add_trace(
                go.Scatter(
                    x=s_plot["fecha"],
                    y=s_plot["ma12"],
                    name="Media móvil 12 meses",
                    mode="lines",
                    line=dict(color=VERDE_OSCURO, width=3),
                    hovertemplate="<b>%{x|%b %Y}</b><br>Media 12m: %{y:,.1f} mil t<extra></extra>",
                )
            )
        style_fig(fig_ser, title=f"Serie mensual de {cs}", height=350, yaxis_title="Miles de toneladas", hovermode="x unified")
        fig_ser.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
        st.plotly_chart(fig_ser, config=PLOT_CFG, width="stretch")

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with st.container(border=True):
            est_c["nivel"] = est_c["indice_estacional"].apply(lambda v: "Sobre promedio" if v >= 1 else "Bajo promedio")
            fig_est = px.bar(
                est_c,
                x="mes",
                y="indice_estacional",
                color="nivel",
                color_discrete_map={"Sobre promedio": VERDE_MEDIO, "Bajo promedio": "#CBD5E1"},
                text="indice_estacional",
            )
            fig_est.add_hline(y=1.0, line_dash="dash", line_color="#475569", annotation_text="Promedio (1.0)", annotation_position="top right")
            fig_est.update_traces(
                texttemplate="%{text:.2f}",
                textposition="outside",
                cliponaxis=False,
                hovertemplate="<b>%{x}</b><br>Índice estacional: %{y:.2f}<extra></extra>",
            )
            style_fig(fig_est, title="Calendario estacional (1.0 = promedio anual)", height=350, yaxis_title="Índice estacional")
            fig_est.update_yaxes(range=[0, max(est_c["indice_estacional"].max() * 1.18, 1.15)])
            fig_est.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=""))
            st.plotly_chart(fig_est, config=PLOT_CFG, width="stretch")

    with c2:
        with st.container(border=True):
            recientes = sorted(s_full["anio"].unique())[-4:]
            df_yoy = s_full[s_full["anio"].isin(recientes)].copy()
            df_yoy["mes_lbl"] = df_yoy["mes"].apply(lambda m: MESES_ORDEN[m - 1])
            fig_yoy = go.Figure()
            paleta_yoy = ["#94A3B8", "#64748B", "#2E7D32", "#D97706"]
            for i, yr in enumerate(recientes):
                sub = df_yoy[df_yoy["anio"] == yr].sort_values("mes")
                es_ultimo = yr == recientes[-1]
                fig_yoy.add_trace(
                    go.Scatter(
                        x=sub["mes_lbl"],
                        y=sub["produccion_miles_t"],
                        mode="lines+markers",
                        name=str(yr),
                        line=dict(color=paleta_yoy[i % len(paleta_yoy)], width=3.2 if es_ultimo else 2),
                        marker=dict(size=7 if es_ultimo else 5),
                        hovertemplate=f"<b>{yr} · %{{x}}</b><br>%{{y:,.1f}} mil t<extra></extra>",
                    )
                )
            style_fig(fig_yoy, title="Comparativa interanual mensual (últimos 4 años)", height=350, yaxis_title="Miles de toneladas", hovermode="x unified")
            fig_yoy.update_xaxes(categoryorder="array", categoryarray=MESES_ORDEN)
            fig_yoy.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
            st.plotly_chart(fig_yoy, config=PLOT_CFG, width="stretch")

    with st.container(border=True):
        piv = s_full.pivot_table(index="anio", columns="mes", values="produccion_miles_t")
        piv.columns = [MESES_ORDEN[int(m) - 1] for m in piv.columns]
        fig_hm = px.imshow(
            piv,
            aspect="auto",
            color_continuous_scale="YlGn",
            labels=dict(x="Mes", y="Año", color="Mil t"),
        )
        fig_hm.update_traces(hovertemplate="<b>%{y} · %{x}</b><br>Producción: %{z:,.1f} mil t<extra></extra>")
        style_fig(fig_hm, title=f"Mapa de calor histórico de {cs} (Año × Mes)", height=380)
        st.plotly_chart(fig_hm, config=PLOT_CFG, width="stretch")

# ---------------------------------------------------------------------------
# TAB 4: PRONÓSTICO (2026–2027) Y EVALUACIÓN DE MODELOS
# ---------------------------------------------------------------------------
with t4:
    with st.container(border=True):
        fp1, fp2 = st.columns([1.6, 1.4])
        cs_p = fp1.selectbox("Producto a pronosticar", cultivos_orden, key="c3")
        ctx_hist = fp2.radio("Contexto histórico en gráfico", ["Desde 2022", "Desde 2024", "Desde 2019"], horizontal=True, key="c3_ctx")

    p_crop = pron[pron["cultivo"] == cs_p].sort_values("fecha").copy()
    info_p = cul_stats.set_index("cultivo").loc[cs_p]
    met_crop = met[met["cultivo"] == cs_p].sort_values("MAE").copy()

    p26_cierre = float(info_p["proyeccion_2026"])
    p27_crop = float(info_p["proyeccion_2027"])
    var_26_crop = (p26_cierre / float(info_p["produccion_ultimo_anio"]) - 1) * 100
    var_27_crop = (p27_crop / float(info_p["produccion_ultimo_anio"]) - 1) * 100
    pico_row = p_crop.loc[p_crop["pronostico_miles_t"].idxmax()]

    mejora_txt = ""
    if len(met_crop) >= 2 and met_crop["MAE"].iloc[1] > 0:
        mejora = (1 - met_crop["MAE"].iloc[0] / met_crop["MAE"].iloc[1]) * 100
        mejora_txt = f" · {mejora:.0f} % menos error que {met_crop['modelo'].iloc[1]}"

    k = st.columns(4)
    kpi_card(
        k[0],
        "Modelo seleccionado",
        info_p["modelo"],
        f"MAE: {info_p['MAE']:.2f} mil t{mejora_txt}",
        "flat",
        VERDE,
    )
    kpi_card(
        k[1],
        "Cierre esperado 2026",
        f"{p26_cierre:,.0f} mil t",
        f"{var_26_crop:+.1f} % vs real {ult_anio} (Real + Pron.)",
        "up" if var_26_crop >= 0 else "down",
        VERDE_MEDIO if var_26_crop >= 0 else ROJO,
    )
    kpi_card(
        k[2],
        "Proyección anual 2027",
        f"{p27_crop:,.0f} mil t",
        f"{var_27_crop:+.1f} % vs real {ult_anio}",
        "up" if var_27_crop >= 0 else "down",
        VERDE_CLARO if var_27_crop >= 0 else ROJO,
    )
    kpi_card(
        k[3],
        "Pico del pronóstico",
        f"{pico_row['fecha']:%b %Y}",
        f"{pico_row['pronostico_miles_t']:,.1f} mil t estimadas",
        "up",
        AMBAR,
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    fecha_corte = {"Desde 2022": "2022-01-01", "Desde 2024": "2024-01-01", "Desde 2019": "2019-01-01"}[ctx_hist]
    h_crop = men[(men["cultivo"] == cs_p) & (men["fecha"] >= fecha_corte)].sort_values("fecha")

    col_ctrl, col_chart = st.columns([1, 2.25], gap="medium")
    with col_ctrl:
        with st.container(border=True):
            mes_opts = p_crop["fecha"].dt.strftime("%Y-%m").tolist()
            mes_sel = st.select_slider("Mes a consultar", options=mes_opts, key="c3_mes")
            fila = p_crop[p_crop["fecha"].dt.strftime("%Y-%m") == mes_sel].iloc[0]

            mismo_mes_hist = men[(men["cultivo"] == cs_p) & (men["mes"] == fila["fecha"].month)].sort_values("fecha").tail(1)
            delta_txt = ""
            delta_kind = "flat"
            if len(mismo_mes_hist):
                ref_val = float(mismo_mes_hist["produccion_miles_t"].iloc[0])
                if ref_val > 0:
                    v_yoy = (fila["pronostico_miles_t"] / ref_val - 1) * 100
                    delta_txt = f"{v_yoy:+.1f} % vs {mismo_mes_hist['fecha'].iloc[0]:%b %Y} ({ref_val:,.1f})"
                    delta_kind = "up" if v_yoy >= 0 else "down"

            kpi_card(
                st,
                f"Pronóstico {mes_sel}",
                f"{fila['pronostico_miles_t']:,.1f} mil t",
                delta_txt or f"Modelo {fila['modelo']}",
                delta_kind,
                AMBAR,
            )
            amplitud = (fila["limite_superior"] - fila["limite_inferior"]) / 2
            st.markdown(
                f"""<div style="padding:12px 6px 4px 6px;">
                    <div style="font-size:0.78rem;color:#55685D;font-weight:700;text-transform:uppercase;">Intervalo de confianza 95 %</div>
                    <div style="font-size:1.15rem;font-weight:800;color:#132A1E;margin:4px 0;font-variant-numeric:tabular-nums;">
                        {fila['limite_inferior']:,.1f} – {fila['limite_superior']:,.1f} mil t
                    </div>
                    <div style="font-size:0.82rem;color:#64748B;">Incertidumbre: ±{amplitud:,.1f} mil t</div>
                    <hr style="margin:10px 0;border:none;border-top:1px solid #E2ECE4;">
                    <div style="font-size:0.83rem;color:#334155;">🤖 Modelo aplicado: <b>{html.escape(str(fila['modelo']))}</b></div>
                </div>""",
                unsafe_allow_html=True,
            )

    with col_chart:
        with st.container(border=True):
            fig_pr = go.Figure()
            fig_pr.add_trace(
                go.Scatter(
                    x=list(p_crop["fecha"]) + list(p_crop["fecha"][::-1]),
                    y=list(p_crop["limite_superior"]) + list(p_crop["limite_inferior"][::-1]),
                    fill="toself",
                    fillcolor="rgba(217, 119, 6, 0.14)",
                    line=dict(width=0),
                    name="Intervalo 95 %",
                    hoverinfo="skip",
                )
            )
            fig_pr.add_trace(
                go.Scatter(
                    x=h_crop["fecha"],
                    y=h_crop["produccion_miles_t"],
                    name="Histórico BCRP",
                    mode="lines",
                    line=dict(color="#1E293B", width=2.4),
                    hovertemplate="<b>%{x|%b %Y}</b> (Real)<br>%{y:,.1f} mil t<extra></extra>",
                )
            )
            if len(h_crop) and len(p_crop):
                fig_pr.add_trace(
                    go.Scatter(
                        x=[h_crop["fecha"].iloc[-1], p_crop["fecha"].iloc[0]],
                        y=[h_crop["produccion_miles_t"].iloc[-1], p_crop["pronostico_miles_t"].iloc[0]],
                        mode="lines",
                        line=dict(color=AMBAR, width=2, dash="dot"),
                        showlegend=False,
                        hoverinfo="skip",
                    )
                )
            fig_pr.add_trace(
                go.Scatter(
                    x=p_crop["fecha"],
                    y=p_crop["pronostico_miles_t"],
                    name="Pronóstico",
                    mode="lines+markers",
                    line=dict(color=AMBAR, width=3, dash="dash"),
                    marker=dict(size=6, color=AMBAR),
                    customdata=list(zip(p_crop["limite_inferior"], p_crop["limite_superior"])),
                    hovertemplate="<b>%{x|%b %Y}</b> (Pronóstico)<br>Esperado: %{y:,.1f} mil t<br>IC 95%: %{customdata[0]:,.1f} – %{customdata[1]:,.1f}<extra></extra>",
                )
            )
            fig_pr.add_trace(
                go.Scatter(
                    x=[fila["fecha"]],
                    y=[fila["pronostico_miles_t"]],
                    mode="markers",
                    name="Mes consultado",
                    marker=dict(size=12, color=ROJO, line=dict(color="#FFFFFF", width=2)),
                    hoverinfo="skip",
                )
            )
            fig_pr.add_vrect(
                x0=p_crop["fecha"].min(),
                x1=p_crop["fecha"].max(),
                fillcolor="rgba(254, 243, 199, 0.22)",
                layer="below",
                line_width=0,
            )
            fig_pr.add_vline(x=fila["fecha"], line_dash="dot", line_color="#64748B")
            style_fig(
                fig_pr,
                title=f"Pronóstico mensual de {cs_p} hasta {p_crop['fecha'].max():%b %Y}",
                height=395,
                yaxis_title="Miles de toneladas",
            )
            fig_pr.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
            st.plotly_chart(fig_pr, config=PLOT_CFG, width="stretch")

    c_mod, c_all = st.columns([1, 1.2], gap="medium")
    with c_mod:
        with st.container(border=True):
            anu_c = anu[(anu["cultivo"] == cs_p) & (anu["anio"].isin([2023, 2024, 2025]))].sort_values("anio")
            tray = pd.concat(
                [
                    pd.DataFrame({"anio": anu_c["anio"].astype(str), "valor": anu_c["produccion_miles_t"], "tipo": "Real BCRP"}),
                    pd.DataFrame(
                        {
                            "anio": ["2026*", "2027*"],
                            "valor": [p26_cierre, p27_crop],
                            "tipo": ["2026 Real + Pron.", "Pronóstico 2027"],
                        }
                    ),
                ],
                ignore_index=True,
            )
            fig_tray = px.bar(
                tray,
                x="anio",
                y="valor",
                color="tipo",
                text="valor",
                color_discrete_map={
                    "Real BCRP": VERDE_MEDIO,
                    "2026 Real + Pron.": "#66BB6A",
                    "Pronóstico 2027": AMBAR,
                },
            )
            fig_tray.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
            style_fig(fig_tray, title=f"Trayectoria anual de {cs_p} (*proyectado)", height=260, yaxis_title="Miles de t")
            fig_tray.update_yaxes(range=[0, tray["valor"].max() * 1.22])
            fig_tray.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title=""))
            st.plotly_chart(fig_tray, config=PLOT_CFG, width="stretch")

            metric_sel = st.radio(
                "Métrica de evaluación (prueba 2025–2026)",
                ["MAE", "RMSE", "MAPE"],
                horizontal=True,
                key="c3_met",
            )
            met_plot = met_crop.copy()
            met_plot["es_ganador"] = met_plot["modelo"].eq(info_p["modelo"]).map({True: "Elegido (menor MAE)", False: "Alternativo"})
            if met_plot[metric_sel].isna().all():
                st.info(f"La métrica **MAPE** no está definida para **{cs_p}** porque existen meses cercanos a cero. Utiliza **MAE** o **RMSE**.")
            else:
                fig_m = px.bar(
                    met_plot.sort_values(metric_sel),
                    x="modelo",
                    y=metric_sel,
                    color="es_ganador",
                    color_discrete_map={"Elegido (menor MAE)": VERDE_MEDIO, "Alternativo": "#CBD5E1"},
                    text=metric_sel,
                )
                fig_m.update_traces(texttemplate="%{text:.2f}", textposition="outside", cliponaxis=False)
                y_m = "Error (%)" if metric_sel == "MAPE" else f"{metric_sel} (miles de t)"
                style_fig(fig_m, title=f"Comparación de modelos ({metric_sel})", height=260, yaxis_title=y_m)
                fig_m.update_yaxes(range=[0, met_plot[metric_sel].max() * 1.24])
                fig_m.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title=""))
                st.plotly_chart(fig_m, config=PLOT_CFG, width="stretch")

    with c_all:
        with st.container(border=True):
            vista_27 = st.radio("Panorama 2027 vs 2025 (28 productos)", ["Variación %", "Cambio neto (mil t)"], horizontal=True, key="c3_27")
            comp27 = pd.DataFrame(
                {
                    "real": cul.set_index("cultivo")["produccion_ultimo_anio"],
                    "pron27": pron_27_crop,
                }
            ).dropna()
            comp27["var_pct"] = (comp27["pron27"] / comp27["real"] - 1) * 100
            comp27["diff_t"] = comp27["pron27"] - comp27["real"]
            col_27 = "var_pct" if vista_27 == "Variación %" else "diff_t"
            lbl_27 = f"Variación % 2027 vs {ult_anio}" if vista_27 == "Variación %" else f"Cambio neto (mil t) 2027 vs {ult_anio}"

            fig_27 = px.bar(
                comp27.sort_values(col_27).reset_index(),
                x=col_27,
                y="cultivo",
                orientation="h",
                color=col_27,
                color_continuous_scale="RdYlGn",
                color_continuous_midpoint=0,
                custom_data=["real", "pron27", "var_pct", "diff_t"],
            )
            fig_27.add_vline(x=0, line_color="#64748B", line_width=1)
            fig_27.update_coloraxes(showscale=False)
            fig_27.update_traces(
                hovertemplate="<b>%{y}</b><br>Real 2025: %{customdata[0]:,.1f} mil t<br>Pronóstico 2027: %{customdata[1]:,.1f} mil t<br>Cambio: %{customdata[2]:+.1f} % (%{customdata[3]:+,.1f} mil t)<extra></extra>"
            )
            style_fig(fig_27, title=f"Expectativa 2027 frente a {ult_anio}", height=565, xaxis_title=lbl_27)
            st.plotly_chart(fig_27, config=PLOT_CFG, width="stretch")

    with st.expander(f"📅 Ver tabla mensual de pronóstico para {cs_p}", expanded=False):
        df_show = p_crop[["fecha", "pronostico_miles_t", "limite_inferior", "limite_superior", "modelo"]].copy()
        df_show["fecha"] = df_show["fecha"].dt.strftime("%Y-%m")
        st.dataframe(
            df_show,
            hide_index=True,
            width="stretch",
            column_config={
                "fecha": "Mes",
                "pronostico_miles_t": st.column_config.NumberColumn("Pronóstico (mil t)", format="%,.2f"),
                "limite_inferior": st.column_config.NumberColumn("Límite inf. 95 %", format="%,.2f"),
                "limite_superior": st.column_config.NumberColumn("Límite sup. 95 %", format="%,.2f"),
                "modelo": "Modelo",
            },
        )
        st.download_button(
            f"⬇️ Descargar pronóstico de {cs_p} (CSV)",
            df_show.to_csv(index=False).encode("utf-8-sig"),
            f"pronostico_{cs_p.lower().replace(' ', '_')}.csv",
            mime="text/csv",
        )

# ---------------------------------------------------------------------------
# TAB 5: PROYECTO Y METODOLOGÍA
# ---------------------------------------------------------------------------
with t5:
    c_a, c_b = st.columns(2, gap="medium")
    with c_a:
        st.markdown(
            f"""<div class="info-panel">
                <h3 style="margin-top:0;color:#14532D;">🎓 Proyecto Final · Visualización de Datos</h3>
                <p><b>Universidad Nacional del Altiplano – Puno</b><br>
                Escuela Profesional de Ingeniería de Sistemas</p>
                <p><b>Integrantes:</b><br>
                • Limache Mamani, Garen Nicole<br>
                • Mendoza Pari, Kenyo<br>
                • Vilchez Copa, Fiorela Maryori</p>
                <p style="margin-bottom:0;"><b>Fuente de datos:</b> Banco Central de Reserva del Perú (BCRPData),
                producción agropecuaria mensual en miles de toneladas ({men['fecha'].min():%m/%Y}–{men['fecha'].max():%m/%Y}).</p>
            </div>""",
            unsafe_allow_html=True,
        )
    with c_b:
        st.markdown(
            """<div class="info-panel">
                <h3 style="margin-top:0;color:#14532D;">🧪 Metodología Estadística y Modelos</h3>
                <ul style="padding-left:18px;margin-bottom:0;line-height:1.68;">
                    <li><b>Tendencia de largo plazo:</b> Pendiente no paramétrica de Sen y prueba de Mann-Kendall (α = 5 %).</li>
                    <li><b>Estacionalidad:</b> Índice estacional mensual normalizado (1.0 = promedio anual).</li>
                    <li><b>Modelos evaluados (prueba 2025–2026):</b> Ingenuo estacional, Suavizamiento exponencial Holt-Winters y SARIMA(1,0,1)(1,1,1)<sub>12</sub>.</li>
                    <li><b>Selección:</b> Se asigna automáticamente el modelo con menor error absoluto medio (MAE) por cada producto.</li>
                </ul>
            </div>""",
            unsafe_allow_html=True,
        )

    d1, d2 = st.columns(2)
    d1.download_button(
        "⬇️ Descargar pronóstico completo (CSV)",
        pron.to_csv(index=False).encode("utf-8-sig"),
        "pronostico_agro_peru.csv",
        mime="text/csv",
        width="stretch",
    )
    d2.download_button(
        "⬇️ Descargar resumen de tendencias y modelos (CSV)",
        cul_stats.to_csv(index=False).encode("utf-8-sig"),
        "resumen_cultivos_agro_peru.csv",
        mime="text/csv",
        width="stretch",
    )

st.markdown(
    f"""<div class="footer-note">
        <span>🌾 Producción Agropecuaria del Perú · UNA Puno – Ingeniería de Sistemas</span>
        <span>Fuente: BCRPData ({men['fecha'].min():%Y}–{men['fecha'].max():%Y}) · Pronóstico 2026–2027</span>
    </div>""",
    unsafe_allow_html=True,
)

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

POWERBI_URL = ""  # Pegar aquí el enlace "Publicar en la web" de Power BI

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

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.block-container {
    padding-top: 1.25rem;
    padding-bottom: 2.5rem;
    max-width: 1380px;
}

/* Hero Banner */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, #0F3D22 0%, #1B5E20 55%, #388E3C 100%);
    color: #FFFFFF;
    padding: 26px 30px;
    border-radius: 18px;
    margin-bottom: 18px;
    box-shadow: 0 12px 28px -10px rgba(20, 83, 45, 0.35);
}
.hero::after {
    content: "";
    position: absolute;
    right: -60px;
    top: -60px;
    width: 240px;
    height: 240px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.14) 0%, rgba(255,255,255,0) 70%);
    pointer-events: none;
}
.hero-title {
    margin: 0;
    font-size: 1.85rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.2;
}
.hero-sub {
    margin: 6px 0 14px 0;
    font-size: 0.96rem;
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
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.22);
    font-size: 0.78rem;
    font-weight: 600;
    color: #FFFFFF;
    backdrop-filter: blur(4px);
}

/* KPI Cards */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2ECE4;
    border-radius: 14px;
    padding: 16px 18px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    border-top: 4px solid #1B5E20;
    height: 100%;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(20, 83, 45, 0.08);
}
.kpi-label {
    font-size: 0.80rem;
    font-weight: 600;
    color: #52655A;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 6px;
}
.kpi-value {
    font-size: 1.65rem;
    font-weight: 800;
    color: #132A1E;
    line-height: 1.15;
    margin-bottom: 6px;
}
.kpi-delta {
    display: inline-block;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 3px 9px;
    border-radius: 999px;
}
.kpi-delta.up { background: #E8F5E9; color: #1B5E20; }
.kpi-delta.down { background: #FFEBEE; color: #B71C1C; }
.kpi-delta.flat { background: #F1F5F9; color: #475569; }
.kpi-delta.warn { background: #FEF3C7; color: #92400E; }

/* Section Headers & Panels */
.sec-head {
    margin: 14px 0 8px 0;
}
.sec-head h3 {
    margin: 0;
    font-size: 1.1rem;
    font-weight: 700;
    color: #132A1E;
}
.sec-head p {
    margin: 2px 0 0 0;
    font-size: 0.85rem;
    color: #5A6B60;
}

.info-panel {
    background: #FFFFFF;
    border: 1px solid #E2ECE4;
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
    margin-bottom: 12px;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: #EAF0EB;
    padding: 5px;
    border-radius: 12px;
    margin-bottom: 14px;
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
    color: #1B5E20 !important;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08);
}

@media (max-width: 768px) {
    .block-container { padding: 0.75rem 0.75rem 2rem 0.75rem; }
    .hero { padding: 18px 18px; border-radius: 14px; }
    .hero-title { font-size: 1.38rem; }
    .kpi-value { font-size: 1.4rem; }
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
        margin=dict(t=48 if title else 24, b=36, l=16, r=16),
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

# Precalcular agregados globales
tot_anual = anu.groupby("anio", as_index=False)["produccion_miles_t"].sum()
prod_ult = float(tot_anual.loc[tot_anual["anio"] == ult_anio, "produccion_miles_t"].iloc[0])
prod_prev = float(tot_anual.loc[tot_anual["anio"] == ult_anio - 1, "produccion_miles_t"].iloc[0])
var_anual_pct = (prod_ult / prod_prev - 1) * 100

ytd_actual = float(men[(men["anio"] == anios_men_max) & (men["mes"] <= mes_max_2026)]["produccion_miles_t"].sum())
ytd_prev = float(men[(men["anio"] == anios_men_max - 1) & (men["mes"] <= mes_max_2026)]["produccion_miles_t"].sum())
var_ytd_pct = (ytd_actual / ytd_prev - 1) * 100 if ytd_prev else 0.0

cul_stats = cul.copy()
cul_stats["tasa_anual_pct"] = (cul_stats["pendiente_sen_miles_t_anio"] / cul_stats["produccion_ultimo_anio"]) * 100
cul_stats["participacion_pct"] = (cul_stats["produccion_ultimo_anio"] / prod_ult) * 100

# Hero header
n_crec = int((cul["tendencia"] == "Creciente").sum())
st.markdown(
    f"""<div class="hero">
        <div class="hero-title">🌾 Producción Agropecuaria del Perú</div>
        <div class="hero-sub">Panel interactivo de tendencias históricas, estacionalidad y pronósticos mensuales · Serie BCRPData</div>
        <div class="badge-row">
            <span class="badge">📦 {len(cultivos_orden)} productos analizados</span>
            <span class="badge">📅 Histórico {men['fecha'].min():%b %Y} – {men['fecha'].max():%b %Y}</span>
            <span class="badge">🔮 Pronóstico {pron['fecha'].min():%b %Y} – {pron['fecha'].max():%b %Y}</span>
            <span class="badge">📈 {n_crec}/{len(cul)} con tendencia creciente</span>
        </div>
    </div>""",
    unsafe_allow_html=True,
)

t1, t2, t3, t4, t5, t6 = st.tabs([
    "📊 Panorama",
    "📈 Tendencias",
    "🌱 Por cultivo",
    "🔮 Pronóstico",
    "📉 Power BI",
    "ℹ️ Proyecto",
])

# ---------------------------------------------------------------------------
# TAB 1: PANORAMA EJECUTIVO
# ---------------------------------------------------------------------------
with t1:
    k = st.columns(4)
    kpi_card(
        k[0],
        f"Producción total {ult_anio}",
        f"{prod_ult / 1000:,.1f} M t",
        f"{var_anual_pct:+.1f} % vs {ult_anio - 1}",
        "up" if var_anual_pct >= 0 else "down",
        VERDE,
    )
    mes_fin_lbl = MESES_ORDEN[mes_max_2026 - 1]
    kpi_card(
        k[1],
        f"Avance {anios_men_max} (Ene–{mes_fin_lbl})",
        f"{ytd_actual / 1000:,.1f} M t",
        f"{var_ytd_pct:+.1f} % vs Ene–{mes_fin_lbl} {anios_men_max - 1}",
        "up" if var_ytd_pct >= 0 else "down",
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
    c_left, c_right = st.columns([1.05, 1.15], gap="large")

    with c_left:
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
        style_fig(fig_top, title=f"Top 10 productos por volumen ({ult_anio})", height=410, xaxis_title="Miles de toneladas")
        fig_top.update_xaxes(range=[0, top10["produccion_ultimo_anio"].max() * 1.16])
        st.plotly_chart(fig_top, width="stretch")

    with c_right:
        tot_anual["millones_t"] = tot_anual["produccion_miles_t"] / 1000
        fig_macro = go.Figure()
        fig_macro.add_trace(
            go.Scatter(
                x=tot_anual["anio"],
                y=tot_anual["millones_t"],
                mode="lines+markers",
                name="Producción nacional",
                line=dict(color=VERDE, width=3),
                marker=dict(size=7, color=VERDE_OSCURO),
                fill="tozeroy",
                fillcolor="rgba(46, 125, 50, 0.10)",
                hovertemplate="<b>Año %{x}</b><br>Total nacional: %{y:,.2f} M t<extra></extra>",
            )
        )
        style_fig(
            fig_macro,
            title=f"Producción nacional agregada ({int(tot_anual['anio'].min())}–{ult_anio})",
            height=410,
            xaxis_title="Año",
            yaxis_title="Millones de toneladas",
        )
        fig_macro.update_yaxes(range=[tot_anual["millones_t"].min() * 0.88, tot_anual["millones_t"].max() * 1.06])
        st.plotly_chart(fig_macro, width="stretch")

    section_header(
        "Comparativa histórica de productos",
        "Alterna entre volumen absoluto y crecimiento relativo (Base 2007 = 100) para comparar cultivos grandes y emergentes.",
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
        fig_comp.update_traces(line=dict(width=2.5), marker=dict(size=6))
        style_fig(fig_comp, height=380, xaxis_title="Año", yaxis_title=y_lbl, hovermode="x unified")
        fig_comp.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=""))
        st.plotly_chart(fig_comp, width="stretch")
    else:
        st.info("Selecciona al menos un producto para visualizar su evolución.")

    section_header("Estructura productiva del último año completo", f"Participación proporcional de los {len(cul_stats)} productos en {ult_anio}.")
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
    fig_tree.update_layout(margin=dict(t=12, b=12, l=8, r=8), height=390)
    st.plotly_chart(fig_tree, width="stretch")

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
        "Mayor expansión anual",
        top_sen["cultivo"],
        f"+{top_sen['pendiente_sen_miles_t_anio']:,.1f} mil t/año",
        "up",
        VERDE_MEDIO,
    )
    kpi_card(
        k[3],
        "Mayor ritmo relativo",
        top_pct["cultivo"],
        f"+{top_pct['tasa_anual_pct']:.1f} % anual · τ = {top_tau['tau']:.2f} ({top_tau['cultivo']})",
        "up",
        AMBAR,
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    ft1, ft2 = st.columns([1.2, 1.5])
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
        "Pendiente de Sen (mil t/año)": ("pendiente_sen_miles_t_anio", "Pendiente de Sen (miles de t/año)", ",.1f"),
        "Tasa anual (% sobre 2025)": ("tasa_anual_pct", "Crecimiento anual estimado (%)", ".1f"),
        "Coeficiente τ de Kendall": ("tau", "Tau de Mann-Kendall (τ)", ".2f"),
    }
    col_val, lbl_val, fmt_val = col_map[metrica_tend]
    df_t = df_t.sort_values(col_val)

    c1, c2 = st.columns([1.1, 1.0], gap="large")
    with c1:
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
        style_fig(fig_tbar, title=f"Ranking: {metrica_tend}", height=640, xaxis_title=lbl_val)
        fig_tbar.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title=""))
        st.plotly_chart(fig_tbar, width="stretch")

    with c2:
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
        fig_scat.add_vline(x=0, line_dash="dot", line_color="#94A3B8")
        fig_scat.add_hline(y=0, line_dash="dot", line_color="#94A3B8")
        fig_scat.update_traces(
            textposition="top center",
            hovertemplate="<b>%{customdata[0]}</b><br>Tau (τ): %{x:.3f}<br>Ritmo anual: %{y:+.2f} %<br>Pendiente Sen: %{customdata[1]:+.1f} mil t/año<br>Prod. 2025: %{customdata[3]:,.0f} mil t<extra></extra>",
        )
        style_fig(
            fig_scat,
            title="Mapa estratégico: Consistencia (τ) vs. Ritmo (%)",
            height=640,
            xaxis_title="Consistencia de tendencia (Tau de Kendall)",
            yaxis_title="Tasa anual (% respecto a 2025)",
        )
        fig_scat.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title=""))
        st.plotly_chart(fig_scat, width="stretch")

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
    fc1, fc2, fc3 = st.columns([1.6, 1.4, 1.0])
    cs = fc1.selectbox("Elige un producto", cultivos_orden, key="c2")
    ventana = fc2.radio("Ventana histórica", ["Todo (2007–2026)", "Últimos 5 años", "Últimos 2 años"], horizontal=True, key="c2_win")
    mostrar_ma = fc3.checkbox("Media móvil 12m", value=True, key="c2_ma")

    info = cul_stats.set_index("cultivo").loc[cs]
    est_c = est[est["cultivo"] == cs].copy()
    est_c["mes"] = pd.Categorical(est_c["mes"], categories=MESES_ORDEN, ordered=True)
    est_c = est_c.sort_values("mes")
    idx_pico = float(est_c.loc[est_c["mes"] == info["mes_pico"], "indice_estacional"].iloc[0])
    idx_bajo = float(est_c.loc[est_c["mes"] == info["mes_bajo"], "indice_estacional"].iloc[0])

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

    s_full = men[men["cultivo"] == cs].sort_values("fecha").copy()
    s_full["ma12"] = s_full["produccion_miles_t"].rolling(12).mean()
    if ventana == "Últimos 5 años":
        s_plot = s_full[s_full["fecha"] >= s_full["fecha"].max() - pd.DateOffset(years=5)]
    elif ventana == "Últimos 2 años":
        s_plot = s_full[s_full["fecha"] >= s_full["fecha"].max() - pd.DateOffset(years=2)]
    else:
        s_plot = s_full

    fig_ser = go.Figure()
    fig_ser.add_trace(
        go.Scatter(
            x=s_plot["fecha"],
            y=s_plot["produccion_miles_t"],
            name="Producción mensual",
            mode="lines",
            line=dict(color="#81C784", width=1.8),
            fill="tozeroy",
            fillcolor="rgba(129, 199, 132, 0.18)",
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
    style_fig(fig_ser, title=f"Serie mensual de {cs}", height=360, yaxis_title="Miles de toneladas", hovermode="x unified")
    fig_ser.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    st.plotly_chart(fig_ser, width="stretch")

    c1, c2 = st.columns(2, gap="large")
    with c1:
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
        style_fig(fig_est, title="Calendario estacional (1.0 = promedio anual)", height=360, yaxis_title="Índice estacional")
        fig_est.update_yaxes(range=[0, max(est_c["indice_estacional"].max() * 1.18, 1.15)])
        fig_est.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=""))
        st.plotly_chart(fig_est, width="stretch")

    with c2:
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
                    line=dict(color=paleta_yoy[i % len(paleta_yoy)], width=3.2 if es_ultimo else 2, dash="solid"),
                    marker=dict(size=7 if es_ultimo else 5),
                    hovertemplate=f"<b>{yr} · %{{x}}</b><br>%{{y:,.1f}} mil t<extra></extra>",
                )
            )
        style_fig(fig_yoy, title="Comparativa interanual mensual (últimos 4 años)", height=360, yaxis_title="Miles de toneladas", hovermode="x unified")
        fig_yoy.update_xaxes(categoryorder="array", categoryarray=MESES_ORDEN)
        fig_yoy.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
        st.plotly_chart(fig_yoy, width="stretch")

    piv = s_full.pivot_table(index="anio", columns="mes", values="produccion_miles_t")
    piv.columns = [MESES_ORDEN[int(m) - 1] for m in piv.columns]
    fig_hm = px.imshow(
        piv,
        aspect="auto",
        color_continuous_scale="Greens",
        labels=dict(x="Mes", y="Año", color="Mil t"),
    )
    fig_hm.update_traces(hovertemplate="<b>%{y} · %{x}</b><br>Producción: %{z:,.1f} mil t<extra></extra>")
    style_fig(fig_hm, title=f"Mapa de calor histórico de {cs} (Año × Mes)", height=390)
    st.plotly_chart(fig_hm, width="stretch")

# ---------------------------------------------------------------------------
# TAB 4: PRONÓSTICO (2026–2027) Y EVALUACIÓN DE MODELOS
# ---------------------------------------------------------------------------
with t4:
    fp1, fp2 = st.columns([1.6, 1.4])
    cs_p = fp1.selectbox("Producto a pronosticar", cultivos_orden, key="c3")
    ctx_hist = fp2.radio("Contexto histórico en gráfico", ["Desde 2022", "Desde 2024", "Desde 2019"], horizontal=True, key="c3_ctx")

    p_crop = pron[pron["cultivo"] == cs_p].sort_values("fecha").copy()
    info_p = cul_stats.set_index("cultivo").loc[cs_p]
    met_crop = met[met["cultivo"] == cs_p].copy()

    p27_crop = float(p_crop[p_crop["fecha"].dt.year == 2027]["pronostico_miles_t"].sum())
    var_27_crop = (p27_crop / float(info_p["produccion_ultimo_anio"]) - 1) * 100
    prom_pron = float(p_crop["pronostico_miles_t"].mean())
    pico_row = p_crop.loc[p_crop["pronostico_miles_t"].idxmax()]

    k = st.columns(4)
    mape_txt = f" · MAPE {info_p['MAPE']:.1f} %" if pd.notna(info_p["MAPE"]) else ""
    kpi_card(
        k[0],
        "Modelo seleccionado",
        info_p["modelo"],
        f"MAE prueba: {info_p['MAE']:.2f} mil t{mape_txt}",
        "flat",
        VERDE,
    )
    kpi_card(
        k[1],
        "Proyección anual 2027",
        f"{p27_crop:,.0f} mil t",
        f"{var_27_crop:+.1f} % vs real {ult_anio}",
        "up" if var_27_crop >= 0 else "down",
        VERDE_MEDIO if var_27_crop >= 0 else ROJO,
    )
    kpi_card(
        k[2],
        "Promedio mensual proyectado",
        f"{prom_pron:,.1f} mil t",
        f"Horizonte {p_crop['fecha'].min():%b %Y} – {p_crop['fecha'].max():%b %Y}",
        "flat",
        GRIS_PIZARRA,
    )
    kpi_card(
        k[3],
        "Pico esperado del pronóstico",
        f"{pico_row['fecha']:%b %Y}",
        f"{pico_row['pronostico_miles_t']:,.1f} mil t estimadas",
        "up",
        AMBAR,
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    fecha_corte = {"Desde 2022": "2022-01-01", "Desde 2024": "2024-01-01", "Desde 2019": "2019-01-01"}[ctx_hist]
    h_crop = men[(men["cultivo"] == cs_p) & (men["fecha"] >= fecha_corte)].sort_values("fecha")

    col_ctrl, col_chart = st.columns([1, 2.25], gap="large")
    with col_ctrl:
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
            f"""<div class="info-panel" style="margin-top:10px;">
                <div style="font-size:0.82rem;color:#52655A;font-weight:600;text-transform:uppercase;">Intervalo de confianza 95 %</div>
                <div style="font-size:1.15rem;font-weight:700;color:#132A1E;margin:4px 0;">
                    {fila['limite_inferior']:,.1f} – {fila['limite_superior']:,.1f} mil t
                </div>
                <div style="font-size:0.83rem;color:#64748B;">Incertidumbre: ±{amplitud:,.1f} mil t</div>
                <hr style="margin:10px 0;border:none;border-top:1px solid #E2ECE4;">
                <div style="font-size:0.84rem;color:#334155;">🤖 Modelo aplicado: <b>{html.escape(str(fila['modelo']))}</b></div>
            </div>""",
            unsafe_allow_html=True,
        )

    with col_chart:
        fig_pr = go.Figure()
        # Banda IC 95%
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
        # Histórico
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
        # Conector suave entre último punto real y primer pronóstico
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
        # Pronóstico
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
        # Punto seleccionado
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
            height=410,
            yaxis_title="Miles de toneladas",
        )
        fig_pr.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
        st.plotly_chart(fig_pr, width="stretch")

    c_mod, c_all = st.columns([1, 1.2], gap="large")
    with c_mod:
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
            style_fig(fig_m, title=f"Comparación de modelos para {cs_p} ({metric_sel})", height=420, yaxis_title=y_m)
            fig_m.update_yaxes(range=[0, met_plot[metric_sel].max() * 1.2])
            fig_m.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=""))
            st.plotly_chart(fig_m, width="stretch")

    with c_all:
        vista_27 = st.radio("Panorama 2027 vs 2025 (28 productos)", ["Variación %", "Cambio neto (mil t)"], horizontal=True, key="c3_27")
        p27_all = pron[pron["fecha"].dt.year == 2027].groupby("cultivo")["pronostico_miles_t"].sum()
        comp27 = pd.DataFrame({"real": cul.set_index("cultivo")["produccion_ultimo_anio"], "pron27": p27_all}).dropna()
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
        style_fig(fig_27, title=f"Expectativa 2027 frente a {ult_anio}", height=560, xaxis_title=lbl_27)
        st.plotly_chart(fig_27, width="stretch")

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
# TAB 5: POWER BI
# ---------------------------------------------------------------------------
with t5:
    if POWERBI_URL:
        st.components.v1.iframe(POWERBI_URL, height=740)
    else:
        st.markdown(
            """<div class="info-panel" style="text-align:center;padding:38px 24px;">
                <div style="font-size:2.4rem;margin-bottom:8px;">📉</div>
                <h3 style="margin:0 0 8px 0;color:#132A1E;">Dashboard de Power BI pendiente de enlace</h3>
                <p style="color:#52655A;max-width:560px;margin:0 auto 14px auto;">
                    Cuando publiques tu reporte en Power BI (<b>Archivo → Insertar informe → Publicar en la web</b>),
                    pega el enlace en <code>POWERBI_URL</code> dentro de <code>app.py</code> y haz push a <code>main</code>.
                </p>
            </div>""",
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# TAB 6: PROYECTO Y METODOLOGÍA
# ---------------------------------------------------------------------------
with t6:
    c_a, c_b = st.columns(2, gap="large")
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
                <ul style="padding-left:18px;margin-bottom:0;line-height:1.65;">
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

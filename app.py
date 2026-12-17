import pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st

st.set_page_config(page_title="Producción Agrícola del Perú", page_icon="🌾", layout="wide")
POWERBI_URL = ""   # pegar aquí el enlace "Publicar en la web" de Power BI
VERDE = "#2E7D32"

st.markdown("""<style>
.hero{background:linear-gradient(120deg,#1B5E20,#558B2F);color:white;padding:22px 28px;border-radius:14px;margin-bottom:12px}
.hero h1{margin:0;font-size:1.9rem}.hero p{margin:4px 0 0;opacity:.9}
.card{background:#F3F6F2;border-radius:12px;padding:14px 16px;border-left:5px solid #2E7D32}
.card .v{font-size:1.6rem;font-weight:700;color:#1B5E20}.card .t{font-size:.85rem;color:#555}
</style>""", unsafe_allow_html=True)

@st.cache_data
def cargar():
    r = lambda n, **k: pd.read_csv(f"datos/{n}", encoding="utf-8-sig", **k)
    return (r("produccion_mensual.csv", parse_dates=["fecha"]), r("produccion_anual.csv"), r("cultivos.csv"),
            r("estacionalidad.csv"), r("metricas_modelos.csv"), r("pronostico.csv", parse_dates=["fecha"]))
men, anu, cul, est, met, pron = cargar()
ult = int(anu.anio.max()); cultivos = cul.sort_values("produccion_ultimo_anio", ascending=False).cultivo.tolist()

def card(col, titulo, valor):
    col.markdown(f'<div class="card"><div class="t">{titulo}</div><div class="v">{valor}</div></div>', unsafe_allow_html=True)

st.markdown(f"""<div class="hero"><h1>🌾 Producción Agrícola del Perú</h1>
<p>Tendencias y pronóstico mensual de {len(cultivos)} cultivos · BCRP {men.fecha.min():%Y}–{men.fecha.max():%Y}</p></div>""", unsafe_allow_html=True)

t1, t2, t3, t4, t5 = st.tabs(["📊 Panorama", "🌱 Por cultivo", "🔮 Pronóstico", "📈 Power BI", "ℹ️ Proyecto"])

with t1:
    tot = anu.groupby("anio").produccion_miles_t.sum()
    c = st.columns(4)
    card(c[0], f"Producción total {ult}", f"{tot[ult]/1000:,.1f} M t")
    card(c[1], f"Variación vs {ult-1}", f"{(tot[ult]/tot[ult-1]-1)*100:+.1f} %")
    card(c[2], "Cultivos con tendencia creciente", f"{(cul.tendencia=='Creciente').sum()} de {len(cul)}")
    card(c[3], "Cultivo principal", cultivos[0])
    a, b = st.columns([1, 1.3])
    top = cul.nlargest(10, "produccion_ultimo_anio").sort_values("produccion_ultimo_anio")
    a.plotly_chart(px.bar(top, x="produccion_ultimo_anio", y="cultivo", orientation="h", color_discrete_sequence=[VERDE],
        labels={"produccion_ultimo_anio": "Miles de toneladas", "cultivo": ""}, title=f"Top 10 cultivos, {ult}"), width="stretch")
    sel = b.multiselect("Comparar cultivos", cultivos, cultivos[:4])
    b.plotly_chart(px.line(anu[anu.cultivo.isin(sel)], x="anio", y="produccion_miles_t", color="cultivo", markers=True,
        labels={"anio": "Año", "produccion_miles_t": "Miles de toneladas", "cultivo": ""}, title="Evolución anual"), width="stretch")
    st.plotly_chart(px.bar(cul.sort_values("pendiente_sen_miles_t_anio"), x="pendiente_sen_miles_t_anio", y="cultivo", color="tendencia",
        orientation="h", height=650, color_discrete_map={"Creciente": VERDE, "Decreciente": "#C62828", "Sin tendencia": "#9E9E9E"},
        labels={"pendiente_sen_miles_t_anio": "Cambio por año (miles de t, pendiente de Sen)", "cultivo": "", "tendencia": ""},
        title="Tendencia de largo plazo por cultivo (Mann-Kendall, 5 %)"), width="stretch")

with t2:
    cs = st.selectbox("Elige un cultivo", cultivos, key="c2"); info = cul.set_index("cultivo").loc[cs]
    c = st.columns(4)
    card(c[0], f"Producción {ult}", f"{info.produccion_ultimo_anio:,.0f} mil t")
    card(c[1], "Tendencia", info.tendencia)
    card(c[2], "Mes de mayor cosecha", info.mes_pico)
    card(c[3], "Mes de menor producción", info.mes_bajo)
    s = men[men.cultivo == cs].set_index("fecha").produccion_miles_t
    fig = go.Figure([go.Scatter(x=s.index, y=s, name="Mensual", line=dict(color="#A5D6A7")),
                     go.Scatter(x=s.index, y=s.rolling(12).mean(), name="Media móvil 12 meses", line=dict(color=VERDE, width=3))])
    fig.update_layout(title=f"Producción mensual de {cs}", yaxis_title="Miles de toneladas", legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig, width="stretch")
    a, b = st.columns(2)
    e = est[est.cultivo == cs]
    a.plotly_chart(px.bar(e, x="mes", y="indice_estacional", color="indice_estacional", color_continuous_scale="RdYlGn",
        labels={"mes": "", "indice_estacional": "Índice (1 = promedio)"}, title="Calendario de cosecha").update_coloraxes(showscale=False), width="stretch")
    piv = men[men.cultivo == cs].pivot_table(index="anio", columns="mes", values="produccion_miles_t")
    b.plotly_chart(px.imshow(piv, aspect="auto", color_continuous_scale="Greens", labels=dict(x="Mes", y="Año", color="Miles t"),
        title="Producción por año y mes"), width="stretch")

with t3:
    cs = st.selectbox("Elige un cultivo", cultivos, key="c3")
    p = pron[pron.cultivo == cs]; h = men[(men.cultivo == cs) & (men.fecha >= "2021-01-01")]
    a, b = st.columns([1, 2.4])
    with a:
        mes = st.select_slider("Mes a consultar", options=p.fecha.dt.strftime("%Y-%m").tolist())
        r = p[p.fecha.dt.strftime("%Y-%m") == mes].iloc[0]
        card(st, f"Producción esperada {mes}", f"{r.pronostico_miles_t:,.1f} mil t")
        st.caption(f"Intervalo 95 %: {r.limite_inferior:,.1f} – {r.limite_superior:,.1f} mil t")
        mm = h[h.mes == r.fecha.month].tail(1)
        if len(mm):
            v = (r.pronostico_miles_t / mm.produccion_miles_t.iloc[0] - 1) * 100
            st.metric(f"Frente a {mm.fecha.iloc[0]:%b %Y}", f"{v:+.1f} %")
        st.info(f"Modelo usado: **{r.modelo}**")
    fig = go.Figure([
        go.Scatter(x=list(p.fecha) + list(p.fecha[::-1]), y=list(p.limite_superior) + list(p.limite_inferior[::-1]),
                   fill="toself", fillcolor="rgba(198,40,40,.15)", line=dict(width=0), name="Intervalo 95 %"),
        go.Scatter(x=h.fecha, y=h.produccion_miles_t, name="Histórico", line=dict(color="#1B1B1B")),
        go.Scatter(x=p.fecha, y=p.pronostico_miles_t, name="Pronóstico", line=dict(color="#C62828", dash="dash"))])
    fig.add_vline(x=r.fecha, line_dash="dot", line_color="gray")
    fig.update_layout(title=f"Pronóstico de {cs} hasta {p.fecha.max():%B %Y}", yaxis_title="Miles de toneladas", legend=dict(orientation="h", y=1.1))
    b.plotly_chart(fig, width="stretch")
    a, b = st.columns(2)
    p27 = pron[pron.fecha.dt.year == 2027].groupby("cultivo").pronostico_miles_t.sum()
    comp = pd.DataFrame({"real": cul.set_index("cultivo").produccion_ultimo_anio, "pron": p27}).dropna()
    comp["var"] = (comp.pron / comp.real - 1) * 100
    a.plotly_chart(px.bar(comp.sort_values("var").reset_index(), x="var", y="cultivo", orientation="h", height=600,
        color="var", color_continuous_scale="RdYlGn", color_continuous_midpoint=0,
        labels={"var": f"Variación % 2027 vs {ult}", "cultivo": ""}, title=f"Cambio esperado 2027 frente a {ult}").update_coloraxes(showscale=False), width="stretch")
    b.plotly_chart(px.bar(met[met.cultivo == cs], x="modelo", y="MAPE", color="modelo", text_auto=".1f",
        labels={"MAPE": "Error porcentual (MAPE %)", "modelo": ""}, title="Comparación de modelos (prueba 2025–2026)"), width="stretch")
    b.dataframe(p[["fecha", "pronostico_miles_t", "limite_inferior", "limite_superior"]].assign(fecha=p.fecha.dt.strftime("%Y-%m")),
                hide_index=True, width="stretch", height=230)

with t4:
    if POWERBI_URL:
        st.components.v1.iframe(POWERBI_URL, height=720)
    else:
        st.info("Aquí se mostrará el dashboard de Power BI cuando se publique.")

with t5:
    st.markdown(f"""
### Proyecto Final · Visualización de Datos
**Universidad Nacional del Altiplano – Puno**, Escuela Profesional de Ingeniería de Sistemas

**Integrantes:** Limache Mamani, Garen Nicole · Mendoza Pari, Kenyo · Vilchez Copa, Fiorela Maryori

**Datos:** Banco Central de Reserva del Perú (BCRPData), producción agropecuaria mensual en miles de toneladas, {men.fecha.min():%m/%Y}–{men.fecha.max():%m/%Y}.

**Métodos:** tendencia con pendiente de Sen y prueba de Mann-Kendall; índice estacional; modelos ingenuo estacional, Holt-Winters y SARIMA(1,0,1)(1,1,1)12, evaluados con datos de 2025–2026; se elige el de menor MAE por cultivo.
""")
    st.download_button("Descargar pronóstico (CSV)", pron.to_csv(index=False).encode("utf-8-sig"), "pronostico.csv")

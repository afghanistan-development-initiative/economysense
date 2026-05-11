import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="EconomySense — ADI", page_icon="📈", layout="wide")

st.markdown("""
<style>
.metric-card {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 12px; padding: 1.2rem; text-align: center;
}
.metric-value { font-size: 2rem; font-weight: 700; }
.metric-label { font-size: 0.8rem; color: #9999bb; text-transform: uppercase; letter-spacing: 0.1em; }
.crisis-box {
    background: linear-gradient(135deg, #0a1a0a, #1a2d1a);
    border: 1px solid rgba(80,200,80,0.3);
    border-radius: 12px; padding: 1.2rem; margin: 0.5rem 0;
}
.info-box {
    background: linear-gradient(135deg, #1a1a0a, #2d2d0a);
    border: 1px solid rgba(247,183,79,0.3);
    border-radius: 12px; padding: 1.2rem; margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)

ALL_COUNTRIES = {
    "Afghanistan": "AF", "Albania": "AL", "Algeria": "DZ", "Angola": "AO",
    "Argentina": "AR", "Armenia": "AM", "Australia": "AU", "Austria": "AT",
    "Azerbaijan": "AZ", "Bangladesh": "BD", "Belarus": "BY", "Belgium": "BE",
    "Bolivia": "BO", "Brazil": "BR", "Bulgaria": "BG", "Cambodia": "KH",
    "Cameroon": "CM", "Canada": "CA", "Chile": "CL", "China": "CN",
    "Colombia": "CO", "Congo, Dem. Rep.": "CD", "Croatia": "HR",
    "Czech Republic": "CZ", "Denmark": "DK", "Ecuador": "EC", "Egypt": "EG",
    "Ethiopia": "ET", "Finland": "FI", "France": "FR", "Georgia": "GE",
    "Germany": "DE", "Ghana": "GH", "Greece": "GR", "Guatemala": "GT",
    "Honduras": "HN", "Hungary": "HU", "India": "IN", "Indonesia": "ID",
    "Iran": "IR", "Iraq": "IQ", "Ireland": "IE", "Israel": "IL",
    "Italy": "IT", "Japan": "JP", "Jordan": "JO", "Kazakhstan": "KZ",
    "Kenya": "KE", "Kuwait": "KW", "Kyrgyzstan": "KG", "Laos": "LA",
    "Lebanon": "LB", "Libya": "LY", "Malaysia": "MY", "Mali": "ML",
    "Mexico": "MX", "Moldova": "MD", "Mongolia": "MN", "Morocco": "MA",
    "Mozambique": "MZ", "Myanmar": "MM", "Nepal": "NP", "Netherlands": "NL",
    "New Zealand": "NZ", "Nicaragua": "NI", "Niger": "NE", "Nigeria": "NG",
    "Norway": "NO", "Oman": "OM", "Pakistan": "PK", "Panama": "PA",
    "Paraguay": "PY", "Peru": "PE", "Philippines": "PH", "Poland": "PL",
    "Portugal": "PT", "Qatar": "QA", "Romania": "RO", "Russia": "RU",
    "Rwanda": "RW", "Saudi Arabia": "SA", "Senegal": "SN", "Serbia": "RS",
    "Sierra Leone": "SL", "Somalia": "SO", "South Africa": "ZA",
    "South Korea": "KR", "Spain": "ES", "Sri Lanka": "LK", "Sudan": "SD",
    "Sweden": "SE", "Switzerland": "CH", "Syria": "SY", "Tajikistan": "TJ",
    "Tanzania": "TZ", "Thailand": "TH", "Tunisia": "TN", "Turkey": "TR",
    "Turkmenistan": "TM", "Uganda": "UG", "Ukraine": "UA",
    "United Arab Emirates": "AE", "United Kingdom": "GB", "United States": "US",
    "Uruguay": "UY", "Uzbekistan": "UZ", "Venezuela": "VE", "Vietnam": "VN",
    "Yemen": "YE", "Zambia": "ZM", "Zimbabwe": "ZW"
}

REGIONS = {
    "South Asia": {"AF": "Afghanistan", "PK": "Pakistan", "IN": "India", "BD": "Bangladesh", "NP": "Nepal"},
    "Central Asia": {"AF": "Afghanistan", "TJ": "Tajikistan", "UZ": "Uzbekistan", "KZ": "Kazakhstan", "KG": "Kyrgyzstan"},
    "Middle East": {"IR": "Iran", "IQ": "Iraq", "SY": "Syria", "JO": "Jordan", "SA": "Saudi Arabia"},
    "Sub-Saharan Africa": {"ET": "Ethiopia", "KE": "Kenya", "TZ": "Tanzania", "NG": "Nigeria", "GH": "Ghana"},
    "Europe": {"NL": "Netherlands", "DE": "Germany", "FR": "France", "GB": "United Kingdom", "PL": "Poland"},
}

@st.cache_data(ttl=86400)
def get_wb_data(indicator, country="AF", years=25):
    url = f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}?format=json&mrv={years}&per_page=100"
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        if len(data) > 1 and data[1]:
            df = pd.DataFrame(data[1])
            df = df[["date", "value"]].dropna()
            df["date"] = pd.to_numeric(df["date"])
            return df.sort_values("date")
    except:
        pass
    return pd.DataFrame()

@st.cache_data(ttl=86400)
def get_latest(indicator, country="AF"):
    df = get_wb_data(indicator, country, years=5)
    if not df.empty:
        val = df.dropna()
        if not val.empty:
            return val.iloc[-1]["value"]
    return None

# HEADER
st.markdown("""
<div style='text-align:center; padding:1rem 0 0.5rem;'>
    <p style='color:#f4b942; font-size:0.75rem; font-weight:600; letter-spacing:0.2em; text-transform:uppercase;'>Afghanistan Development Initiative — ADI</p>
    <h1 style='font-size:2.8rem; color:#ffffff; margin:0.3rem 0;'>📈 EconomySense</h1>
    <p style='color:#9999bb; font-size:1.05rem;'>Global Economic Dashboard — Live data from World Bank API</p>
    <p style='color:#f4b942; font-size:0.85rem;'>🌍 Any country worldwide · 🇦🇫 Afghanistan deep dive · 📊 Compare countries</p>
</div>
""", unsafe_allow_html=True)
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🇦🇫 Afghanistan Deep Dive", "🌍 Global — Any Country", "📊 Compare Countries"])

# ── TAB 1: AFGHANISTAN ──
with tab1:
    st.markdown("### Afghanistan Economy — Deep Dive")
    with st.spinner("Loading live data from World Bank..."):
        gdp = get_latest("NY.GDP.MKTP.CD", "AF")
        gdp_pc = get_latest("NY.GDP.PCAP.CD", "AF")
        gdp_growth = get_latest("NY.GDP.MKTP.KD.ZG", "AF")
        poverty = get_latest("SI.POV.DDAY", "AF")
        exports = get_latest("NE.EXP.GNFS.ZS", "AF")
        imports = get_latest("NE.IMP.GNFS.ZS", "AF")
        inflation = get_latest("FP.CPI.TOTL.ZG", "AF")
        unemployment = get_latest("SL.UEM.TOTL.ZS", "AF")

    # KEY METRICS
    c1,c2,c3,c4 = st.columns(4)
    gdp_b = f"${gdp/1e9:.1f}B" if gdp else "~$14B"
    gdp_pc_v = f"${gdp_pc:.0f}" if gdp_pc else "~$350"
    growth_v = f"{gdp_growth:.1f}%" if gdp_growth else "~1.5%"
    poverty_v = f"{poverty:.1f}%" if poverty else "~90%"

    for col, val, label, color in [
        (c1, gdp_b, "GDP total", "#f4b942"),
        (c2, gdp_pc_v, "GDP per capita", "#81c784"),
        (c3, growth_v, "GDP growth", "#4fc3f7"),
        (c4, poverty_v, "Poverty rate", "#ff5252"),
    ]:
        col.markdown(f'<div class="metric-card"><div class="metric-value" style="color:{color}">{val}</div><div class="metric-label">{label}</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    # GDP TREND
    st.markdown("#### 📈 Afghanistan GDP Trend")
    with st.spinner("Loading..."):
        gdp_df = get_wb_data("NY.GDP.MKTP.CD", "AF")
        gdp_pc_df = get_wb_data("NY.GDP.PCAP.CD", "AF")

    col1, col2 = st.columns(2)
    with col1:
        if not gdp_df.empty:
            gdp_df["value_b"] = gdp_df["value"] / 1e9
            fig = go.Figure(go.Scatter(x=gdp_df["date"], y=gdp_df["value_b"],
                mode='lines+markers', line=dict(color='#f4b942', width=3),
                fill='tozeroy', fillcolor='rgba(244,185,66,0.1)'))
            fig.update_layout(title="GDP (USD Billions)", xaxis_title="Year",
                yaxis_title="USD Billions", plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#e0e0e0'), height=350)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        if not gdp_pc_df.empty:
            fig2 = go.Figure(go.Scatter(x=gdp_pc_df["date"], y=gdp_pc_df["value"],
                mode='lines+markers', line=dict(color='#81c784', width=3),
                fill='tozeroy', fillcolor='rgba(129,199,132,0.1)'))
            fig2.update_layout(title="GDP per Capita (USD)", xaxis_title="Year",
                yaxis_title="USD", plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#e0e0e0'), height=350)
            st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # TRADE
    st.markdown("#### 🚢 Trade & Exports")
    col1, col2 = st.columns(2)
    with col1:
        exp_df = get_wb_data("NE.EXP.GNFS.ZS", "AF")
        imp_df = get_wb_data("NE.IMP.GNFS.ZS", "AF")
        fig3 = go.Figure()
        if not exp_df.empty:
            fig3.add_trace(go.Scatter(x=exp_df["date"], y=exp_df["value"],
                mode='lines+markers', name='Exports % GDP', line=dict(color='#4fc3f7', width=2)))
        if not imp_df.empty:
            fig3.add_trace(go.Scatter(x=imp_df["date"], y=imp_df["value"],
                mode='lines+markers', name='Imports % GDP', line=dict(color='#ff8a65', width=2)))
        fig3.update_layout(title="Trade — Exports & Imports (% of GDP)",
            xaxis_title="Year", yaxis_title="% of GDP",
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e0e0e0'), height=350, legend=dict(bgcolor='rgba(0,0,0,0)'))
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        st.markdown("#### 🏔️ Key Export Products")
        st.markdown("""
        <div class="crisis-box">
            <p style="color:#e0e0e0">🌿 <strong>Dried fruits & nuts</strong> — largest legal export</p>
            <p style="color:#e0e0e0">🧶 <strong>Carpets & textiles</strong> — traditional export</p>
            <p style="color:#e0e0e0">⛏️ <strong>Minerals</strong> — copper, iron, lithium potential</p>
            <p style="color:#e0e0e0">🌾 <strong>Agricultural products</strong> — saffron, cotton</p>
            <p style="color:#e0e0e0">💎 <strong>Precious stones</strong> — lapis lazuli, emeralds</p>
            <p style="color:#f4b942; font-size:0.8rem; margin-top:0.5rem;">Source: World Bank, UN Comtrade</p>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # POVERTY & INEQUALITY
    st.markdown("#### 👥 Poverty & Human Development")
    col1, col2, col3 = st.columns(3)
    pov_df = get_wb_data("SI.POV.DDAY", "AF")
    unemp_df = get_wb_data("SL.UEM.TOTL.ZS", "AF")
    inf_df = get_wb_data("FP.CPI.TOTL.ZG", "AF")

    for col, df_t, title, color in [
        (col1, pov_df, "Poverty Rate (%)", "#ff5252"),
        (col2, unemp_df, "Unemployment (%)", "#ff8a65"),
        (col3, inf_df, "Inflation (%)", "#ce93d8"),
    ]:
        if not df_t.empty:
            fig_s = go.Figure(go.Scatter(x=df_t["date"], y=df_t["value"],
                mode='lines+markers', line=dict(color=color, width=2)))
            fig_s.update_layout(title=title, plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#e0e0e0'), height=280)
            col.plotly_chart(fig_s, use_container_width=True)

    st.markdown("---")

    # ECONOMIC POTENTIAL
    st.markdown("#### 💡 Economic Potential & Pathways")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
        **Key opportunities:**
        - ⛏️ Mineral wealth — lithium, copper, iron ore estimated at $1-3 trillion
        - 🌾 Agriculture — 12% of land arable, massive irrigation potential
        - 🛣️ Trade corridors — strategic location between Central and South Asia
        - ☀️ Renewable energy — high solar and hydro potential
        - 🧶 Value-added manufacturing — carpets, textiles, food processing
        """)
    with c2:
        st.markdown("""
        **Key challenges:**
        - ❌ Political instability — deters foreign investment
        - ❌ Infrastructure gaps — roads, energy, connectivity
        - ❌ Banking sector — limited financial system access
        - ❌ Brain drain — skilled professionals leaving
        - ❌ Aid dependency — ~40% of GDP from foreign aid historically
        """)

# ── TAB 2: GLOBAL ──
with tab2:
    st.markdown("### 🌍 Global Economy — Any Country")
    st.markdown("*Select any country to see live economic indicators from World Bank*")

    col1, col2 = st.columns([3, 1])
    with col1:
        sel_country = st.selectbox("Select a country", sorted(ALL_COUNTRIES.keys()),
                                    index=sorted(ALL_COUNTRIES.keys()).index("Afghanistan"))
    sel_code = ALL_COUNTRIES[sel_country]

    with st.spinner(f"Loading data for {sel_country}..."):
        cg = get_latest("NY.GDP.MKTP.CD", sel_code)
        cgpc = get_latest("NY.GDP.PCAP.CD", sel_code)
        cgr = get_latest("NY.GDP.MKTP.KD.ZG", sel_code)
        cpov = get_latest("SI.POV.DDAY", sel_code)
        cexp = get_latest("NE.EXP.GNFS.ZS", sel_code)
        cimp = get_latest("NE.IMP.GNFS.ZS", sel_code)
        cinf = get_latest("FP.CPI.TOTL.ZG", sel_code)
        cunemp = get_latest("SL.UEM.TOTL.ZS", sel_code)

    st.markdown(f"#### {sel_country} — Key Economic Indicators")
    c1,c2,c3,c4 = st.columns(4)
    gdp_b2 = f"${cg/1e9:.1f}B" if cg else "No data"
    gdppc2 = f"${cgpc:.0f}" if cgpc else "No data"
    gr2 = f"{cgr:.1f}%" if cgr else "No data"
    pov2 = f"{cpov:.1f}%" if cpov else "No data"

    for col, val, label, color in [
        (c1, gdp_b2, "GDP total", "#f4b942"),
        (c2, gdppc2, "GDP per capita", "#81c784"),
        (c3, gr2, "GDP growth", "#4fc3f7"),
        (c4, pov2, "Poverty rate", "#ff5252"),
    ]:
        col.markdown(f'<div class="metric-card"><div class="metric-value" style="color:{color}">{val}</div><div class="metric-label">{label}</div></div>', unsafe_allow_html=True)

    st.markdown(f"#### {sel_country} — GDP Trend")
    with st.spinner("Loading..."):
        s_gdp = get_wb_data("NY.GDP.MKTP.CD", sel_code)
        s_gdppc = get_wb_data("NY.GDP.PCAP.CD", sel_code)
        s_growth = get_wb_data("NY.GDP.MKTP.KD.ZG", sel_code)

    col1, col2, col3 = st.columns(3)
    for col, df_t, title, color, divisor, unit in [
        (col1, s_gdp, "GDP", "#f4b942", 1e9, "USD Billions"),
        (col2, s_gdppc, "GDP per Capita", "#81c784", 1, "USD"),
        (col3, s_growth, "GDP Growth Rate", "#4fc3f7", 1, "%"),
    ]:
        if not df_t.empty:
            df_t = df_t.copy()
            df_t["plot_val"] = df_t["value"] / divisor
            fig_g = go.Figure(go.Scatter(x=df_t["date"], y=df_t["plot_val"],
                mode='lines+markers', line=dict(color=color, width=2),
                fill='tozeroy', fillcolor=f'rgba(100,100,100,0.1)'))
            fig_g.update_layout(title=f"{title} ({unit})", plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#e0e0e0'), height=300)
            col.plotly_chart(fig_g, use_container_width=True)

    # TRADE
    st.markdown(f"#### {sel_country} — Trade")
    with st.spinner("Loading trade data..."):
        s_exp = get_wb_data("NE.EXP.GNFS.ZS", sel_code)
        s_imp = get_wb_data("NE.IMP.GNFS.ZS", sel_code)

    fig_tr = go.Figure()
    if not s_exp.empty:
        fig_tr.add_trace(go.Scatter(x=s_exp["date"], y=s_exp["value"],
            mode='lines+markers', name='Exports % GDP', line=dict(color='#4fc3f7', width=2)))
    if not s_imp.empty:
        fig_tr.add_trace(go.Scatter(x=s_imp["date"], y=s_imp["value"],
            mode='lines+markers', name='Imports % GDP', line=dict(color='#ff8a65', width=2)))
    fig_tr.update_layout(title=f"{sel_country} — Trade (% of GDP)",
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e0e0e0'), height=380, legend=dict(bgcolor='rgba(0,0,0,0)'))
    st.plotly_chart(fig_tr, use_container_width=True)

# ── TAB 3: COMPARE ──
with tab3:
    st.markdown("### 📊 Compare Countries — Economic Indicators")
    mode = st.radio("Compare by:", ["Select a region", "Choose countries manually"], horizontal=True)

    if mode == "Select a region":
        region = st.selectbox("Region", list(REGIONS.keys()))
        comp_c = REGIONS[region]
    else:
        names = st.multiselect("Select countries (max 10)", sorted(ALL_COUNTRIES.keys()),
            default=["Afghanistan","Pakistan","Iran","Tajikistan","India"], max_selections=10)
        comp_c = {ALL_COUNTRIES[n]: n for n in names}

    ind_choice = st.selectbox("Select indicator", [
        "GDP (current USD)",
        "GDP per capita (USD)",
        "GDP growth (%)",
        "Poverty rate (%)",
        "Exports (% of GDP)",
        "Imports (% of GDP)",
        "Inflation (%)",
        "Unemployment (%)"
    ])

    ind_map = {
        "GDP (current USD)": ("NY.GDP.MKTP.CD", 1e9, "USD Billions"),
        "GDP per capita (USD)": ("NY.GDP.PCAP.CD", 1, "USD"),
        "GDP growth (%)": ("NY.GDP.MKTP.KD.ZG", 1, "%"),
        "Poverty rate (%)": ("SI.POV.DDAY", 1, "%"),
        "Exports (% of GDP)": ("NE.EXP.GNFS.ZS", 1, "%"),
        "Imports (% of GDP)": ("NE.IMP.GNFS.ZS", 1, "%"),
        "Inflation (%)": ("FP.CPI.TOTL.ZG", 1, "%"),
        "Unemployment (%)": ("SL.UEM.TOTL.ZS", 1, "%"),
    }
    ind_code, divisor, unit = ind_map[ind_choice]

    with st.spinner("Loading comparison data..."):
        comp_vals = {}
        for code, name in comp_c.items():
            val = get_latest(ind_code, code)
            if val:
                comp_vals[name] = val / divisor

    if comp_vals:
        df_cv = pd.DataFrame(list(comp_vals.items()), columns=["Country", ind_choice]).sort_values(ind_choice)
        colors = ["#ff5252" if c == "Afghanistan" else "#f4b942" for c in df_cv["Country"]]

        fig4 = go.Figure(go.Bar(
            x=df_cv[ind_choice], y=df_cv["Country"], orientation='h',
            marker_color=colors,
            text=df_cv[ind_choice].round(1).astype(str) + f" {unit}",
            textposition='outside'
        ))
        fig4.update_layout(title=f"{ind_choice} — Country Comparison",
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e0e0e0'), height=max(400, len(comp_vals)*50))
        st.plotly_chart(fig4, use_container_width=True)

        # TREND
        st.markdown("#### Trend Comparison — 25 Years")
        with st.spinner("Loading trends..."):
            fig5 = go.Figure()
            for code, name in comp_c.items():
                df_t = get_wb_data(ind_code, code)
                if not df_t.empty:
                    df_t = df_t.copy()
                    df_t["plot_val"] = df_t["value"] / divisor
                    fig5.add_trace(go.Scatter(x=df_t["date"], y=df_t["plot_val"],
                        mode='lines', name=name,
                        line=dict(color="#ff5252" if name=="Afghanistan" else None,
                                  width=4 if name=="Afghanistan" else 2)))
        fig5.update_layout(title=f"{ind_choice} — 25 Year Trend",
            xaxis_title="Year", yaxis_title=unit,
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e0e0e0'), height=450,
            legend=dict(bgcolor='rgba(0,0,0,0)'))
        st.plotly_chart(fig5, use_container_width=True)

        st.dataframe(df_cv.sort_values(ind_choice, ascending=False).reset_index(drop=True),
                     use_container_width=True)

# FOOTER
st.markdown("---")
st.markdown("""<div style='text-align:center; color:#9999bb; font-size:0.8rem; padding:1rem;'>
EconomySense is part of the <a href='https://afghanistan-development-initiative.github.io' style='color:#f4b942;'>Afghanistan Development Initiative (ADI)</a><br>
Built by <a href='https://www.linkedin.com/in/maiwand-alamzoi-33b9351a9' style='color:#f4b942;'>Maiwand Jan Alamzoi</a> | 
Data: World Bank API | <a href='https://github.com/afghanistan-development-initiative' style='color:#f4b942;'>GitHub</a>
</div>""", unsafe_allow_html=True)

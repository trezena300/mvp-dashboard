import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="W2 Stone · Dashboard MF", layout="wide")

# ── ESTILO ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stSidebar"] { background: #0f1e36; }
  [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
  [data-testid="stSidebar"] .stSelectbox label,
  [data-testid="stSidebar"] .stFileUploader label { color: #94a3b8 !important; }
  h1, h2, h3 { color: #0f1e36; }
  .metric-card { background:#fff; border-radius:12px; padding:16px 20px;
                 border:1px solid #e2e8f0; margin-bottom:8px; }
</style>
""", unsafe_allow_html=True)

MESES_COLS = ['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez']
fmt = lambda v: f"R$ {v:,.0f}".replace(",",".")

# ── SIDEBAR ───────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏢 W2 Stone")
    st.markdown("**Gestão de Indicadores**")
    st.markdown("👤 Cliente: **MF**")
    st.divider()

    st.markdown("### 📂 Carregar Dados")
    arquivo_fc  = st.file_uploader("Base Fluxo de Caixa (.xlsx)", type=["xlsx"], key="fc")
    arquivo_op  = st.file_uploader("Base Operacional (.xlsx)",    type=["xlsx"], key="op")
    st.divider()

    aba = st.radio("Navegação", [
        "📊 Dashboards",
        "📋 Tabelas Comparativas",
        "🤝 Fornecedores & Clientes",
        "🚛 Análise Operacional",
        "💸 Despesas × Receitas",
    ])

# ── LEITURA ───────────────────────────────────────────────────────────────
df_fc = df_op = None

if arquivo_fc:
    try:
        df_fc = pd.read_excel(arquivo_fc, header=1)
        df_fc.columns = [str(c).strip() for c in df_fc.columns]
        df_fc = df_fc.dropna(subset=['Tipologia','Grupo'])
        for m in MESES_COLS:
            if m in df_fc.columns:
                df_fc[m] = pd.to_numeric(df_fc[m], errors='coerce').fillna(0)
        if 'FY' in df_fc.columns:
            df_fc['FY'] = pd.to_numeric(df_fc['FY'], errors='coerce').fillna(0)
    except Exception as e:
        st.error(f"Erro ao ler Fluxo de Caixa: {e}")

if arquivo_op:
    try:
        df_op = pd.read_excel(arquivo_op)
        df_op.columns = [str(c).replace('Soma de ','').strip() for c in df_op.columns]
        num_cols = ['PESO REAL','PESO CALC','Valor do Frete','Valor do ICMS',
                    'Valor Comissao Vendedor','Pis Cofins','Combustivel SP',
                    'Combustivel Castanhal','Custo Operacional Total',
                    'Lucro Operacional','Margem Contribuição','Frete por Peso','Lucro por Peso']
        for c in num_cols:
            if c in df_op.columns:
                df_op[c] = pd.to_numeric(df_op[c], errors='coerce').fillna(0)
    except Exception as e:
        st.error(f"Erro ao ler Base Operacional: {e}")

# ── HELPER ────────────────────────────────────────────────────────────────
def need_fc():
    if df_fc is None:
        st.info("⬆️ Carregue a **Base Fluxo de Caixa** na barra lateral para ver esta aba.")
        return False
    return True

def need_op():
    if df_op is None:
        st.info("⬆️ Carregue a **Base Operacional** na barra lateral para ver esta aba.")
        return False
    return True

# ══════════════════════════════════════════════════════════════════════════
# ABA 1 — DASHBOARDS
# ══════════════════════════════════════════════════════════════════════════
if aba == "📊 Dashboards":
    st.title("📊 Visão Geral · Fluxo de Caixa")

    if not need_fc():
        st.stop()

    cenarios = [c for c in df_fc['Cenário'].dropna().unique()]
    col_f1, col_f2 = st.columns([1,3])
    with col_f1:
        cenario = st.selectbox("Cenário", cenarios)
    with col_f2:
        meses_disp = [m for m in MESES_COLS if m in df_fc.columns]
        filtro_mes = st.selectbox("Período", ["Ano Completo"] + meses_disp)

    df_cen = df_fc[df_fc['Cenário'] == cenario]

    # Receitas e Despesas
    rec_df  = df_cen[df_cen['Tipologia'] == 'Entrada']
    sai_df  = df_cen[df_cen['Tipologia'] == 'Saída']

    if filtro_mes == "Ano Completo":
        total_rec = rec_df[MESES_COLS].sum().sum() if all(m in rec_df.columns for m in MESES_COLS) else rec_df['FY'].sum()
        total_dep = sai_df[MESES_COLS].sum().sum() if all(m in sai_df.columns for m in MESES_COLS) else sai_df['FY'].sum()
    else:
        total_rec = rec_df[filtro_mes].sum()
        total_dep = sai_df[filtro_mes].sum()

    saldo = total_rec - total_dep

    # KPIs
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("💰 Total Receitas",  fmt(total_rec))
    k2.metric("📤 Total Despesas",  fmt(total_dep))
    k3.metric("💼 Saldo de Caixa",  fmt(saldo), delta=f"{'Superávit' if saldo>=0 else 'Déficit'}")
    sg_top = sai_df.groupby('Sub-Grupo')['FY'].sum().idxmax() if 'FY' in sai_df.columns else "-"
    k4.metric("🔝 Maior Custo",     str(sg_top)[:22])

    st.divider()
    col1, col2 = st.columns(2)

    # Evolução mensal
    with col1:
        st.subheader("Evolução Mensal — Receitas × Despesas")
        meses_val = [m for m in MESES_COLS if m in df_cen.columns]
        rec_mes = rec_df[meses_val].sum()
        dep_mes = sai_df[meses_val].sum()
        df_evo = pd.DataFrame({
            'Mês': meses_val * 2,
            'Valor': list(rec_mes) + list(dep_mes),
            'Tipo': ['Receita']*len(meses_val) + ['Despesa']*len(meses_val)
        })
        fig = px.bar(df_evo, x='Mês', y='Valor', color='Tipo', barmode='group',
                     color_discrete_map={'Receita':'#00c48c','Despesa':'#ef4444'},
                     text_auto='.2s')
        fig.update_layout(legend=dict(orientation='h',y=-0.2))
        st.plotly_chart(fig, use_container_width=True)

    # Donut por grupo
    with col2:
        st.subheader("Distribuição de Saídas por Grupo")
        grupo_fy = sai_df.groupby('Grupo')['FY'].sum().reset_index()
        fig2 = px.pie(grupo_fy, names='Grupo', values='FY', hole=0.55,
                      color_discrete_sequence=['#0f6fff','#f59e0b','#8b5cf6'])
        fig2.update_traces(textinfo='percent+label')
        st.plotly_chart(fig2, use_container_width=True)

    # Top sub-grupos
    col3, col4 = st.columns([2,1])
    with col3:
        st.subheader("Top 10 Sub-Grupos por Despesa (FY)")
        sg_fy = sai_df.groupby('Sub-Grupo')['FY'].sum().nlargest(10).reset_index()
        fig3 = px.bar(sg_fy, x='FY', y='Sub-Grupo', orientation='h',
                      color='FY', color_continuous_scale='Blues', text_auto='.2s')
        fig3.update_layout(coloraxis_showscale=False, yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.subheader("Top Fornecedores (Pareto)")
        forn_fy = sai_df.groupby('Forn/Clie')['FY'].sum().nlargest(8).reset_index()
        forn_fy['Acum%'] = (forn_fy['FY'].cumsum() / forn_fy['FY'].sum() * 100).round(1)
        fig4 = go.Figure()
        fig4.add_bar(x=forn_fy['Forn/Clie'].str[:14], y=forn_fy['FY'],
                     marker_color='#0f6fff', name='Valor')
        fig4.add_scatter(x=forn_fy['Forn/Clie'].str[:14], y=forn_fy['Acum%'],
                         yaxis='y2', line=dict(color='#f59e0b',width=2.5),
                         mode='lines+markers', name='Acum %')
        fig4.update_layout(yaxis2=dict(overlaying='y',side='right',range=[0,110],ticksuffix='%'),
                           legend=dict(orientation='h',y=-0.25), xaxis_tickangle=-30)
        st.plotly_chart(fig4, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════
# ABA 2 — TABELAS COMPARATIVAS
# ══════════════════════════════════════════════════════════════════════════
elif aba == "📋 Tabelas Comparativas":
    st.title("📋 Fluxo de Caixa · Tabela Comparativa")

    if not need_fc():
        st.stop()

    meses_disp = [m for m in MESES_COLS if m in df_fc.columns]
    cenarios = [c for c in df_fc['Cenário'].dropna().unique()]

    col_c, col_a, col_b = st.columns([1,1,1])
    with col_c:
        cenario = st.selectbox("Cenário", cenarios)
    with col_a:
        mes_a = st.selectbox("Mês A", meses_disp, index=0)
    with col_b:
        mes_b = st.selectbox("Mês B", meses_disp, index=min(1, len(meses_disp)-1))

    df_cen = df_fc[df_fc['Cenário'] == cenario]
    rec_df = df_cen[df_cen['Tipologia'] == 'Entrada']
    sai_df = df_cen[df_cen['Tipologia'] == 'Saída']

    recA, recB = rec_df[mes_a].sum(), rec_df[mes_b].sum()
    depA, depB = sai_df[mes_a].sum(), sai_df[mes_b].sum()
    sobA, sobB = recA - depA, recB - depB

    k1, k2, k3 = st.columns(3)
    k1.metric(f"Receitas {mes_a} → {mes_b}", fmt(recB), delta=f"{((recB-recA)/recA*100 if recA else 0):.1f}%")
    k2.metric(f"Despesas {mes_a} → {mes_b}", fmt(depB), delta=f"{((depB-depA)/depA*100 if depA else 0):.1f}%")
    k3.metric("Sobra de Caixa", fmt(sobB), delta=f"Δ {fmt(sobB-sobA)}")

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Receitas × Despesas × Sobra")
        df_comp = pd.DataFrame({
            'Mês': [mes_a, mes_b]*3,
            'Valor': [recA,recB, depA,depB, sobA,sobB],
            'Tipo': ['Receita']*2 + ['Despesa']*2 + ['Sobra']*2
        })
        fig = px.bar(df_comp, x='Mês', y='Valor', color='Tipo', barmode='group',
                     color_discrete_map={'Receita':'#00c48c','Despesa':'#ef4444','Sobra':'#0f6fff'},
                     text_auto='.2s')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Despesas por Sub-Grupo (Comparativo)")
        sg_a = sai_df.groupby('Sub-Grupo')[mes_a].sum().reset_index().rename(columns={mes_a:'Valor'})
        sg_b = sai_df.groupby('Sub-Grupo')[mes_b].sum().reset_index().rename(columns={mes_b:'Valor'})
        sg_a['Mês'] = mes_a; sg_b['Mês'] = mes_b
        df_sg = pd.concat([sg_a, sg_b])
        fig2 = px.bar(df_sg, x='Valor', y='Sub-Grupo', color='Mês', barmode='group',
                      orientation='h', color_discrete_sequence=['#0f6fff','#00c48c'],
                      text_auto='.2s')
        fig2.update_layout(yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("📄 Detalhamento por Sub-Grupo")
    sg_comp = sai_df.groupby('Sub-Grupo')[[mes_a, mes_b]].sum().reset_index()
    sg_comp['Variação (R$)'] = sg_comp[mes_b] - sg_comp[mes_a]
    sg_comp['Variação (%)']  = ((sg_comp['Variação (R$)'] / sg_comp[mes_a].replace(0, pd.NA)) * 100).round(1)
    sg_comp = sg_comp.sort_values('Variação (R$)', ascending=True)
    for c in [mes_a, mes_b, 'Variação (R$)']:
        sg_comp[c] = sg_comp[c].apply(fmt)
    sg_comp['Variação (%)'] = sg_comp['Variação (%)'].apply(lambda v: f"{v:+.1f}%" if pd.notna(v) else '-')
    st.dataframe(sg_comp, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════════════════════
# ABA 3 — FORNECEDORES & CLIENTES
# ══════════════════════════════════════════════════════════════════════════
elif aba == "🤝 Fornecedores & Clientes":
    st.title("🤝 Fornecedores & Clientes")

    if not need_fc():
        st.stop()

    cenarios = [c for c in df_fc['Cenário'].dropna().unique()]
    cenario  = st.selectbox("Cenário", cenarios)
    df_cen   = df_fc[df_fc['Cenário'] == cenario]

    modo = st.radio("Visualizar", ["Top 10 Fornecedores", "Top 10 Clientes"], horizontal=True)
    tipo_tip = 'Saída' if 'Fornecedor' in modo else 'Entrada'
    df_tipo  = df_cen[df_cen['Tipologia'] == tipo_tip]
    top10    = df_tipo.groupby('Forn/Clie')['FY'].sum().nlargest(10).reset_index()
    top10.columns = ['Nome', 'Total FY']
    top10['Nome'] = top10['Nome'].str.strip()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader(modo + " · Ranking FY")
        fig = px.bar(top10, x='Total FY', y='Nome', orientation='h',
                     color='Total FY', color_continuous_scale='Blues', text_auto='.2s')
        fig.update_layout(coloraxis_showscale=False, yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Evolução Mensal")
        meses_disp = [m for m in MESES_COLS if m in df_tipo.columns]
        entidade   = st.selectbox("Selecione", top10['Nome'].tolist())
        df_ent     = df_tipo[df_tipo['Forn/Clie'].str.strip() == entidade]
        evo_vals   = df_ent[meses_disp].sum()
        df_evo     = pd.DataFrame({'Mês': meses_disp, 'Valor': evo_vals.values})
        cor = '#ef4444' if tipo_tip == 'Saída' else '#00c48c'
        fig2 = px.area(df_evo, x='Mês', y='Valor', markers=True,
                       color_discrete_sequence=[cor])
        fig2.update_traces(fill='tozeroy', fillcolor=cor.replace('#','rgba(').replace('ef4444','239,68,68,.12)').replace('00c48c','0,196,140,.12)'))
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader(f"📄 Tabela {modo}")
    tbl = top10.copy()
    for m in meses_disp[:4]:
        tbl[m] = df_tipo.groupby('Forn/Clie')[m].sum().reindex(tbl['Nome'].values).values
    tbl['Total FY'] = tbl['Total FY'].apply(fmt)
    tbl['Participação'] = (df_tipo.groupby('Forn/Clie')['FY'].sum().nlargest(10) / df_tipo['FY'].sum() * 100).round(1).astype(str) + '%'
    tbl = tbl.reset_index(drop=True)
    tbl.index += 1
    st.dataframe(tbl, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════
# ABA 4 — ANÁLISE OPERACIONAL
# ══════════════════════════════════════════════════════════════════════════
elif aba == "🚛 Análise Operacional":
    st.title("🚛 Análise Operacional · Logística")

    if not need_op():
        st.stop()

    # KPIs
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("💰 Valor Total Frete",    fmt(df_op['Valor do Frete'].sum()))
    k2.metric("📈 Lucro Operacional",    fmt(df_op['Lucro Operacional'].sum()))
    k3.metric("📊 Margem Média",         f"{df_op['Margem Contribuição'].mean()*100:.1f}%")
    k4.metric("⚖️ Peso Transportado",    f"{df_op['PESO REAL'].sum():,.0f} kg")

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Mix de Frota · Participação no Frete")
        frota = df_op.groupby('Tipo Veiculo Entrega')['Valor do Frete'].sum().reset_index()
        fig = px.pie(frota, names='Tipo Veiculo Entrega', values='Valor do Frete', hole=0.55,
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_traces(textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Margem de Contribuição por Veículo")
        mg = df_op.groupby('Tipo Veiculo Entrega')['Margem Contribuição'].mean().reset_index()
        mg['Margem %'] = (mg['Margem Contribuição']*100).round(1)
        mg['Cor'] = mg['Margem %'].apply(lambda v: '#00c48c' if v >= 50 else '#f59e0b')
        fig2 = px.bar(mg, x='Tipo Veiculo Entrega', y='Margem %',
                      color='Margem %', color_continuous_scale='Teal', text='Margem %')
        fig2.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig2.update_layout(coloraxis_showscale=False, yaxis=dict(range=[0,100], ticksuffix='%'))
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Top 10 Rotas · Lucro Operacional")
        df_op['Rota'] = df_op['Cidade do Remetente'] + ' → ' + df_op['Cidade de Entrega']
        rotas = df_op.groupby('Rota')['Lucro Operacional'].sum().nlargest(10).reset_index()
        fig3 = px.bar(rotas, x='Lucro Operacional', y='Rota', orientation='h',
                      color='Lucro Operacional', color_continuous_scale='Blues', text_auto='.2s')
        fig3.update_layout(coloraxis_showscale=False, yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.subheader("Top 10 Cidades Destino · Frete")
        cidades = df_op.groupby('Cidade de Entrega')['Valor do Frete'].sum().nlargest(10).reset_index()
        fig4 = px.bar(cidades, x='Valor do Frete', y='Cidade de Entrega', orientation='h',
                      color='Valor do Frete', color_continuous_scale='Greens', text_auto='.2s')
        fig4.update_layout(coloraxis_showscale=False, yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Decomposição de Custos por Tipo de Veículo")
    custos_cols = ['Valor do ICMS','Valor Comissao Vendedor','Pis Cofins','Combustivel SP','Combustivel Castanhal']
    custos_cols = [c for c in custos_cols if c in df_op.columns]
    df_custo = df_op.groupby('Tipo Veiculo Entrega')[custos_cols].sum().reset_index()
    df_melt  = df_custo.melt(id_vars='Tipo Veiculo Entrega', var_name='Custo', value_name='Valor')
    fig5 = px.bar(df_melt, x='Tipo Veiculo Entrega', y='Valor', color='Custo',
                  barmode='stack', text_auto='.2s',
                  color_discrete_sequence=['#ef4444','#f97316','#f59e0b','#8b5cf6','#0f6fff'])
    fig5.update_layout(legend=dict(orientation='h', y=-0.2))
    st.plotly_chart(fig5, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════
# ABA 5 — DESPESAS × RECEITAS
# ══════════════════════════════════════════════════════════════════════════
elif aba == "💸 Despesas × Receitas":
    st.title("💸 Despesas × Receitas por Categoria")

    if not need_fc():
        st.stop()

    cenarios = [c for c in df_fc['Cenário'].dropna().unique()]
    col_c, col_t, col_s = st.columns([1,1,2])

    with col_c:
        cenario = st.selectbox("Cenário", cenarios)
    with col_t:
        tipo = st.selectbox("Tipo", ["Despesa (Saída)", "Receita (Entrada)"])

    df_cen = df_fc[df_fc['Cenário'] == cenario]
    tip_val = 'Saída' if 'Despesa' in tipo else 'Entrada'
    df_tipo = df_cen[df_cen['Tipologia'] == tip_val]
    cats = sorted(df_tipo['Sub-Grupo'].dropna().unique())

    with col_s:
        cat = st.selectbox("Categoria", cats)

    meses_disp = [m for m in MESES_COLS if m in df_tipo.columns]
    df_cat = df_tipo[df_tipo['Sub-Grupo'] == cat]
    vals   = df_cat[meses_disp].sum()
    total  = vals.sum()
    maximo = vals.max()
    mes_pico = meses_disp[vals.argmax()] if maximo > 0 else '-'

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total FY",      fmt(total))
    k2.metric("Pico",          f"{fmt(maximo)} ({mes_pico})")
    k3.metric("Meses c/ dados", f"{(vals>0).sum()} / {len(meses_disp)}")
    k4.metric("Média Mensal",  fmt(total / max((vals>0).sum(),1)))

    st.divider()
    col1, col2 = st.columns([2,1])

    with col1:
        st.subheader(f"Evolução Mensal · {cat}")
        df_evo = pd.DataFrame({'Mês': meses_disp, 'Valor': vals.values})
        cor = '#ef4444' if tip_val == 'Saída' else '#00c48c'
        fig = px.area(df_evo, x='Mês', y='Valor', markers=True,
                      color_discrete_sequence=[cor], text='Valor')
        fig.update_traces(texttemplate='R$%{y:,.0f}', textposition='top center')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Participação no Total")
        total_tipo = df_tipo[meses_disp].sum().sum()
        part = total / total_tipo * 100 if total_tipo else 0
        fig2 = go.Figure(go.Indicator(
            mode="gauge+number",
            value=round(part, 1),
            number={'suffix': '%', 'font': {'size': 36}},
            gauge={'axis': {'range': [0, 100]},
                   'bar': {'color': cor},
                   'bgcolor': '#f1f5f9',
                   'steps': [{'range':[0,100],'color':'#f1f5f9'}]},
            title={'text': f"% sobre total {tipo[:7]}s"}
        ))
        fig2.update_layout(height=250, margin=dict(t=40,b=0,l=20,r=20))
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("🌊 Waterfall · Cascata de Custos Operacionais (FY)")
    sai_df = df_cen[df_cen['Tipologia'] == 'Saída']
    sg_fy  = sai_df.groupby('Sub-Grupo')['FY'].sum().nlargest(10).sort_values(ascending=False)
    fig3 = go.Figure(go.Waterfall(
        orientation='v',
        measure=['relative'] * len(sg_fy),
        x=sg_fy.index.tolist(),
        y=sg_fy.values.tolist(),
        connector={'line':{'color':'#e2e8f0'}},
        increasing={'marker':{'color':'#ef4444'}},
        decreasing={'marker':{'color':'#00c48c'}},
        text=[f"R${v/1e6:.1f}M" for v in sg_fy.values],
        textposition='outside',
    ))
    fig3.update_layout(xaxis_tickangle=-25, showlegend=False)
    st.plotly_chart(fig3, use_container_width=True)
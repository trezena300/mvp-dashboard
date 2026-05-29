import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="W2 Stone · Dashboard MF", layout="wide")

st.markdown("""
<style>
  [data-testid="stSidebar"] { background: #0f1e36; }
  [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
  [data-testid="stSidebar"] .stSelectbox label { color: #94a3b8 !important; }
  h1, h2, h3 { color: #0f1e36; }

  .chart-note {
    background: #f0f7ff;
    border-left: 4px solid #3b82f6;
    border-radius: 0 8px 8px 0;
    padding: 10px 14px;
    font-size: 13px;
    color: #1e3a5f;
    margin-top: 4px;
    margin-bottom: 20px;
    line-height: 1.7;
  }
  .chart-note b  { color: #0f1e36; }
  .chart-note .pos { color: #15803d; font-weight: 700; }
  .chart-note .neg { color: #b91c1c; font-weight: 700; }
  .chart-note .neu { color: #1d4ed8; font-weight: 700; }

  [data-testid="stSidebar"] [data-testid="stFileUploader"] section {
    padding: 6px 10px !important; min-height: unset !important;
    border: 1px dashed #2d4a6e !important; border-radius: 6px !important;
    background: rgba(255,255,255,0.04) !important;
  }
  [data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] { display:none !important; }
  [data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    padding: 3px 10px !important; font-size: 11px !important;
    height: auto !important; border-radius: 4px !important;
    background: #1e3a5f !important; border: 1px solid #2d4a6e !important;
    color: #94a3b8 !important; min-height: unset !important;
  }
  [data-testid="stSidebar"] [data-testid="stFileUploaderFileName"] {
    font-size: 10px !important; color: #94a3b8 !important;
    max-width: 120px !important; overflow: hidden !important;
    text-overflow: ellipsis !important; white-space: nowrap !important;
  }
  [data-testid="stSidebar"] [data-testid="stFileUploader"] small,
  [data-testid="stSidebar"] [data-testid="stFileUploader"] span[data-testid="stFileUploaderFileSize"] {
    font-size: 9px !important; color: #475569 !important;
  }
</style>
""", unsafe_allow_html=True)

MESES_COLS = ['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez']

def fmt(v):
    if abs(v) >= 1e6: return f"R$ {v/1e6:.2f}M"
    if abs(v) >= 1e3: return f"R$ {v/1e3:.0f}K"
    return f"R$ {v:,.0f}".replace(",",".")

def note(html):
    st.markdown(f'<div class="chart-note">💡 {html}</div>', unsafe_allow_html=True)

# ── SIDEBAR ───────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏢 W2 Stone")
    st.markdown("**Gestão de Indicadores**")
    st.markdown("👤 Cliente: **MF**")
    st.divider()
    st.markdown("<p style='font-size:11px;color:#475569;text-transform:uppercase;letter-spacing:.08em;margin:0 0 4px'>📂 Bases de dados</p>", unsafe_allow_html=True)
    arquivo_fc = st.file_uploader("Fluxo de Caixa", type=["xlsx"], key="fc", label_visibility="collapsed")
    st.markdown("<p style='font-size:10px;color:#475569;margin:-4px 0 6px 2px'>↑ Fluxo de Caixa</p>", unsafe_allow_html=True)
    arquivo_op = st.file_uploader("Operacional", type=["xlsx"], key="op", label_visibility="collapsed")
    st.markdown("<p style='font-size:10px;color:#475569;margin:-4px 0 2px 2px'>↑ Operacional</p>", unsafe_allow_html=True)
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
        for c in ['PESO REAL','PESO CALC','Valor do Frete','Valor do ICMS','Valor Comissao Vendedor',
                  'Pis Cofins','Combustivel SP','Combustivel Castanhal','Custo Operacional Total',
                  'Lucro Operacional','Margem Contribuição','Frete por Peso','Lucro por Peso']:
            if c in df_op.columns:
                df_op[c] = pd.to_numeric(df_op[c], errors='coerce').fillna(0)
    except Exception as e:
        st.error(f"Erro ao ler Base Operacional: {e}")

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
    if not need_fc(): st.stop()

    cenarios   = list(df_fc['Cenário'].dropna().unique())
    col_f1, col_f2 = st.columns([1,3])
    with col_f1:
        cenario = st.selectbox("Cenário", cenarios)
    with col_f2:
        meses_disp = [m for m in MESES_COLS if m in df_fc.columns]
        filtro_mes = st.selectbox("Período", ["Ano Completo"] + meses_disp)

    df_cen = df_fc[df_fc['Cenário'] == cenario]
    rec_df = df_cen[df_cen['Tipologia'] == 'Entrada']
    sai_df = df_cen[df_cen['Tipologia'] == 'Saída']
    meses_val = [m for m in MESES_COLS if m in df_cen.columns]

    if filtro_mes == "Ano Completo":
        total_rec = rec_df[meses_val].sum().sum()
        total_dep = sai_df[meses_val].sum().sum()
    else:
        total_rec = rec_df[filtro_mes].sum()
        total_dep = sai_df[filtro_mes].sum()

    saldo  = total_rec - total_dep
    sg_top = sai_df.groupby('Sub-Grupo')['FY'].sum().idxmax() if 'FY' in sai_df.columns and not sai_df.empty else "-"

    k1,k2,k3,k4 = st.columns(4)
    k1.metric("💰 Total Receitas", fmt(total_rec))
    k2.metric("📤 Total Despesas", fmt(total_dep))
    k3.metric("💼 Saldo de Caixa", fmt(saldo), delta="Superávit" if saldo>=0 else "Déficit")
    k4.metric("🔝 Maior Custo",    str(sg_top)[:22])

    st.divider()
    col1, col2 = st.columns(2)

    # ── Gráfico 1: Evolução Mensal ──
    with col1:
        st.subheader("Evolução Mensal — Receitas × Despesas")
        rec_mes = rec_df[meses_val].sum()
        dep_mes = sai_df[meses_val].sum()
        meses_ativos = [m for m in meses_val if dep_mes[m] > 0 or rec_mes[m] > 0]
        df_evo = pd.DataFrame({
            'Mês':  meses_val * 2,
            'Valor': list(rec_mes) + list(dep_mes),
            'Tipo':  ['Receita']*len(meses_val) + ['Despesa']*len(meses_val)
        })
        fig = px.bar(df_evo, x='Mês', y='Valor', color='Tipo', barmode='group',
                     color_discrete_map={'Receita':'#00c48c','Despesa':'#ef4444'}, text_auto='.2s')
        fig.update_layout(legend=dict(orientation='h', y=-0.2))
        st.plotly_chart(fig, use_container_width=True)

        # Comentário dinâmico com valores reais
        n_ativos = len(meses_ativos)
        total_dep_ativos = sum(dep_mes[m] for m in meses_ativos)
        total_rec_ativos = sum(rec_mes[m] for m in meses_ativos)
        ratio_geral = total_dep_ativos / total_rec_ativos if total_rec_ativos > 0 else 0
        mes_pior = max(meses_ativos, key=lambda m: dep_mes[m]/rec_mes[m] if rec_mes[m]>0 else 0) if meses_ativos else '-'
        mes_melhor = min(meses_ativos, key=lambda m: dep_mes[m]/rec_mes[m] if rec_mes[m]>0 else 999) if meses_ativos else '-'
        ratio_pior = dep_mes[mes_pior]/rec_mes[mes_pior] if rec_mes[mes_pior]>0 else 0
        ratio_melhor = dep_mes[mes_melhor]/rec_mes[mes_melhor] if rec_mes[mes_melhor]>0 else 0

        if n_ativos > 0:
            note(
                f"Nos <b>{n_ativos} meses com dados</b> ({', '.join(meses_ativos)}), as despesas somaram "
                f"<span class='neg'>{fmt(total_dep_ativos)}</span> contra receitas de "
                f"<span class='pos'>{fmt(total_rec_ativos)}</span> — ou seja, as despesas são "
                f"<span class='neg'>{ratio_geral:.1f}x maiores</span> que as receitas no período. "
                f"O mês de pior relação foi <b>{mes_pior}</b> ({ratio_pior:.1f}x), "
                f"enquanto o melhor foi <b>{mes_melhor}</b> ({ratio_melhor:.1f}x)."
            )

    # ── Gráfico 2: Donut por Grupo ──
    with col2:
        st.subheader("Distribuição de Saídas por Grupo")
        grupo_fy = sai_df.groupby('Grupo')['FY'].sum().reset_index().sort_values('FY', ascending=False)
        fig2 = px.pie(grupo_fy, names='Grupo', values='FY', hole=0.55,
                      color_discrete_sequence=['#0f6fff','#f59e0b','#8b5cf6'])
        fig2.update_traces(textinfo='percent+label')
        st.plotly_chart(fig2, use_container_width=True)

        total_fy_saida = grupo_fy['FY'].sum()
        linhas = []
        for _, row in grupo_fy.iterrows():
            pct = row['FY'] / total_fy_saida * 100 if total_fy_saida > 0 else 0
            linhas.append(f"<b>{row['Grupo']}</b>: <span class='neg'>{fmt(row['FY'])}</span> ({pct:.1f}%)")
        note(
            f"Do total de <span class='neg'>{fmt(total_fy_saida)}</span> em saídas no FY, "
            f"a distribuição por grupo é: {' · '.join(linhas)}. "
            f"O grupo <b>{grupo_fy.iloc[0]['Grupo']}</b> concentra a maior fatia, "
            f"indicando que o gasto operacional domina a estrutura de custos."
        )

    # ── Gráfico 3: Top 10 Sub-Grupos ──
    col3, col4 = st.columns([2,1])
    with col3:
        st.subheader("Top 10 Sub-Grupos por Despesa (FY)")
        sg_fy = sai_df.groupby('Sub-Grupo')['FY'].sum().nlargest(10).reset_index()
        fig3 = px.bar(sg_fy, x='FY', y='Sub-Grupo', orientation='h',
                      color='FY', color_continuous_scale='Blues', text_auto='.2s')
        fig3.update_layout(coloraxis_showscale=False, yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig3, use_container_width=True)

        top1 = sg_fy.sort_values('FY', ascending=False).iloc[0]
        top2 = sg_fy.sort_values('FY', ascending=False).iloc[1] if len(sg_fy) > 1 else None
        top3 = sg_fy.sort_values('FY', ascending=False).iloc[2] if len(sg_fy) > 2 else None
        total_sg = sg_fy['FY'].sum()
        pct1 = top1['FY'] / total_sg * 100
        pct_top3 = (sg_fy.nlargest(3,'FY')['FY'].sum() / total_sg * 100) if len(sg_fy)>=3 else 0

        txt = (f"<b>{top1['Sub-Grupo']}</b> lidera com <span class='neg'>{fmt(top1['FY'])}</span> "
               f"({pct1:.1f}% do ranking)")
        if top2 is not None:
            txt += f", seguido por <b>{top2['Sub-Grupo']}</b> ({fmt(top2['FY'])})"
        if top3 is not None:
            txt += f" e <b>{top3['Sub-Grupo']}</b> ({fmt(top3['FY'])})"
        txt += (f". Os 3 maiores sub-grupos juntos representam <span class='neg'>{pct_top3:.1f}%</span> "
                f"de todo o ranking, totalizando <b>{fmt(total_sg)}</b>.")
        note(txt)

    # ── Gráfico 4: Pareto Fornecedores ──
    with col4:
        st.subheader("Top Fornecedores (Pareto)")
        forn_fy = sai_df.groupby('Forn/Clie')['FY'].sum().nlargest(8).reset_index()
        forn_fy['Acum%'] = (forn_fy['FY'].cumsum() / forn_fy['FY'].sum() * 100).round(1)
        fig4 = go.Figure()
        fig4.add_bar(x=forn_fy['Forn/Clie'].str[:14], y=forn_fy['FY'],
                     marker_color='#0f6fff', name='Valor')
        fig4.add_scatter(x=forn_fy['Forn/Clie'].str[:14], y=forn_fy['Acum%'],
                         yaxis='y2', line=dict(color='#f59e0b', width=2.5),
                         mode='lines+markers', name='Acum %')
        fig4.update_layout(yaxis2=dict(overlaying='y', side='right', range=[0,110], ticksuffix='%'),
                           legend=dict(orientation='h', y=-0.25), xaxis_tickangle=-30)
        st.plotly_chart(fig4, use_container_width=True)

        forn1 = forn_fy.iloc[0]
        forn2 = forn_fy.iloc[1] if len(forn_fy)>1 else None
        acum2 = forn_fy.iloc[1]['Acum%'] if forn2 is not None else forn1['Acum%']
        total_forn = forn_fy['FY'].sum()
        pct_f1 = forn1['FY']/total_forn*100
        txt_f = (f"<b>{forn1['Forn/Clie'][:25]}</b> é o maior fornecedor com "
                 f"<span class='neg'>{fmt(forn1['FY'])}</span> ({pct_f1:.1f}%)")
        if forn2 is not None:
            txt_f += f". Somando o 2º ({forn2['Forn/Clie'][:18]}), os dois já acumulam <span class='neg'>{acum2:.0f}%</span> do gasto com fornecedores"
        txt_f += f". Total dos top 8: <b>{fmt(total_forn)}</b>."
        note(txt_f)

# ══════════════════════════════════════════════════════════════════════════
# ABA 2 — TABELAS COMPARATIVAS
# ══════════════════════════════════════════════════════════════════════════
elif aba == "📋 Tabelas Comparativas":
    st.title("📋 Fluxo de Caixa · Tabela Comparativa")
    if not need_fc(): st.stop()

    meses_disp = [m for m in MESES_COLS if m in df_fc.columns]
    cenarios   = list(df_fc['Cenário'].dropna().unique())

    col_c, col_a, col_b = st.columns([1,1,1])
    with col_c: cenario = st.selectbox("Cenário", cenarios)
    with col_a: mes_a = st.selectbox("Mês A", meses_disp, index=0)
    with col_b: mes_b = st.selectbox("Mês B", meses_disp, index=min(1, len(meses_disp)-1))

    df_cen = df_fc[df_fc['Cenário'] == cenario]
    rec_df = df_cen[df_cen['Tipologia'] == 'Entrada']
    sai_df = df_cen[df_cen['Tipologia'] == 'Saída']

    recA, recB = rec_df[mes_a].sum(), rec_df[mes_b].sum()
    depA, depB = sai_df[mes_a].sum(), sai_df[mes_b].sum()
    sobA, sobB = recA - depA, recB - depB

    k1,k2,k3 = st.columns(3)
    k1.metric(f"Receitas {mes_a}→{mes_b}", fmt(recB), delta=f"{((recB-recA)/recA*100 if recA else 0):.1f}%")
    k2.metric(f"Despesas {mes_a}→{mes_b}", fmt(depB), delta=f"{((depB-depA)/depA*100 if depA else 0):.1f}%")
    k3.metric("Sobra de Caixa", fmt(sobB), delta=f"Δ {fmt(sobB-sobA)}")

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader(f"Receitas × Despesas × Sobra · {mes_a} vs {mes_b}")
        df_comp = pd.DataFrame({
            'Mês':   [mes_a, mes_b]*3,
            'Valor': [recA, recB, depA, depB, sobA, sobB],
            'Tipo':  ['Receita']*2 + ['Despesa']*2 + ['Sobra']*2
        })
        fig = px.bar(df_comp, x='Mês', y='Valor', color='Tipo', barmode='group',
                     color_discrete_map={'Receita':'#00c48c','Despesa':'#ef4444','Sobra':'#0f6fff'},
                     text_auto='.2s')
        st.plotly_chart(fig, use_container_width=True)

        var_dep = depB - depA
        var_rec = recB - recA
        var_sob = sobB - sobA
        ratioA  = depA/recA if recA>0 else 0
        ratioB  = depB/recB if recB>0 else 0
        note(
            f"Comparando <b>{mes_a}</b> e <b>{mes_b}</b>: "
            f"as receitas {'<span class=\"pos\">subiram ' if var_rec>=0 else '<span class=\"neg\">caíram '}"
            f"{fmt(abs(var_rec))}</span> e as despesas "
            f"{'<span class=\"neg\">subiram ' if var_dep>=0 else '<span class=\"pos\">caíram '}"
            f"{fmt(abs(var_dep))}</span>. "
            f"A relação despesa/receita passou de <span class='neg'>{ratioA:.1f}x</span> em {mes_a} "
            f"para <span class='neg'>{ratioB:.1f}x</span> em {mes_b}. "
            f"A sobra de caixa {'<span class=\"pos\">melhorou ' if var_sob>=0 else '<span class=\"neg\">piorou '}"
            f"{fmt(abs(var_sob))}</span> entre os dois meses."
        )

    with col2:
        st.subheader("Despesas por Sub-Grupo (Comparativo)")
        sg_a = sai_df.groupby('Sub-Grupo')[mes_a].sum().reset_index().rename(columns={mes_a:'Valor'})
        sg_b = sai_df.groupby('Sub-Grupo')[mes_b].sum().reset_index().rename(columns={mes_b:'Valor'})
        sg_a['Mês'] = mes_a; sg_b['Mês'] = mes_b
        fig2 = px.bar(pd.concat([sg_a, sg_b]), x='Valor', y='Sub-Grupo', color='Mês', barmode='group',
                      orientation='h', color_discrete_sequence=['#0f6fff','#00c48c'], text_auto='.2s')
        fig2.update_layout(yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig2, use_container_width=True)

        sg_merge = sai_df.groupby('Sub-Grupo')[[mes_a, mes_b]].sum()
        sg_merge['var'] = sg_merge[mes_b] - sg_merge[mes_a]
        maior_alta  = sg_merge['var'].idxmax()
        maior_queda = sg_merge['var'].idxmin()
        val_alta    = sg_merge.loc[maior_alta,  'var']
        val_queda   = sg_merge.loc[maior_queda, 'var']
        note(
            f"Sub-grupo com <b>maior aumento</b> de {mes_a} para {mes_b}: "
            f"<b>{maior_alta}</b> <span class='neg'>(+{fmt(val_alta)})</span>. "
            f"Sub-grupo com <b>maior redução</b>: "
            f"<b>{maior_queda}</b> <span class='pos'>({fmt(val_queda)})</span>. "
            f"Total de despesas em {mes_a}: <b>{fmt(depA)}</b> → {mes_b}: <b>{fmt(depB)}</b>."
        )

    st.subheader("📄 Detalhamento por Sub-Grupo")
    sg_comp = sai_df.groupby('Sub-Grupo')[[mes_a, mes_b]].sum().reset_index()
    sg_comp['Variação (R$)'] = sg_comp[mes_b] - sg_comp[mes_a]
    sg_comp['Variação (%)']  = ((sg_comp['Variação (R$)'] / sg_comp[mes_a].replace(0,pd.NA))*100).round(1)
    sg_comp = sg_comp.sort_values('Variação (R$)', ascending=True)
    for c in [mes_a, mes_b, 'Variação (R$)']: sg_comp[c] = sg_comp[c].apply(fmt)
    sg_comp['Variação (%)'] = sg_comp['Variação (%)'].apply(lambda v: f"{v:+.1f}%" if pd.notna(v) else '-')
    st.dataframe(sg_comp, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════════════════════
# ABA 3 — FORNECEDORES & CLIENTES
# ══════════════════════════════════════════════════════════════════════════
elif aba == "🤝 Fornecedores & Clientes":
    st.title("🤝 Fornecedores & Clientes")
    if not need_fc(): st.stop()

    cenarios = list(df_fc['Cenário'].dropna().unique())
    cenario  = st.selectbox("Cenário", cenarios)
    df_cen   = df_fc[df_fc['Cenário'] == cenario]
    modo     = st.radio("Visualizar", ["Top 10 Fornecedores", "Top 10 Clientes"], horizontal=True)
    tipo_tip = 'Saída' if 'Fornecedor' in modo else 'Entrada'
    label    = "fornecedor" if tipo_tip=='Saída' else "cliente"
    df_tipo  = df_cen[df_cen['Tipologia'] == tipo_tip]
    top10    = df_tipo.groupby('Forn/Clie')['FY'].sum().nlargest(10).reset_index()
    top10.columns = ['Nome','Total FY']
    top10['Nome'] = top10['Nome'].str.strip()
    meses_disp = [m for m in MESES_COLS if m in df_tipo.columns]

    col1, col2 = st.columns(2)
    with col1:
        st.subheader(modo + " · Ranking FY")
        fig = px.bar(top10, x='Total FY', y='Nome', orientation='h',
                     color='Total FY', color_continuous_scale='Blues', text_auto='.2s')
        fig.update_layout(coloraxis_showscale=False, yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig, use_container_width=True)

        total_top10   = top10['Total FY'].sum()
        total_geral   = df_tipo['FY'].sum()
        pct_top10     = total_top10 / total_geral * 100 if total_geral > 0 else 0
        top1n = top10.sort_values('Total FY',ascending=False).iloc[0]
        top2n = top10.sort_values('Total FY',ascending=False).iloc[1] if len(top10)>1 else None
        pct1n = top1n['Total FY']/total_geral*100 if total_geral>0 else 0
        txt = (f"<b>{top1n['Nome'][:28]}</b> é o maior {label} com "
               f"<span class='neg'>{fmt(top1n['Total FY'])}</span> ({pct1n:.1f}% do total)")
        if top2n is not None:
            txt += f". Em 2º lugar: <b>{top2n['Nome'][:22]}</b> com {fmt(top2n['Total FY'])}"
        txt += (f". O top 10 responde por <span class='neg'>{pct_top10:.1f}%</span> "
                f"de todas as {'saídas' if tipo_tip=='Saída' else 'entradas'} "
                f"({fmt(total_geral)} no total).")
        note(txt)

    with col2:
        st.subheader("Evolução Mensal")
        entidade = st.selectbox("Selecione", top10['Nome'].tolist())
        df_ent   = df_tipo[df_tipo['Forn/Clie'].str.strip() == entidade]
        evo_vals = df_ent[meses_disp].sum()
        df_evo   = pd.DataFrame({'Mês': meses_disp, 'Valor': evo_vals.values})
        cor = '#ef4444' if tipo_tip == 'Saída' else '#00c48c'
        fig2 = px.area(df_evo, x='Mês', y='Valor', markers=True, color_discrete_sequence=[cor])
        fig2.update_traces(fill='tozeroy')
        st.plotly_chart(fig2, use_container_width=True)

        meses_ativos = df_evo[df_evo['Valor']>0]
        if not meses_ativos.empty:
            mes_pico = meses_ativos.loc[meses_ativos['Valor'].idxmax(),'Mês']
            val_pico = meses_ativos['Valor'].max()
            mes_min  = meses_ativos.loc[meses_ativos['Valor'].idxmin(),'Mês']
            val_min  = meses_ativos['Valor'].min()
            total_ent = evo_vals.sum()
            media_m   = total_ent / len(meses_ativos)
            cor_cls = "neg" if tipo_tip=='Saída' else "pos"
            note(
                f"<b>{entidade[:28]}</b> acumulou "
                f"<span class='{cor_cls}'>{fmt(total_ent)}</span> em {len(meses_ativos)} meses. "
                f"Pico em <b>{mes_pico}</b> ({fmt(val_pico)}), "
                f"menor valor em <b>{mes_min}</b> ({fmt(val_min)}). "
                f"Média mensal: <span class='neu'>{fmt(media_m)}</span>."
            )

    st.subheader(f"📄 Tabela {modo}")
    tbl = top10.copy()
    for m in meses_disp[:4]:
        tbl[m] = df_tipo.groupby('Forn/Clie')[m].sum().reindex(tbl['Nome'].values).values
    tbl['Total FY']    = tbl['Total FY'].apply(fmt)
    tbl['Participação'] = (df_tipo.groupby('Forn/Clie')['FY'].sum().nlargest(10) /
                           df_tipo['FY'].sum() * 100).round(1).astype(str) + '%'
    tbl = tbl.reset_index(drop=True); tbl.index += 1
    st.dataframe(tbl, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════
# ABA 4 — ANÁLISE OPERACIONAL
# ══════════════════════════════════════════════════════════════════════════
elif aba == "🚛 Análise Operacional":
    st.title("🚛 Análise Operacional · Logística")
    if not need_op(): st.stop()

    total_frete  = df_op['Valor do Frete'].sum()
    total_lucro  = df_op['Lucro Operacional'].sum()
    margem_media = df_op['Margem Contribuição'].mean()*100
    peso_total   = df_op['PESO REAL'].sum()

    k1,k2,k3,k4 = st.columns(4)
    k1.metric("💰 Valor Total Frete",  fmt(total_frete))
    k2.metric("📈 Lucro Operacional",  fmt(total_lucro))
    k3.metric("📊 Margem Média",       f"{margem_media:.1f}%")
    k4.metric("⚖️ Peso Transportado",  f"{peso_total:,.0f} kg")

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Mix de Frota · Participação no Frete")
        frota = df_op.groupby('Tipo Veiculo Entrega')['Valor do Frete'].sum().reset_index().sort_values('Valor do Frete', ascending=False)
        fig = px.pie(frota, names='Tipo Veiculo Entrega', values='Valor do Frete', hole=0.55,
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_traces(textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)

        v1 = frota.iloc[0]; v2 = frota.iloc[1] if len(frota)>1 else None
        pct_v1 = v1['Valor do Frete']/total_frete*100
        txt_v = (f"<b>{v1['Tipo Veiculo Entrega']}</b> domina o mix de frota com "
                 f"<span class='pos'>{fmt(v1['Valor do Frete'])}</span> ({pct_v1:.1f}% do total de {fmt(total_frete)})")
        if v2 is not None:
            pct_v2 = v2['Valor do Frete']/total_frete*100
            txt_v += f". Em 2º lugar: <b>{v2['Tipo Veiculo Entrega']}</b> com {fmt(v2['Valor do Frete'])} ({pct_v2:.1f}%)"
        txt_v += f". São <b>{len(frota)}</b> tipos de veículo em operação no período."
        note(txt_v)

    with col2:
        st.subheader("Margem de Contribuição por Veículo")
        mg = df_op.groupby('Tipo Veiculo Entrega')['Margem Contribuição'].mean().reset_index()
        mg['Margem %'] = (mg['Margem Contribuição']*100).round(1)
        fig2 = px.bar(mg, x='Tipo Veiculo Entrega', y='Margem %',
                      color='Margem %', color_continuous_scale='Teal', text='Margem %')
        fig2.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig2.update_layout(coloraxis_showscale=False, yaxis=dict(range=[0,100], ticksuffix='%'))
        st.plotly_chart(fig2, use_container_width=True)

        melhor  = mg.loc[mg['Margem %'].idxmax()]
        pior    = mg.loc[mg['Margem %'].idxmin()]
        acima50 = mg[mg['Margem %'] >= 50]
        note(
            f"<b>{melhor['Tipo Veiculo Entrega']}</b> é o veículo mais eficiente com margem de "
            f"<span class='pos'>{melhor['Margem %']:.1f}%</span>, "
            f"enquanto <b>{pior['Tipo Veiculo Entrega']}</b> é o menos eficiente ({pior['Margem %']:.1f}%). "
            f"<span class='pos'>{len(acima50)} tipo(s)</span> de veículo operam com margem acima de 50%. "
            f"Média geral da frota: <span class='neu'>{margem_media:.1f}%</span>."
        )

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Top 10 Rotas · Lucro Operacional")
        df_op['Rota'] = df_op['Cidade do Remetente'] + ' → ' + df_op['Cidade de Entrega']
        rotas = df_op.groupby('Rota')['Lucro Operacional'].sum().nlargest(10).reset_index()
        fig3 = px.bar(rotas, x='Lucro Operacional', y='Rota', orientation='h',
                      color='Lucro Operacional', color_continuous_scale='Blues', text_auto='.2s')
        fig3.update_layout(coloraxis_showscale=False, yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig3, use_container_width=True)

        r1   = rotas.sort_values('Lucro Operacional',ascending=False).iloc[0]
        r2   = rotas.sort_values('Lucro Operacional',ascending=False).iloc[1] if len(rotas)>1 else None
        tot_r = rotas['Lucro Operacional'].sum()
        pct_r1 = r1['Lucro Operacional']/tot_r*100
        txt_r = (f"A rota mais lucrativa é <b>{r1['Rota']}</b> com "
                 f"<span class='pos'>{fmt(r1['Lucro Operacional'])}</span> ({pct_r1:.1f}% do top 10)")
        if r2 is not None:
            txt_r += f". Em 2º: <b>{r2['Rota']}</b> ({fmt(r2['Lucro Operacional'])})"
        txt_r += f". O top 10 de rotas soma <span class='pos'>{fmt(tot_r)}</span> em lucro operacional."
        note(txt_r)

    with col4:
        st.subheader("Top 10 Cidades Destino · Frete")
        cidades = df_op.groupby('Cidade de Entrega')['Valor do Frete'].sum().nlargest(10).reset_index()
        fig4 = px.bar(cidades, x='Valor do Frete', y='Cidade de Entrega', orientation='h',
                      color='Valor do Frete', color_continuous_scale='Greens', text_auto='.2s')
        fig4.update_layout(coloraxis_showscale=False, yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig4, use_container_width=True)

        c1   = cidades.sort_values('Valor do Frete',ascending=False).iloc[0]
        c2   = cidades.sort_values('Valor do Frete',ascending=False).iloc[1] if len(cidades)>1 else None
        tot_c = cidades['Valor do Frete'].sum()
        pct_c1 = c1['Valor do Frete']/total_frete*100
        pct_top10c = tot_c/total_frete*100
        txt_c = (f"<b>{c1['Cidade de Entrega']}</b> é o principal destino com "
                 f"<span class='pos'>{fmt(c1['Valor do Frete'])}</span> ({pct_c1:.1f}% do frete total)")
        if c2 is not None:
            txt_c += f". Em 2º: <b>{c2['Cidade de Entrega']}</b> ({fmt(c2['Valor do Frete'])})"
        txt_c += f". As 10 principais cidades concentram <span class='pos'>{pct_top10c:.1f}%</span> de todo o frete ({fmt(total_frete)})."
        note(txt_c)

    st.subheader("Decomposição de Custos por Tipo de Veículo")
    custos_cols = [c for c in ['Valor do ICMS','Valor Comissao Vendedor','Pis Cofins','Combustivel SP','Combustivel Castanhal'] if c in df_op.columns]
    df_custo = df_op.groupby('Tipo Veiculo Entrega')[custos_cols].sum().reset_index()
    df_melt  = df_custo.melt(id_vars='Tipo Veiculo Entrega', var_name='Custo', value_name='Valor')
    fig5 = px.bar(df_melt, x='Tipo Veiculo Entrega', y='Valor', color='Custo',
                  barmode='stack', text_auto='.2s',
                  color_discrete_sequence=['#ef4444','#f97316','#f59e0b','#8b5cf6','#0f6fff'])
    fig5.update_layout(legend=dict(orientation='h', y=-0.2))
    st.plotly_chart(fig5, use_container_width=True)

    custo_por_veiculo = df_custo.set_index('Tipo Veiculo Entrega')[custos_cols].sum(axis=1)
    v_maior_custo = custo_por_veiculo.idxmax()
    v_maior_val   = custo_por_veiculo.max()
    cat_maior     = df_op[custos_cols].sum().idxmax()
    cat_maior_val = df_op[custos_cols].sum().max()
    pct_cat       = cat_maior_val / df_op[custos_cols].sum().sum() * 100
    note(
        f"<b>{v_maior_custo}</b> é o tipo de veículo com maior custo operacional total "
        f"(<span class='neg'>{fmt(v_maior_custo_val := v_maior_val)}</span>). "
        f"A categoria de custo mais pesada em toda a frota é <b>{cat_maior}</b> "
        f"com <span class='neg'>{fmt(cat_maior_val)}</span> ({pct_cat:.1f}% do total de custos)."
    )

# ══════════════════════════════════════════════════════════════════════════
# ABA 5 — DESPESAS × RECEITAS
# ══════════════════════════════════════════════════════════════════════════
elif aba == "💸 Despesas × Receitas":
    st.title("💸 Despesas × Receitas por Categoria")
    if not need_fc(): st.stop()

    cenarios = list(df_fc['Cenário'].dropna().unique())
    col_c, col_t, col_s = st.columns([1,1,2])
    with col_c: cenario = st.selectbox("Cenário", cenarios)
    with col_t: tipo = st.selectbox("Tipo", ["Despesa (Saída)", "Receita (Entrada)"])

    df_cen  = df_fc[df_fc['Cenário'] == cenario]
    tip_val = 'Saída' if 'Despesa' in tipo else 'Entrada'
    df_tipo = df_cen[df_cen['Tipologia'] == tip_val]
    cats    = sorted(df_tipo['Sub-Grupo'].dropna().unique())
    with col_s: cat = st.selectbox("Categoria", cats)

    meses_disp = [m for m in MESES_COLS if m in df_tipo.columns]
    df_cat   = df_tipo[df_tipo['Sub-Grupo'] == cat]
    vals     = df_cat[meses_disp].sum()
    total    = vals.sum()
    n_ativos = int((vals>0).sum())
    maximo   = vals.max()
    mes_pico = meses_disp[vals.argmax()] if maximo > 0 else '-'

    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Total FY",        fmt(total))
    k2.metric("Pico",            f"{fmt(maximo)} ({mes_pico})")
    k3.metric("Meses c/ dados",  f"{n_ativos} / {len(meses_disp)}")
    k4.metric("Média Mensal",    fmt(total / max(n_ativos,1)))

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

        vals_ativos = vals[vals>0]
        mes_min = meses_disp[vals.argmin()] if n_ativos>0 else '-'
        val_min = vals[vals>0].min() if n_ativos>0 else 0
        media_m = total / n_ativos if n_ativos>0 else 0
        variacao_pct = ((maximo - val_min)/val_min*100) if val_min>0 else 0
        cor_cls = "neg" if tip_val=='Saída' else "pos"
        note(
            f"A categoria <b>{cat}</b> acumulou <span class='{cor_cls}'>{fmt(total)}</span> "
            f"em {n_ativos} meses com dados. "
            f"O pico foi em <b>{mes_pico}</b> ({fmt(maximo)}) "
            f"e o menor valor registrado em <b>{mes_min}</b> ({fmt(val_min)}), "
            f"uma variação de <span class='neg'>{variacao_pct:.1f}%</span> entre os extremos. "
            f"Média mensal: <span class='neu'>{fmt(media_m)}</span>."
        )

    with col2:
        st.subheader("Participação no Total")
        total_tipo = df_tipo[meses_disp].sum().sum()
        part = total / total_tipo * 100 if total_tipo else 0
        fig2 = go.Figure(go.Indicator(
            mode="gauge+number",
            value=round(part,1),
            number={'suffix':'%','font':{'size':36}},
            gauge={'axis':{'range':[0,100]},'bar':{'color':cor},
                   'bgcolor':'#f1f5f9','steps':[{'range':[0,100],'color':'#f1f5f9'}]},
            title={'text':f"% sobre total {tipo[:7]}s"}
        ))
        fig2.update_layout(height=250, margin=dict(t=40,b=0,l=20,r=20))
        st.plotly_chart(fig2, use_container_width=True)
        cor_cls = "neg" if tip_val=='Saída' else "pos"
        note(
            f"<b>{cat}</b> representa <span class='{cor_cls}'>{part:.1f}%</span> "
            f"de todas as {tipo.split('(')[0].strip().lower()}s no cenário <b>{cenario}</b>. "
            f"Total geral do cenário: <b>{fmt(total_tipo)}</b>."
        )

    st.subheader("🌊 Waterfall · Cascata de Custos Operacionais (FY)")
    sai_df = df_cen[df_cen['Tipologia'] == 'Saída']
    sg_fy  = sai_df.groupby('Sub-Grupo')['FY'].sum().nlargest(10).sort_values(ascending=False)
    fig3 = go.Figure(go.Waterfall(
        orientation='v', measure=['relative']*len(sg_fy),
        x=sg_fy.index.tolist(), y=sg_fy.values.tolist(),
        connector={'line':{'color':'#e2e8f0'}},
        increasing={'marker':{'color':'#ef4444'}},
        decreasing={'marker':{'color':'#00c48c'}},
        text=[f"R${v/1e6:.1f}M" for v in sg_fy.values], textposition='outside',
    ))
    fig3.update_layout(xaxis_tickangle=-25, showlegend=False)
    st.plotly_chart(fig3, use_container_width=True)

    sg1 = sg_fy.index[0]; sg1_val = sg_fy.iloc[0]
    sg2 = sg_fy.index[1] if len(sg_fy)>1 else None; sg2_val = sg_fy.iloc[1] if len(sg_fy)>1 else 0
    total_w = sg_fy.sum()
    pct_sg1 = sg1_val/total_w*100
    pct_top3 = sg_fy.iloc[:3].sum()/total_w*100 if len(sg_fy)>=3 else pct_sg1
    txt_w = (f"<b>{sg1}</b> lidera a cascata com <span class='neg'>{fmt(sg1_val)}</span> "
             f"({pct_sg1:.1f}% do top 10)")
    if sg2 is not None:
        txt_w += f", seguido por <b>{sg2}</b> ({fmt(sg2_val)})"
    txt_w += (f". Os 3 maiores sub-grupos concentram <span class='neg'>{pct_top3:.1f}%</span> "
              f"dos custos. Total dos top 10 no FY ({cenario}): <b>{fmt(total_w)}</b>.")
    note(txt_w)
import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)
sns.set_style("whitegrid")

# -------- CONFIG PÁGINA --------
st.set_page_config(
    page_title="Dashboard Atrasos Aéreos",
    page_icon="✈️",
    layout="wide"
)

# -------- CSS CUSTOM (tema púrpura/azul) --------
st.markdown("""
<style>
body, .stApp {
    background-color: #0F1321;
    color: #0F1321
}
[data-testid="stSidebar"] {
    background-color: #191C2D;
}
h1, h2, h3, h4 {
    color: #A480FF !important;
}
.metric-boxes {
    display: flex;
    gap: 14px;
    margin-bottom: 20px;
}
.metric-item {
    flex: 1;
    padding: 16px;
    border-radius: 14px;
    text-align: center;
    font-weight: bold;
    font-size: 15px;
    color: #fff;
    background: linear-gradient(135deg, #4A3AFF, #6F8BFF);
    transition: 0.2s;
    display: flex;
    flex-direction: column;
    justify-content: center;
    min-height: 80px;
}
.metric-item:hover {
    transform: scale(1.04);
    box-shadow: 0 6px 25px rgba(0,0,0,0.45);
}
.purple { background: linear-gradient(135deg, #7F00FF, #E100FF); }
.teal { background: linear-gradient(135deg, #00BFA5, #1DE9B6); }
.pink { background: linear-gradient(135deg, #FF4081, #FF80AB); }

.stTextInput input, .stSelectbox, .stMultiSelect, .stNumberInput input {
    color: #fff;
}
h1 { font-size: 30px; }
h2 { font-size: 22px; }
</style>
""", unsafe_allow_html=True)

# -------- FUNÇÃO DE CARGA --------
@st.cache_data
def carregar_dataset():
    arquivos = {2022: 'dataset/VRA2022.csv', 2023: 'dataset/VRA2023.csv', 2024: 'dataset/VRA2024.csv'}
    dfs = []
    for ano, caminho in arquivos.items():
        try:
            df_temp = pd.read_csv(caminho, sep=';', encoding='utf-8', dtype={'Código Justificativa': str})
            df_temp['ano'] = ano
            dfs.append(df_temp)
        except Exception:
            continue
    if not dfs:
        st.error("⚠️ Nenhum CSV encontrado. Coloque os arquivos na pasta `dataset/`.")
        st.stop()
    df = pd.concat(dfs, ignore_index=True)
    if 'Situação Voo' in df.columns:
        df = df[df['Situação Voo'] == 'REALIZADO'].copy()
    for col in ['Partida Prevista', 'Partida Real', 'Chegada Prevista', 'Chegada Real']:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], format='%d/%m/%Y %H:%M', errors='coerce')
    if {'Partida Real','Partida Prevista'}.issubset(df.columns):
        df['atraso_min'] = (df['Partida Real'] - df['Partida Prevista']).dt.total_seconds() / 60
        df['atrasado'] = (df['atraso_min'] > 15).astype(int)
    else:
        df['atrasado'] = 0
    if 'Partida Prevista' in df.columns:
        df['dia_semana'] = df['Partida Prevista'].dt.day_name()
        bins = [-1, 6, 12, 18, 24]
        labels = ['Madrugada','Manhã','Tarde','Noite']
        df['periodo'] = pd.cut(df['Partida Prevista'].dt.hour, bins=bins, labels=labels, right=False)
    else:
        df['dia_semana'] = 'Desconhecido'
        df['periodo'] = 'Desconhecido'
    return df

# carregar
df = carregar_dataset()

# -------- HEADER --------
st.markdown("<h1 style='text-align:center;'>📊 Dashboard de Atrasos Aéreos</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#BBB;'>Monitoramento de voos no Brasil (2022-2024)</p>", unsafe_allow_html=True)

# -------- SIDEBAR --------
st.sidebar.header("Filtros")
anos = sorted(df['ano'].unique())
sel_anos = st.sidebar.multiselect("Selecione Ano(s)", anos, default=anos)
if not sel_anos:
    st.warning("Escolha pelo menos 1 ano")
    st.stop()
df_f = df[df['ano'].isin(sel_anos)]

# -------- KPIs --------
st.subheader("Visão Geral")
total = df_f.shape[0]
atrasos = int(df_f['atrasado'].sum())
taxa = (atrasos / total * 100) if total else 0
st.markdown(f"""
<div class="metric-boxes">
    <div class="metric-item purple">✈️<br>Total de Voos<br><b style='font-size:20px;'>{total:,}</b></div>
    <div class="metric-item teal">⏱<br>Voos Atrasados<br><b style='font-size:20px;'>{atrasos:,}</b></div>
    <div class="metric-item pink">📉<br>Taxa de Atraso<br><b style='font-size:20px;'>{taxa:.1f}%</b></div>
</div>
""", unsafe_allow_html=True)

st.divider()

# -------- AEROPORTOS --------
st.header("✈️ Aeroportos com Mais Atrasos")
rank = df_f.groupby('ICAO Aeródromo Origem')['atrasado'].sum().sort_values(ascending=False).head(10)
if not rank.empty:
    fig, ax = plt.subplots(figsize=(10,5))
    fig.patch.set_facecolor('#0F1321')
    ax.set_facecolor('#0F1321')
    sns.barplot(x=rank.values, y=rank.index, ax=ax, palette="viridis")
    ax.set_title("Top 10 Aeroportos", color="#A480FF")
    ax.tick_params(colors="white")
    st.pyplot(fig)
else:
    st.info("Sem dados para aeroportos.")

# -------- COMPANHIAS --------
st.header("🏢 Companhias com Mais Atrasos")
if len(sel_anos) > 1:
    top_empresas = df_f.groupby('ICAO Empresa Aérea')['atrasado'].sum().nlargest(10).index
    df_plot = df_f[df_f['ICAO Empresa Aérea'].isin(top_empresas)]
    comp = df_plot.groupby(['ano','ICAO Empresa Aérea'])['atrasado'].sum().reset_index()
    if not comp.empty:
        fig2, ax2 = plt.subplots(figsize=(12,5))
        fig2.patch.set_facecolor('#0F1321')
        ax2.set_facecolor('#0F1321')
        sns.barplot(data=comp, x='ICAO Empresa Aérea', y='atrasado', hue='ano', ax=ax2, palette='mako')
        ax2.set_title("Comparativo Anual por Companhia", color="#A480FF")
        ax2.tick_params(colors="white", labelrotation=45)
        legend = ax2.legend()
        if legend:
            legend.get_frame().set_facecolor('#191C2D')
            for text in legend.get_texts(): text.set_color('white')
        st.pyplot(fig2)
else:
    st.info("Selecione mais de um ano para comparar companhias.")

# -------- ATRASOS POR DIA/PERÍODO --------
st.header("📅 Distribuição de Atrasos")
col1, col2 = st.columns(2)

with col1:
    st.subheader("Por Dia da Semana")
    atrasos_dia = df_f.groupby('dia_semana')['atrasado'].sum()
    ordem = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    atrasos_dia = atrasos_dia.reindex(ordem).fillna(0)
    if not atrasos_dia.empty:
        fig3, ax3 = plt.subplots(figsize=(7,4))
        fig3.patch.set_facecolor('#0F1321')
        ax3.set_facecolor('#0F1321')
        sns.barplot(x=atrasos_dia.index, y=atrasos_dia.values, ax=ax3, palette='crest')
        ax3.set_title("Atrasos por Dia", color="#A480FF")
        ax3.set_xticklabels(['Seg','Ter','Qua','Qui','Sex','Sáb','Dom'])
        ax3.tick_params(colors='white')
        st.pyplot(fig3)

with col2:
    st.subheader("Por Período do Dia")
    atrasos_periodo = df_f.groupby('periodo')['atrasado'].sum()
    ordem_p = ['Madrugada','Manhã','Tarde','Noite']
    atrasos_periodo = atrasos_periodo.reindex(ordem_p).fillna(0)
    if not atrasos_periodo.empty:
        fig4, ax4 = plt.subplots(figsize=(7,4))
        fig4.patch.set_facecolor('#0F1321')
        ax4.set_facecolor('#0F1321')
        sns.barplot(x=atrasos_periodo.index, y=atrasos_periodo.values, ax=ax4, palette='rocket')
        ax4.set_title("Atrasos por Período", color="#A480FF")
        ax4.tick_params(colors='white')
        st.pyplot(fig4)

st.divider()

# -------- TENDÊNCIAS --------
st.header("📈 Tendência de Atrasos 2022-2024")
anos_req = [2022,2023,2024]
if all(ano in df_f['ano'].unique() for ano in anos_req):
    pivot = df_f.pivot_table(index='ICAO Aeródromo Origem', columns='ano', values='atrasado', aggfunc='sum').fillna(0)
    for ano in anos_req:
        if ano not in pivot.columns:
            pivot[ano] = 0
    inc = (pivot[2023] >= pivot[2022]) & (pivot[2024] > pivot[2023])
    dec = (pivot[2023] <= pivot[2022]) & (pivot[2024] < pivot[2023])
    df_inc = pivot[inc].copy(); df_dec = pivot[dec].copy()
    df_inc['var'] = df_inc[2024] - df_inc[2022]
    df_dec['var'] = df_dec[2024] - df_dec[2022]
    c1,c2 = st.columns(2)
    with c1:
        st.subheader("Tendência de Aumento")
        if not df_inc.empty:
            top_inc = df_inc.sort_values('var', ascending=False).head(10)
            fig5, ax5 = plt.subplots(figsize=(7,4))
            fig5.patch.set_facecolor('#0F1321'); ax5.set_facecolor('#0F1321')
            sns.barplot(x=top_inc['var'], y=top_inc.index, ax=ax5, palette='Reds_r')
            ax5.set_title("Maiores Aumentos", color="#A480FF")
            ax5.tick_params(colors='white')
            st.pyplot(fig5)
            st.expander("Detalhes").dataframe(df_inc)
        else:
            st.info("Nenhum aumento consistente identificado.")
    with c2:
        st.subheader("Tendência de Redução")
        if not df_dec.empty:
            top_dec = df_dec.sort_values('var').head(10)
            fig6, ax6 = plt.subplots(figsize=(7,4))
            fig6.patch.set_facecolor('#0F1321'); ax6.set_facecolor('#0F1321')
            sns.barplot(x=-top_dec['var'], y=top_dec.index, ax=ax6, palette='Greens_r')
            ax6.set_title("Maiores Reduções", color="#A480FF")
            ax6.tick_params(colors='white')
            st.pyplot(fig6)
            st.expander("Detalhes").dataframe(df_dec)
        else:
            st.info("Nenhuma redução consistente identificada.")
else:
    st.info("Selecione dados de 2022, 2023 e 2024 para visualizar tendências.")

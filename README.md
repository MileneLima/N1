# Dashboard de Análise de Voos - Aviação Brasileira

## Visão Geral

![img](./imgs/img1.png)

## Aeroportos com Mais Atrasos

![img](./imgs/img2.png)

## Companhias com Mais Atrasos

![img](./imgs/img3.png)

## Distribuição de Atrasos 

![img](./imgs/img4.png)

## Tendência de Atrasos entre 2022-2024

![img](./imgs/img5.png)

# 📊 Guia do Projeto

## 🚀 Tecnologias

- **Python** → linguagem central utilizada no desenvolvimento.  
- **Streamlit** → responsável pela interface web interativa.  
- **Pandas** → tratamento e análise de dados.  
- **Seaborn & Matplotlib** → geração das visualizações e gráficos.  

## ⚙️ Como Rodar o Dashboard

### 🔑 Pré-requisitos
- Ter **Python 3.8+** instalado no sistema.  

### 📥 Instalação
1. Clone este repositório:
   ```bash
   git clone https://github.com/MileneLima/N1.git
   cd N1
   ```

2. (Opcional, mas recomendado) Crie um ambiente virtual e ative-o:

   - **Windows**:
     ```bash
     python -m venv venv
     .\venv\Scripts\activate
     ```

   - **macOS / Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. Instale as dependências do projeto (certifique-se que o arquivo `requirements.txt` contém todas as libs necessárias como *streamlit*, *pandas*, *seaborn*, *matplotlib*):
   ```bash
   pip install -r requirements.txt
   ```

### ▶️ Execução
Com o ambiente virtual ativo, rode o comando abaixo no terminal:

```bash
streamlit run app.py
```

A aplicação será carregada automaticamente no navegador. 🚀

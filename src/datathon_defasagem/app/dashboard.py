import datetime

import requests
import streamlit as st

from datathon_defasagem.config import settings

st.set_page_config(
    page_title="Projeto Datathon",
    page_icon=":material/stars_2:",
    layout="wide",
)

st.title(":material/school: Sistema de apoio ao professor da Passos Mágicos")
st.markdown("Insira os dados do aluno para avaliar o risco de defasagem.")

with st.form("prediction_form"):
    col1, col2 = st.columns(2)

    with col1:
        ra = st.text_input("Número de Identificação (Opcional)", "000")
        ano_ref = st.number_input(
            "Ano Letivo",
            min_value=1800,
            max_value=datetime.date.today().year,
            value=datetime.date.today().year,
        )
        genero = st.selectbox("Gênero", ["Masculino", "Feminino"])
        bond = st.number_input("Anos de Vínculo", min_value=0, value=1)
        inst = st.selectbox(
            "Instituição", ["Pública", "Privada", "Concluído", "Não Informado"]
        )
        fase = st.slider("Fase Atual", 0, 9, 1)
        stone = st.selectbox("Pedra Atual", ["Quartzo", "Ágata", "Ametista", "Topázio"])

    with col2:
        ida = st.number_input("Indicador de desempenho acadêmico", 0.0, 10.0, 5.0)
        ipv = st.number_input("Indicador de ponto de virada", 0.0, 10.0, 5.0)
        ian = st.number_input("Indicador de adequação de nível", 0.0, 10.0, 5.0)
        ieg = st.number_input("Indicador de engajamento", 0.0, 10.0, 5.0)
        iaa = st.number_input("Indicador de autoavaliação", 0.0, 10.0, 5.0)
        ips = st.number_input("Indicador psicossocial", 0.0, 10.0, 5.0)
        ipp = st.number_input("Indicador psicopedagógico", 0.0, 10.0, 5.0)

    submit = st.form_submit_button("Avaliar Risco")

if submit:
    # Preparar payload para a API
    payload = {
        "ra": ra,
        "ano_ref": ano_ref,
        "genero": genero,
        "instituicao_de_ensino": inst,
        "qtd_anos_vinculo": bond,
        "fase": fase,
        "pedra_atual": stone,
        "ian": ian,
        "ida": ida,
        "ieg": ieg,
        "iaa": iaa,
        "ips": ips,
        "ipp": ipp,
        "ipv": ipv,
    }

    try:
        response = requests.post(f"{settings.api_base_url}/predict", json=payload)
        res_data = response.json()

        if res_data["risk_label"] == "High Risk":
            st.error(
                f"⚠️ **ALERTA DE RISCO ALTO** (Probabilidade: {res_data['probability']:.2%})"
            )
            st.info("Recomendação: Agendar mentoria pedagógica prioritária.")
        else:
            st.success(
                f"✅ **Baixo Risco** (Probabilidade: {res_data['probability']:.2%})"
            )

    except Exception:
        st.error("Erro ao conectar com a API. Verifique se o servidor está rodando.")

"""Interface Streamlit para diagnosticar conhecimento prévio."""

import logging

import streamlit as st

from copiloto import (
    OpenAIAPIError,
    avaliar_resposta_diagnostica,
    gerar_pergunta_diagnostica,
    verificar_conexao,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

st.set_page_config(page_title="Copiloto de Estudos", page_icon="📚")
st.title("Copiloto de Estudos")
st.caption("Vamos começar descobrindo o que você já sabe sobre o tema.")

if st.button("Testar conexão com a API"):
    with st.spinner("Verificando a chave..."):
        try:
            verificar_conexao()
        except OpenAIAPIError as error:
            st.error(str(error))
        else:
            st.success("Conexão autenticada.")

with st.form("tema_form"):
    tema = st.text_input("Qual assunto você quer estudar hoje?", key="tema_input")
    enviar_tema = st.form_submit_button("Gerar pergunta diagnóstica")

if enviar_tema:
    if not tema.strip():
        st.warning("Digite um tema antes de enviar.")
    else:
        st.session_state.tema_atual = ""
        st.session_state.pergunta_diagnostica = ""
        st.session_state.feedback_diagnostico = ""
        st.session_state.resposta_diagnostica = ""
        with st.spinner("Preparando uma pergunta sobre o tema..."):
            try:
                pergunta_diagnostica = gerar_pergunta_diagnostica(tema.strip())
            except OpenAIAPIError as error:
                st.error(str(error))
            else:
                st.session_state.tema_atual = tema.strip()
                st.session_state.pergunta_diagnostica = pergunta_diagnostica

if st.session_state.get("pergunta_diagnostica"):
    st.subheader(f"Diagnóstico: {st.session_state.tema_atual}")
    st.write(st.session_state.pergunta_diagnostica)

    with st.form("resposta_diagnostica_form"):
        resposta = st.text_area(
            "Escreva sua resposta",
            key="resposta_diagnostica",
        )
        enviar_resposta = st.form_submit_button("Receber feedback")

    if enviar_resposta:
        if not resposta.strip():
            st.warning("Escreva uma resposta para receber o feedback.")
        else:
            with st.spinner("Analisando sua resposta..."):
                try:
                    feedback = avaliar_resposta_diagnostica(
                        st.session_state.tema_atual,
                        st.session_state.pergunta_diagnostica,
                        resposta.strip(),
                    )
                except OpenAIAPIError as error:
                    st.error(str(error))
                else:
                    st.session_state.feedback_diagnostico = feedback

    if st.session_state.get("feedback_diagnostico"):
        st.subheader("Feedback do diagnóstico")
        st.write(st.session_state.feedback_diagnostico)

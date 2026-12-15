"""Interface Streamlit para testar a conexão e perguntar ao copiloto."""

import logging

import streamlit as st

from copiloto import OpenAIAPIError, responder_pergunta, verificar_conexao


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

st.set_page_config(page_title="Copiloto de Estudos", page_icon="📚")
st.title("Copiloto de Estudos")
st.caption("Teste da conexão com a API da OpenAI")

if st.button("Testar conexão com a API"):
    with st.spinner("Verificando a chave..."):
        try:
            verificar_conexao()
        except OpenAIAPIError as error:
            st.error(str(error))
        else:
            st.success("Conexão autenticada.")

with st.form("pergunta_form"):
    pergunta = st.text_input("Faça uma pergunta")
    enviar = st.form_submit_button("Perguntar")

if enviar:
    if not pergunta.strip():
        st.warning("Digite uma pergunta antes de enviar.")
    else:
        with st.spinner("Consultando o modelo..."):
            try:
                resposta = responder_pergunta(pergunta)
            except OpenAIAPIError as error:
                st.error(str(error))
            else:
                st.subheader("Resposta")
                st.write(resposta)

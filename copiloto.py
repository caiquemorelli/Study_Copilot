"""Orquestra o diagnóstico de conhecimento entre interface e API."""

from openai_api import OpenAIAPIError, ask, test_connection


def verificar_conexao() -> None:
    test_connection()


def gerar_pergunta_diagnostica(tema: str) -> str:
    prompt = (
        "Você é um copiloto de estudos. Gere exatamente uma pergunta aberta, "
        "curta e clara para diagnosticar o conhecimento prévio do estudante sobre "
        "o tema informado. Faça uma pergunta que exija explicar uma ideia ou dar "
        "um exemplo. Não responda à pergunta, não dê uma aula e não inclua outras "
        "perguntas. Escreva em português do Brasil."
    )
    return ask(f"Tema de estudo: {tema}", system_prompt=prompt)


def avaliar_resposta_diagnostica(tema: str, pergunta: str, resposta: str) -> str:
    prompt = (
        "Você é um copiloto de estudos e está fazendo um diagnóstico inicial, "
        "não uma prova. Avalie a resposta do estudante em relação ao tema e à "
        "pergunta. Responda em português do Brasil, em até três frases. Diga o que "
        "a resposta demonstra que a pessoa já sabe e indique, com gentileza, algo "
        "que poderia esclarecer ou estudar melhor. Não invente erros, não dê nota "
        "numérica e não faça outra pergunta."
    )
    contexto = (
        f"Tema: {tema}\n"
        f"Pergunta diagnóstica: {pergunta}\n"
        f"Resposta do estudante: {resposta}"
    )
    return ask(contexto, system_prompt=prompt)


__all__ = [
    "OpenAIAPIError",
    "avaliar_resposta_diagnostica",
    "gerar_pergunta_diagnostica",
    "verificar_conexao",
]

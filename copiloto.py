"""Orquestra as ações do copiloto entre a interface e a API."""

from openai_api import OpenAIAPIError, ask, test_connection


def verificar_conexao() -> None:
    test_connection()


def responder_pergunta(pergunta: str) -> str:
    return ask(pergunta)


__all__ = ["OpenAIAPIError", "responder_pergunta", "verificar_conexao"]

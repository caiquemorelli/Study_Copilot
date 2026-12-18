"""Chamadas à API da OpenAI e tratamento básico de erros."""

import json
import logging
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


BASE_URL = "https://api.openai.com/v1"
MODEL = "gpt-5.4-mini"
TIMEOUT_SECONDS = 60
logger = logging.getLogger(__name__)


class OpenAIAPIError(Exception):
    """Erro de configuração, conexão ou resposta da API."""


def load_api_key() -> str | None:
    """Lê OPENAI_API_KEY do ambiente ou do .env ao lado deste arquivo."""
    key = os.getenv("OPENAI_API_KEY")
    if key:
        return key.strip().strip("\"'")

    env_path = Path(__file__).with_name(".env")
    if not env_path.exists():
        return None

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        if name.strip() == "OPENAI_API_KEY":
            return value.strip().strip("\"'") or None

    return None


def _api_request(path: str, api_key: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Authorization": f"Bearer {api_key}"}
    if data is not None:
        headers["Content-Type"] = "application/json"

    request = Request(f"{BASE_URL}{path}", data=data, headers=headers)
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        logger.error("A API respondeu com HTTP %s.", error.code)
        if error.code == 401:
            message = "A API recusou a chave. Confira OPENAI_API_KEY no arquivo .env."
        elif error.code == 429:
            message = "Limite ou saldo da API atingido. Confira os créditos na plataforma."
        elif error.code == 404:
            message = f"O modelo {MODEL} ou o endpoint não foi encontrado."
        else:
            message = f"A API respondeu com HTTP {error.code}."
        raise OpenAIAPIError(message) from error
    except URLError as error:
        logger.error("Falha de conexão com a API (%s).", type(error.reason).__name__)
        raise OpenAIAPIError(
            "Não foi possível conectar à API. Confira sua conexão com a internet."
        ) from error
    except TimeoutError as error:
        logger.error("Tempo limite excedido ao conectar à API.")
        raise OpenAIAPIError("A API demorou demais para responder. Tente novamente.") from error
    except json.JSONDecodeError as error:
        logger.error("A API retornou uma resposta que não é JSON válido.")
        raise OpenAIAPIError("A API retornou uma resposta inesperada.") from error


def test_connection() -> None:
    """Confirma a chave com uma consulta que não gera texto."""
    api_key = load_api_key()
    if not api_key:
        raise OpenAIAPIError(
            "Não encontrei OPENAI_API_KEY. Confira o arquivo .env na pasta do projeto."
        )

    _api_request("/models", api_key)
    logger.info("Conexão com a API autenticada.")


def ask(question: str, system_prompt: str | None = None) -> str:
    """Envia uma mensagem ao modelo e devolve a resposta em texto."""
    question = question.strip()
    if not question:
        raise OpenAIAPIError("Digite uma pergunta antes de enviar.")

    api_key = load_api_key()
    if not api_key:
        raise OpenAIAPIError(
            "Não encontrei OPENAI_API_KEY. Confira o arquivo .env na pasta do projeto."
        )

    messages = []
    if system_prompt:
        messages.append({"role": "developer", "content": system_prompt})
    messages.append({"role": "user", "content": question})

    result = _api_request(
        "/chat/completions",
        api_key,
        {
            "model": MODEL,
            "messages": messages,
            "max_completion_tokens": 300,
        },
    )

    choices = result.get("choices", [])
    if not choices:
        logger.error("A resposta da API não contém choices.")
        raise OpenAIAPIError("A API não retornou uma resposta de texto.")

    answer = choices[0].get("message", {}).get("content")
    if not answer:
        logger.error("A API retornou uma resposta vazia.")
        raise OpenAIAPIError("A API retornou uma resposta vazia.")

    return answer


def main() -> int:
    """Permite validar a API pelo terminal, se este arquivo for executado."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    print("Verificando a chave da API...", end=" ", flush=True)
    try:
        test_connection()
    except OpenAIAPIError as error:
        print("falhou.")
        print(error)
        return 1

    print("conexão autenticada.")
    question = input("Digite sua pergunta: ").strip()
    if not question:
        print("Nenhuma pergunta foi enviada.")
        return 0

    try:
        print("\nResposta:\n")
        print(ask(question))
    except OpenAIAPIError as error:
        print(error)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

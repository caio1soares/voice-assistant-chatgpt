"""
🧠 Módulo de Chat Engine (ChatGPT - OpenAI)
============================================
Motor de conversação utilizando a API do ChatGPT,
com histórico de contexto e personalidade configurável.
"""

import os
from openai import OpenAI
import logging

logger = logging.getLogger(__name__)


class ChatEngine:
    """Classe para gerenciar conversas com o ChatGPT."""

    # Persona do assistente (instrução de sistema)
    DEFAULT_SYSTEM_PROMPT = (
        "Você é Aria, uma assistente de voz inteligente, amigável e prestativa. "
        "Você responde de forma clara, concisa e natural, como em uma conversa falada. "
        "Mantenha respostas curtas e objetivas (máximo 3 parágrafos), pois serão "
        "convertidas em áudio. Evite usar markdown, listas numeradas, ou formatação "
        "complexa — prefira frases fluidas e naturais. Responda sempre no mesmo idioma "
        "em que o usuário falou."
    )

    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        """
        Inicializa o motor de chat.

        Args:
            api_key: Chave da API OpenAI (ou usa variável de ambiente)
            model: Modelo do ChatGPT a ser utilizado
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Chave da API OpenAI não configurada. "
                "Defina OPENAI_API_KEY no arquivo .env"
            )

        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.conversation_history = []
        self.system_prompt = self.DEFAULT_SYSTEM_PROMPT

        logger.info(f"ChatEngine inicializado com modelo: {model}")

    def set_system_prompt(self, prompt: str):
        """Define uma persona personalizada para o assistente."""
        self.system_prompt = prompt
        logger.info("Persona do assistente atualizada")

    def clear_history(self):
        """Limpa o histórico de conversa."""
        self.conversation_history = []
        logger.info("Histórico de conversa limpo")

    def get_history(self) -> list:
        """Retorna o histórico de conversa formatado."""
        return [
            {
                "role": msg["role"],
                "content": msg["content"],
            }
            for msg in self.conversation_history
        ]

    def chat(self, user_message: str) -> dict:
        """
        Envia uma mensagem para o ChatGPT e retorna a resposta.

        Args:
            user_message: Mensagem do usuário (texto transcrito)

        Returns:
            dict com 'response' (texto da resposta), 'tokens_used' (tokens consumidos),
            e 'success' (bool)
        """
        try:
            if not user_message.strip():
                return {
                    "response": "",
                    "tokens_used": 0,
                    "success": False,
                    "error": "Mensagem vazia",
                }

            # Adicionar mensagem do usuário ao histórico
            self.conversation_history.append(
                {"role": "user", "content": user_message}
            )

            # Montar mensagens com sistema + histórico
            messages = [
                {"role": "system", "content": self.system_prompt}
            ] + self.conversation_history

            # Limitar histórico para evitar exceder limite de tokens
            # Mantém as últimas 20 mensagens + sistema
            if len(messages) > 21:
                messages = [messages[0]] + messages[-20:]

            logger.info(f"Enviando para ChatGPT: '{user_message[:80]}...'")

            # Fazer a chamada à API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=500,
                temperature=0.7,
            )

            assistant_message = response.choices[0].message.content.strip()
            tokens_used = response.usage.total_tokens if response.usage else 0

            # Adicionar resposta ao histórico
            self.conversation_history.append(
                {"role": "assistant", "content": assistant_message}
            )

            logger.info(
                f"Resposta recebida ({tokens_used} tokens): "
                f"'{assistant_message[:80]}...'"
            )

            return {
                "response": assistant_message,
                "tokens_used": tokens_used,
                "success": True,
            }

        except Exception as e:
            logger.error(f"Erro no ChatGPT: {str(e)}")
            # Remover a mensagem do usuário que falhou do histórico
            if self.conversation_history and self.conversation_history[-1]["role"] == "user":
                self.conversation_history.pop()
            return {
                "response": "",
                "tokens_used": 0,
                "success": False,
                "error": str(e),
            }

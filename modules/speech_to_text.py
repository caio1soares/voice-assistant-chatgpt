"""
🎤 Módulo de Speech-to-Text (Whisper - OpenAI)
==============================================
Responsável pela transcrição de áudio em texto utilizando
o modelo Whisper da OpenAI, com suporte a múltiplos idiomas.
"""

import os
import whisper
import logging

logger = logging.getLogger(__name__)


class SpeechToText:
    """Classe para transcrição de áudio usando Whisper."""

    # Mapeamento de idiomas suportados
    SUPPORTED_LANGUAGES = {
        "pt": "Portuguese",
        "en": "English",
        "es": "Spanish",
        "fr": "French",
        "de": "German",
        "it": "Italian",
        "ja": "Japanese",
        "ko": "Korean",
        "zh": "Chinese",
        "auto": "Auto-detect",
    }

    def __init__(self, model_name: str = "base"):
        """
        Inicializa o modelo Whisper.
        
        Args:
            model_name: Nome do modelo ('tiny', 'base', 'small', 'medium', 'large')
        """
        self.model_name = model_name
        self.model = None
        logger.info(f"Inicializando Whisper com modelo: {model_name}")

    def load_model(self):
        """Carrega o modelo Whisper (lazy loading para otimizar inicialização)."""
        if self.model is None:
            logger.info(f"Carregando modelo Whisper '{self.model_name}'...")
            self.model = whisper.load_model(self.model_name)
            logger.info("Modelo Whisper carregado com sucesso!")
        return self.model

    def transcribe(self, audio_path: str, language: str = "auto") -> dict:
        """
        Transcreve um arquivo de áudio em texto.

        Args:
            audio_path: Caminho para o arquivo de áudio
            language: Código do idioma ('pt', 'en', 'es', etc.) ou 'auto'

        Returns:
            dict com 'text' (transcrição), 'language' (idioma detectado),
            'language_name' (nome do idioma) e 'success' (bool)
        """
        try:
            if not os.path.exists(audio_path):
                raise FileNotFoundError(f"Arquivo de áudio não encontrado: {audio_path}")

            model = self.load_model()

            # Configurar opções de transcrição
            options = {"fp16": False}  # Desabilitar fp16 para compatibilidade CPU
            if language != "auto":
                options["language"] = language

            logger.info(f"Transcrevendo áudio: {audio_path} (idioma: {language})")
            result = model.transcribe(audio_path, **options)

            detected_lang = result.get("language", language)
            lang_name = self.SUPPORTED_LANGUAGES.get(detected_lang, detected_lang)

            transcription = {
                "text": result["text"].strip(),
                "language": detected_lang,
                "language_name": lang_name,
                "success": True,
            }

            logger.info(f"Transcrição concluída: '{transcription['text'][:80]}...'")
            return transcription

        except FileNotFoundError as e:
            logger.error(str(e))
            return {"text": "", "language": "", "language_name": "", "success": False, "error": str(e)}
        except Exception as e:
            logger.error(f"Erro na transcrição: {str(e)}")
            return {"text": "", "language": "", "language_name": "", "success": False, "error": str(e)}

    @classmethod
    def get_supported_languages(cls) -> dict:
        """Retorna dicionário de idiomas suportados."""
        return cls.SUPPORTED_LANGUAGES.copy()

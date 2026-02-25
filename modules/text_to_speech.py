"""
🔊 Módulo de Text-to-Speech (gTTS - Google)
============================================
Responsável pela conversão de texto em áudio utilizando
a biblioteca gTTS, com suporte a múltiplos idiomas.
"""

import os
import uuid
import logging
from gtts import gTTS

logger = logging.getLogger(__name__)


class TextToSpeech:
    """Classe para síntese de voz usando gTTS."""

    # Mapeamento de códigos Whisper → códigos gTTS
    LANGUAGE_MAP = {
        "pt": "pt-br",
        "en": "en",
        "es": "es",
        "fr": "fr",
        "de": "de",
        "it": "it",
        "ja": "ja",
        "ko": "ko",
        "zh": "zh-cn",
    }

    def __init__(self, output_dir: str = "static/assets"):
        """
        Inicializa o sintetizador de voz.

        Args:
            output_dir: Diretório para salvar os arquivos de áudio gerados
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        logger.info(f"TextToSpeech inicializado. Output: {output_dir}")

    def synthesize(self, text: str, language: str = "pt") -> dict:
        """
        Converte texto em áudio MP3.

        Args:
            text: Texto para converter em áudio
            language: Código do idioma ('pt', 'en', 'es', etc.)

        Returns:
            dict com 'audio_path' (caminho do arquivo), 'audio_url' (URL relativa),
            e 'success' (bool)
        """
        try:
            if not text.strip():
                return {
                    "audio_path": "",
                    "audio_url": "",
                    "success": False,
                    "error": "Texto vazio",
                }

            # Mapear idioma para formato gTTS
            gtts_lang = self.LANGUAGE_MAP.get(language, "pt-br")

            # Gerar nome único para o arquivo
            filename = f"response_{uuid.uuid4().hex[:12]}.mp3"
            filepath = os.path.join(self.output_dir, filename)

            logger.info(f"Sintetizando áudio ({gtts_lang}): '{text[:80]}...'")

            # Criar áudio com gTTS
            tts = gTTS(text=text, lang=gtts_lang, slow=False)
            tts.save(filepath)

            # URL relativa para o frontend
            audio_url = f"/static/assets/{filename}"

            logger.info(f"Áudio gerado: {filepath}")

            return {
                "audio_path": filepath,
                "audio_url": audio_url,
                "success": True,
            }

        except Exception as e:
            logger.error(f"Erro na síntese de voz: {str(e)}")
            return {
                "audio_path": "",
                "audio_url": "",
                "success": False,
                "error": str(e),
            }

    def cleanup_old_files(self, max_files: int = 50):
        """
        Remove arquivos de áudio antigos para economizar espaço.

        Args:
            max_files: Número máximo de arquivos a manter
        """
        try:
            files = [
                os.path.join(self.output_dir, f)
                for f in os.listdir(self.output_dir)
                if f.startswith("response_") and f.endswith(".mp3")
            ]

            if len(files) > max_files:
                # Ordenar por data de modificação (mais antigos primeiro)
                files.sort(key=os.path.getmtime)
                files_to_remove = files[: len(files) - max_files]

                for f in files_to_remove:
                    os.remove(f)
                    logger.debug(f"Arquivo de áudio removido: {f}")

                logger.info(f"Limpeza: {len(files_to_remove)} arquivo(s) removido(s)")

        except Exception as e:
            logger.error(f"Erro na limpeza de arquivos: {str(e)}")

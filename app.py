"""
🎙️ Voice Assistant ChatGPT - Servidor Principal
=================================================
Aplicação web Flask que integra Whisper (STT) + ChatGPT (NLP) + gTTS (TTS)
para criar um assistente de voz inteligente e multilíngue.

Autor: [Seu Nome]
Desafio: DIO - Conversando por Voz com o ChatGPT
"""

import os
import uuid
import logging
from datetime import datetime

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from modules.speech_to_text import SpeechToText
from modules.chat_engine import ChatEngine
from modules.text_to_speech import TextToSpeech

# ─── Configuração ─────────────────────────────────────────────
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-20s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("VoiceAssistant")

# ─── Inicialização Flask ──────────────────────────────────────
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024  # 25MB max upload

# Garantir que o diretório de assets existe
os.makedirs("static/assets", exist_ok=True)

# ─── Inicialização dos Módulos ────────────────────────────────
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-3.5-turbo")
DEFAULT_LANG = os.getenv("DEFAULT_LANGUAGE", "pt")

stt = SpeechToText(model_name=WHISPER_MODEL)
tts = TextToSpeech(output_dir="static/assets")

# O ChatEngine é inicializado sob demanda (precisa de API key válida)
chat_engine = None


def get_chat_engine():
    """Obtém ou cria a instância do ChatEngine."""
    global chat_engine
    if chat_engine is None:
        chat_engine = ChatEngine(model=CHAT_MODEL)
    return chat_engine


# ─── Rotas ────────────────────────────────────────────────────

@app.route("/")
def index():
    """Renderiza a página principal do assistente."""
    languages = SpeechToText.get_supported_languages()
    return render_template(
        "index.html",
        languages=languages,
        default_lang=DEFAULT_LANG,
    )


@app.route("/api/process-voice", methods=["POST"])
def process_voice():
    """
    Endpoint principal: recebe áudio, transcreve, processa e retorna resposta em áudio.

    Fluxo: Áudio → Whisper (STT) → ChatGPT → gTTS (TTS) → Áudio de resposta
    """
    try:
        # 1. Receber arquivo de áudio
        if "audio" not in request.files:
            return jsonify({"success": False, "error": "Nenhum áudio recebido"}), 400

        audio_file = request.files["audio"]
        language = request.form.get("language", "auto")

        # Salvar áudio temporariamente
        temp_filename = f"temp_{uuid.uuid4().hex[:12]}.webm"
        temp_path = os.path.join("static/assets", temp_filename)
        audio_file.save(temp_path)

        logger.info(f"📥 Áudio recebido: {temp_path} | Idioma: {language}")

        # 2. Transcrever com Whisper (STT)
        logger.info("🎤 Etapa 1/3: Transcrevendo com Whisper...")
        transcription = stt.transcribe(temp_path, language=language)

        if not transcription["success"]:
            cleanup_temp(temp_path)
            return jsonify({
                "success": False,
                "error": f"Erro na transcrição: {transcription.get('error', 'Desconhecido')}",
                "step": "whisper",
            }), 500

        user_text = transcription["text"]
        detected_lang = transcription["language"]

        logger.info(f"✅ Transcrição: '{user_text}' (idioma: {detected_lang})")

        # 3. Processar com ChatGPT
        logger.info("🧠 Etapa 2/3: Processando com ChatGPT...")
        engine = get_chat_engine()
        chat_result = engine.chat(user_text)

        if not chat_result["success"]:
            cleanup_temp(temp_path)
            return jsonify({
                "success": False,
                "error": f"Erro no ChatGPT: {chat_result.get('error', 'Desconhecido')}",
                "step": "chatgpt",
            }), 500

        assistant_response = chat_result["response"]
        tokens = chat_result["tokens_used"]

        logger.info(f"✅ Resposta ({tokens} tokens): '{assistant_response[:80]}...'")

        # 4. Sintetizar áudio com gTTS
        logger.info("🔊 Etapa 3/3: Sintetizando áudio com gTTS...")
        tts_result = tts.synthesize(assistant_response, language=detected_lang)

        if not tts_result["success"]:
            cleanup_temp(temp_path)
            return jsonify({
                "success": False,
                "error": f"Erro no TTS: {tts_result.get('error', 'Desconhecido')}",
                "step": "gtts",
            }), 500

        logger.info(f"✅ Áudio de resposta gerado: {tts_result['audio_url']}")

        # Limpar arquivo temporário
        cleanup_temp(temp_path)

        # Limpeza periódica de arquivos antigos
        tts.cleanup_old_files(max_files=50)

        # 5. Retornar resultado completo
        return jsonify({
            "success": True,
            "transcription": user_text,
            "response": assistant_response,
            "audio_url": tts_result["audio_url"],
            "language": detected_lang,
            "language_name": transcription["language_name"],
            "tokens_used": tokens,
            "timestamp": datetime.now().isoformat(),
        })

    except ValueError as e:
        # API key não configurada
        logger.error(f"❌ Configuração: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e),
            "step": "config",
        }), 500
    except Exception as e:
        logger.error(f"❌ Erro inesperado: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Erro interno: {str(e)}",
            "step": "server",
        }), 500


@app.route("/api/clear-history", methods=["POST"])
def clear_history():
    """Limpa o histórico de conversa."""
    try:
        if chat_engine:
            chat_engine.clear_history()
        return jsonify({"success": True, "message": "Histórico limpo"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/history", methods=["GET"])
def get_history():
    """Retorna o histórico de conversa."""
    try:
        engine = get_chat_engine()
        history = engine.get_history()
        return jsonify({"success": True, "history": history})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/health", methods=["GET"])
def health_check():
    """Verifica o status do servidor e dos módulos."""
    return jsonify({
        "status": "online",
        "whisper_model": WHISPER_MODEL,
        "chat_model": CHAT_MODEL,
        "default_language": DEFAULT_LANG,
        "timestamp": datetime.now().isoformat(),
    })


def cleanup_temp(filepath: str):
    """Remove arquivo temporário."""
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except Exception:
        pass


# ─── Execução ─────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))

    print("\n" + "=" * 60)
    print("  🎙️  Voice Assistant ChatGPT")
    print("  Whisper (STT) + ChatGPT (NLP) + gTTS (TTS)")
    print("=" * 60)
    print(f"  🌐 Servidor: http://localhost:{port}")
    print(f"  🧠 Modelo ChatGPT: {CHAT_MODEL}")
    print(f"  🎤 Modelo Whisper: {WHISPER_MODEL}")
    print(f"  🌍 Idioma padrão: {DEFAULT_LANG}")
    print("=" * 60 + "\n")

    app.run(host="0.0.0.0", port=port, debug=True)

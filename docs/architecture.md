# Arquitetura do Voice Assistant ChatGPT

## Visão Geral

O sistema segue uma arquitetura de pipeline sequencial, onde cada módulo é responsável por uma etapa do processamento de voz.

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Frontend   │────▶│   Whisper    │────▶│   ChatGPT    │────▶│    gTTS      │
│  (Browser)   │     │   (STT)      │     │   (NLP)      │     │   (TTS)      │
│              │◀────│              │◀────│              │◀────│              │
└──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
     Áudio              Texto              Resposta            Áudio de
     do User            Transcrito         Textual             Resposta
```

## Fluxo de Dados

1. **Captura de Áudio** → Frontend usa `MediaRecorder API` para gravar
2. **Upload** → Áudio é enviado via `FormData` ao Flask
3. **STT** → Whisper transcreve áudio → texto
4. **NLP** → ChatGPT processa texto → gera resposta
5. **TTS** → gTTS converte resposta → áudio MP3
6. **Playback** → Frontend reproduz áudio automaticamente

## Módulos

### `SpeechToText` (Whisper)
- Carregamento lazy do modelo
- Suporte a 9 idiomas + auto-detect
- Configuração de modelo via `.env`

### `ChatEngine` (ChatGPT)
- Histórico de conversa com contexto
- Persona customizável (system prompt)
- Gerenciamento de tokens
- Limite de 20 mensagens no contexto

### `TextToSpeech` (gTTS)
- Mapeamento automático de idiomas Whisper → gTTS
- Limpeza automática de arquivos antigos
- Nomes únicos com UUID

## Stack Tecnológico

| Camada     | Tecnologia       | Finalidade                    |
|------------|------------------|-------------------------------|
| Frontend   | HTML/CSS/JS      | Interface web responsiva      |
| Backend    | Flask 3.1        | Servidor e API REST           |
| STT        | Whisper (OpenAI) | Transcrição de fala           |
| NLP        | ChatGPT API      | Processamento de linguagem    |
| TTS        | gTTS (Google)    | Síntese de voz                |

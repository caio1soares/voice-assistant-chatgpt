<div align="center">

# 🎙️ Aria — Voice Assistant com ChatGPT

### Converse por voz com inteligência artificial, sem digitar nada.

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![OpenAI](https://img.shields.io/badge/OpenAI-Whisper%20%2B%20ChatGPT-412991?style=for-the-badge&logo=openai&logoColor=white)](https://openai.com)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

<br/>

**Whisper** (Speech-to-Text) · **ChatGPT** (Processamento) · **gTTS** (Text-to-Speech)

<br/>

[🚀 Começar](#-instalação) · [📖 Como Funciona](#-como-funciona) · [🎯 Funcionalidades](#-funcionalidades) · [📸 Screenshots](#-screenshots)

</div>

---

## 📋 Sobre o Projeto

**Aria** é um assistente de voz inteligente e multilíngue que permite conversar naturalmente com o ChatGPT usando apenas a voz. O projeto foi desenvolvido como desafio prático da [Digital Innovation One (DIO)](https://www.dio.me/) — **"Conversando por Voz com o ChatGPT Utilizando Whisper (OpenAI) e Python"**.

Diferente de uma simples execução em notebook, este projeto oferece uma **aplicação web completa** com interface moderna, histórico de conversa, suporte multilíngue e visualização de áudio em tempo real.

---

## 🎯 Funcionalidades

| Feature | Descrição |
|---------|-----------|
| 🎤 **Gravação de Voz** | Capture áudio diretamente pelo navegador com visualização de onda em tempo real |
| 🧠 **IA Conversacional** | Respostas inteligentes do ChatGPT com contexto de conversa mantido |
| 🔊 **Resposta por Voz** | A resposta é automaticamente convertida em áudio e reproduzida |
| 🌍 **Multilíngue** | Suporte a Português, Inglês, Espanhol, Francês, Alemão, Italiano, Japonês, Coreano e Chinês |
| 🔄 **Detecção Automática** | O Whisper detecta automaticamente o idioma falado |
| 💬 **Histórico** | Mantém contexto entre mensagens para conversas naturais |
| 🎨 **Interface Premium** | Design dark glassmorphism com animações suaves |
| ⌨️ **Atalho** | Pressione `Espaço` para gravar rapidamente |
| 📱 **Responsivo** | Funciona em desktop e mobile |

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│                      🌐 Frontend (Browser)                   │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────────┐  │
│  │MediaRecorder│  │  Chat UI   │  │  Audio Player          │  │
│  │  (Record)   │  │ (Messages) │  │  (Playback)            │  │
│  └─────┬──────┘  └──────▲─────┘  └──────────▲────────────┘  │
│        │                │                    │               │
└────────┼────────────────┼────────────────────┼───────────────┘
         │ POST /api/     │ JSON               │ GET /static/
         │ process-voice  │ Response           │ assets/*.mp3
         ▼                │                    │
┌────────────────────────────────────────────────────────────────┐
│                      🐍 Backend (Flask)                        │
│                                                                │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐   │
│  │  🎤 Whisper     │──▶│  🧠 ChatGPT    │──▶│  🔊 gTTS       │   │
│  │  (Speech→Text) │  │  (Text→Text)   │  │  (Text→Speech) │   │
│  └────────────────┘  └────────────────┘  └────────────────┘   │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

> 📄 Documentação completa da arquitetura em [`docs/architecture.md`](docs/architecture.md)

---

## 🚀 Instalação

### Pré-requisitos

- Python 3.9 ou superior
- Chave de API da OpenAI ([obter aqui](https://platform.openai.com/api-keys))
- `ffmpeg` instalado no sistema (necessário para o Whisper)

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/voice-assistant-chatgpt.git
cd voice-assistant-chatgpt
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure a API Key

```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite o .env e insira sua chave
nano .env
```

```env
OPENAI_API_KEY=sk-sua-chave-aqui
```

### 5. Execute o projeto

```bash
python app.py
```

Acesse: **http://localhost:5000** 🎉

---

## 📸 Screenshots

### Tela Inicial
> Interface dark com glassmorphism, badges das tecnologias utilizadas e instruções de uso.

### Conversa por Voz
> Mensagens do usuário (transcritas pelo Whisper) e respostas do ChatGPT, com player de áudio integrado em cada resposta.

### Gravando
> Visualizador de onda em tempo real durante a gravação, com botão pulsante indicando captura de áudio.

---

## 🔧 Configuração Avançada

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `OPENAI_API_KEY` | — | Sua chave da API OpenAI (**obrigatório**) |
| `CHAT_MODEL` | `gpt-3.5-turbo` | Modelo do ChatGPT (`gpt-4`, `gpt-4o`, etc.) |
| `WHISPER_MODEL` | `base` | Modelo Whisper (`tiny`, `base`, `small`, `medium`, `large`) |
| `DEFAULT_LANGUAGE` | `pt` | Idioma padrão para TTS |
| `FLASK_PORT` | `5000` | Porta do servidor |

### Modelos Whisper

| Modelo | Tamanho | Velocidade | Precisão |
|--------|---------|------------|----------|
| `tiny` | 39 MB | ⚡⚡⚡ | ★★☆ |
| `base` | 74 MB | ⚡⚡ | ★★★ |
| `small` | 244 MB | ⚡ | ★★★★ |
| `medium` | 769 MB | 🐢 | ★★★★★ |
| `large` | 1550 MB | 🐌 | ★★★★★ |

---

## 📁 Estrutura do Projeto

```
voice-assistant-chatgpt/
├── app.py                  # 🐍 Servidor Flask principal
├── requirements.txt        # 📦 Dependências Python
├── .env.example            # ⚙️ Exemplo de configuração
├── .gitignore              # 🚫 Arquivos ignorados pelo Git
│
├── modules/                # 🧩 Módulos de processamento
│   ├── __init__.py
│   ├── speech_to_text.py   # 🎤 Whisper (STT)
│   ├── chat_engine.py      # 🧠 ChatGPT (NLP)
│   └── text_to_speech.py   # 🔊 gTTS (TTS)
│
├── templates/              # 🎨 Templates HTML
│   └── index.html          # Página principal
│
├── static/                 # 📂 Arquivos estáticos
│   ├── css/
│   │   └── style.css       # 🎨 Estilos (Dark Glassmorphism)
│   ├── js/
│   │   └── main.js         # ⚡ JavaScript do frontend
│   └── assets/             # 🔊 Áudios gerados (temp)
│
└── docs/                   # 📖 Documentação
    └── architecture.md     # Diagrama de arquitetura
```

---

## 🛠️ Tecnologias Utilizadas

<div align="center">

| Tecnologia | Versão | Uso |
|:----------:|:------:|:---:|
| ![Python](https://img.shields.io/badge/Python-3.9+-yellow?logo=python&logoColor=white) | 3.9+ | Linguagem principal |
| ![Whisper](https://img.shields.io/badge/Whisper-OpenAI-blue?logo=openai&logoColor=white) | latest | Speech-to-Text |
| ![ChatGPT](https://img.shields.io/badge/ChatGPT-API-green?logo=openai&logoColor=white) | gpt-3.5-turbo | Processamento de linguagem |
| ![gTTS](https://img.shields.io/badge/gTTS-Google-red?logo=google&logoColor=white) | 2.5.4 | Text-to-Speech |
| ![Flask](https://img.shields.io/badge/Flask-3.1-black?logo=flask&logoColor=white) | 3.1.0 | Framework web |

</div>

---

## 🌟 Melhorias Implementadas

Em relação ao projeto base do desafio DIO, as seguintes melhorias foram aplicadas:

- [x] ✨ **Interface Web completa** — ao invés de notebook, uma aplicação profissional
- [x] 🎨 **Design Premium** — Dark Glassmorphism com animações e micro-interações
- [x] 💬 **Histórico de Conversa** — mantém contexto entre múltiplas falas
- [x] 🌍 **Suporte Multilíngue** — 9 idiomas + detecção automática
- [x] 📊 **Visualização de Áudio** — waveform em tempo real durante gravação
- [x] 🔊 **Player por Mensagem** — cada resposta tem seu próprio player de áudio
- [x] ⌨️ **Atalho de Teclado** — Espaço para gravar rapidamente
- [x] 🛡️ **Tratamento de Erros** — feedback visual para cada tipo de erro
- [x] 🎭 **Persona Configurável** — assistente com personalidade (Aria)
- [x] 📱 **Design Responsivo** — funciona em desktop e mobile
- [x] 🧹 **Limpeza Automática** — gerenciamento de arquivos temporários
- [x] 📖 **Documentação Profissional** — README completo com diagramas

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. Faça um fork do projeto
2. Crie uma branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'feat: adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 🙏 Agradecimentos

- [Digital Innovation One (DIO)](https://www.dio.me/) — pelo desafio e plataforma
- [OpenAI](https://openai.com) — pelos modelos Whisper e ChatGPT
- [Google](https://cloud.google.com/text-to-speech) — pela biblioteca gTTS

---

<div align="center">

**Feito com 💜 para o Desafio DIO**

⭐ Se este projeto te ajudou, deixe uma estrela!

</div>

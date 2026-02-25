/**
 * 🎙️ Voice Assistant ChatGPT - Frontend
 * =======================================
 * Gerencia gravação de áudio, comunicação com API,
 * exibição de mensagens e reprodução de respostas.
 */

// ─── Estado Global ──────────────────────────────────────────
const state = {
    isRecording: false,
    isProcessing: false,
    mediaRecorder: null,
    audioChunks: [],
    audioContext: null,
    analyser: null,
    animationFrame: null,
    currentAudio: null,
    currentPlayingWaveform: null,
};

// ─── Elementos DOM ──────────────────────────────────────────
const DOM = {
    chatArea: document.getElementById('chat-area'),
    chatWelcome: document.getElementById('chat-welcome'),
    micButton: document.getElementById('mic-button'),
    voiceStatus: document.getElementById('voice-status'),
    langSelect: document.getElementById('lang-select'),
    btnClear: document.getElementById('btn-clear'),
    visualizer: document.getElementById('visualizer'),
    toast: document.getElementById('toast'),
};

// ─── Inicialização ──────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    createVisualizerBars();
    checkBrowserSupport();
});

function setupEventListeners() {
    DOM.micButton.addEventListener('click', toggleRecording);
    DOM.btnClear.addEventListener('click', clearConversation);

    // Atalho de teclado (Espaço para gravar)
    document.addEventListener('keydown', (e) => {
        if (e.code === 'Space' && !e.target.closest('select, input, textarea')) {
            e.preventDefault();
            toggleRecording();
        }
    });
}

function checkBrowserSupport() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        showToast('Seu navegador não suporta gravação de áudio. Use Chrome ou Firefox.', 'error');
        DOM.micButton.disabled = true;
    }
}

// ─── Visualizador de Áudio ──────────────────────────────────
function createVisualizerBars() {
    const barCount = 48;
    DOM.visualizer.innerHTML = '';
    for (let i = 0; i < barCount; i++) {
        const bar = document.createElement('div');
        bar.className = 'visualizer-bar';
        DOM.visualizer.appendChild(bar);
    }
}

function startVisualizer(stream) {
    state.audioContext = new (window.AudioContext || window.webkitAudioContext)();
    state.analyser = state.audioContext.createAnalyser();
    const source = state.audioContext.createMediaStreamSource(stream);
    source.connect(state.analyser);

    state.analyser.fftSize = 128;
    const bufferLength = state.analyser.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);
    const bars = DOM.visualizer.querySelectorAll('.visualizer-bar');

    DOM.visualizer.classList.add('active');

    function animate() {
        state.analyser.getByteFrequencyData(dataArray);

        bars.forEach((bar, i) => {
            const value = dataArray[i % bufferLength] || 0;
            const height = Math.max(4, (value / 255) * 56);
            bar.style.height = `${height}px`;
        });

        state.animationFrame = requestAnimationFrame(animate);
    }

    animate();
}

function stopVisualizer() {
    if (state.animationFrame) {
        cancelAnimationFrame(state.animationFrame);
        state.animationFrame = null;
    }

    DOM.visualizer.classList.remove('active');

    const bars = DOM.visualizer.querySelectorAll('.visualizer-bar');
    bars.forEach((bar) => {
        bar.style.height = '8px';
    });

    if (state.audioContext && state.audioContext.state !== 'closed') {
        state.audioContext.close();
        state.audioContext = null;
    }
}

// ─── Gravação de Áudio ──────────────────────────────────────
async function toggleRecording() {
    if (state.isProcessing) return;

    if (state.isRecording) {
        stopRecording();
    } else {
        await startRecording();
    }
}

async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            audio: {
                echoCancellation: true,
                noiseSuppression: true,
                sampleRate: 44100,
            },
        });

        state.audioChunks = [];

        // Tentar usar webm; fallback para ogg se não suportado
        let mimeType = 'audio/webm;codecs=opus';
        if (!MediaRecorder.isTypeSupported(mimeType)) {
            mimeType = 'audio/ogg;codecs=opus';
            if (!MediaRecorder.isTypeSupported(mimeType)) {
                mimeType = ''; // Usar padrão do browser
            }
        }

        const options = mimeType ? { mimeType } : {};
        state.mediaRecorder = new MediaRecorder(stream, options);

        state.mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                state.audioChunks.push(event.data);
            }
        };

        state.mediaRecorder.onstop = () => {
            const audioBlob = new Blob(state.audioChunks, { type: mimeType || 'audio/webm' });
            stream.getTracks().forEach((track) => track.stop());
            processAudio(audioBlob);
        };

        state.mediaRecorder.start(100); // Coleta a cada 100ms
        state.isRecording = true;

        // UI: modo gravação
        DOM.micButton.classList.add('recording');
        DOM.voiceStatus.textContent = '🔴 Gravando... clique para parar';
        DOM.voiceStatus.className = 'voice-status recording';

        startVisualizer(stream);

    } catch (err) {
        console.error('Erro ao acessar microfone:', err);
        if (err.name === 'NotAllowedError') {
            showToast('Permissão do microfone negada. Habilite nas configurações do navegador.', 'error');
        } else {
            showToast('Erro ao acessar o microfone: ' + err.message, 'error');
        }
    }
}

function stopRecording() {
    if (state.mediaRecorder && state.mediaRecorder.state !== 'inactive') {
        state.mediaRecorder.stop();
    }

    state.isRecording = false;
    stopVisualizer();

    DOM.micButton.classList.remove('recording');
    DOM.micButton.classList.add('processing');
    DOM.voiceStatus.textContent = '⏳ Processando sua mensagem...';
    DOM.voiceStatus.className = 'voice-status processing';
}

// ─── Processamento de Áudio ──────────────────────────────────
async function processAudio(audioBlob) {
    state.isProcessing = true;

    // Esconder welcome se visível
    if (DOM.chatWelcome) {
        DOM.chatWelcome.classList.add('hidden');
    }

    // Mostrar indicador de processamento
    const processingId = showProcessingSteps();

    try {
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');
        formData.append('language', DOM.langSelect.value);

        const response = await fetch('/api/process-voice', {
            method: 'POST',
            body: formData,
        });

        const data = await response.json();

        // Remover indicadores de processamento
        removeProcessingSteps(processingId);

        if (data.success) {
            // Adicionar mensagem do usuário
            addMessage('user', data.transcription, {
                language: data.language_name,
                time: formatTime(data.timestamp),
            });

            // Adicionar resposta do assistente
            addMessage('assistant', data.response, {
                language: data.language_name,
                time: formatTime(data.timestamp),
                audioUrl: data.audio_url,
                tokens: data.tokens_used,
            });

            // Tocar áudio da resposta automaticamente
            playAudioResponse(data.audio_url);

        } else {
            showToast(`Erro: ${data.error}`, 'error');
        }

    } catch (err) {
        console.error('Erro ao processar áudio:', err);
        removeProcessingSteps(processingId);
        showToast('Erro de conexão com o servidor. Verifique se está rodando.', 'error');
    }

    // Reset UI
    state.isProcessing = false;
    DOM.micButton.classList.remove('processing');
    DOM.voiceStatus.textContent = 'Pressione o microfone ou Espaço para falar';
    DOM.voiceStatus.className = 'voice-status';
}

// ─── Mensagens do Chat ───────────────────────────────────────
function addMessage(role, text, meta = {}) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const avatarSVG = role === 'user'
        ? '<svg viewBox="0 0 24 24"><path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/></svg>'
        : '<svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/></svg>';

    // Construir waveform mini para áudio
    let audioHTML = '';
    if (meta.audioUrl) {
        const bars = Array(12).fill(0).map(() => '<div class="bar"></div>').join('');
        audioHTML = `
            <div class="message-audio">
                <button class="btn-play-msg" onclick="toggleMessageAudio(this, '${meta.audioUrl}')" aria-label="Reproduzir resposta">
                    <svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
                </button>
                <div class="audio-waveform-mini" data-audio-url="${meta.audioUrl}">
                    ${bars}
                </div>
            </div>
        `;
    }

    // Meta info
    let metaHTML = '<div class="message-meta">';
    if (meta.time) metaHTML += `<span class="message-time">${meta.time}</span>`;
    if (meta.language) metaHTML += `<span class="message-lang">${meta.language}</span>`;
    if (meta.tokens) metaHTML += `<span class="message-time">${meta.tokens} tokens</span>`;
    metaHTML += '</div>';

    messageDiv.innerHTML = `
        <div class="message-avatar">${avatarSVG}</div>
        <div class="message-content">
            <div class="message-bubble">${escapeHtml(text)}</div>
            ${audioHTML}
            ${metaHTML}
        </div>
    `;

    DOM.chatArea.appendChild(messageDiv);
    scrollToBottom();
}

function showProcessingSteps() {
    const id = 'proc-' + Date.now();

    const steps = [
        { label: '🎤 Transcrevendo com Whisper...', delay: 0 },
        { label: '🧠 Processando com ChatGPT...', delay: 800 },
        { label: '🔊 Gerando áudio com gTTS...', delay: 1600 },
    ];

    const container = document.createElement('div');
    container.id = id;
    container.className = 'processing-steps-container';

    steps.forEach((step, i) => {
        setTimeout(() => {
            const stepDiv = document.createElement('div');
            stepDiv.className = 'processing-step';
            stepDiv.innerHTML = `<div class="step-spinner"></div><span>${step.label}</span>`;
            container.appendChild(stepDiv);
            scrollToBottom();
        }, step.delay);
    });

    DOM.chatArea.appendChild(container);
    scrollToBottom();

    return id;
}

function removeProcessingSteps(id) {
    const container = document.getElementById(id);
    if (container) {
        container.remove();
    }
}

// ─── Reprodução de Áudio ─────────────────────────────────────
function playAudioResponse(url) {
    // Parar áudio anterior
    if (state.currentAudio) {
        state.currentAudio.pause();
        state.currentAudio = null;
    }

    const audio = new Audio(url);
    state.currentAudio = audio;

    audio.play().catch((err) => {
        console.warn('Auto-play bloqueado:', err);
        showToast('Clique no ▶ para ouvir a resposta', 'info');
    });
}

function toggleMessageAudio(button, url) {
    const waveform = button.parentElement.querySelector('.audio-waveform-mini');

    // Se já temos um áudio tocando e é o mesmo
    if (state.currentAudio && state.currentAudio.src.includes(url.split('/').pop())) {
        if (state.currentAudio.paused) {
            state.currentAudio.play();
            waveform.classList.add('playing');
            button.innerHTML = '<svg viewBox="0 0 24 24"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg>';
        } else {
            state.currentAudio.pause();
            waveform.classList.remove('playing');
            button.innerHTML = '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>';
        }
        return;
    }

    // Parar áudio anterior
    if (state.currentAudio) {
        state.currentAudio.pause();
        if (state.currentPlayingWaveform) {
            state.currentPlayingWaveform.classList.remove('playing');
        }
    }

    // Restaurar botões anteriores
    document.querySelectorAll('.btn-play-msg').forEach((btn) => {
        btn.innerHTML = '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>';
    });
    document.querySelectorAll('.audio-waveform-mini').forEach((wf) => {
        wf.classList.remove('playing');
    });

    const audio = new Audio(url);
    state.currentAudio = audio;
    state.currentPlayingWaveform = waveform;

    waveform.classList.add('playing');
    button.innerHTML = '<svg viewBox="0 0 24 24"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg>';

    audio.addEventListener('ended', () => {
        waveform.classList.remove('playing');
        button.innerHTML = '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>';
        state.currentAudio = null;
        state.currentPlayingWaveform = null;
    });

    audio.play().catch((err) => {
        console.error('Erro ao tocar áudio:', err);
        showToast('Erro ao reproduzir áudio', 'error');
    });
}

// ─── Limpar Conversa ─────────────────────────────────────────
async function clearConversation() {
    try {
        await fetch('/api/clear-history', { method: 'POST' });

        // Limpar UI
        DOM.chatArea.innerHTML = '';

        // Recriar welcome
        const welcome = document.createElement('div');
        welcome.id = 'chat-welcome';
        welcome.className = 'chat-welcome';
        welcome.innerHTML = `
            <div class="welcome-icon">
                <svg viewBox="0 0 24 24">
                    <path d="M12 14c1.66 0 2.99-1.34 2.99-3L15 5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.3-3c0 3-2.54 5.1-5.3 5.1S6.7 14 6.7 11H5c0 3.41 2.72 6.23 6 6.72V21h2v-3.28c3.28-.48 6-3.3 6-6.72h-1.7z"/>
                </svg>
            </div>
            <h2 class="welcome-title">Olá! Eu sou a Aria 👋</h2>
            <p class="welcome-desc">
                Sua assistente de voz inteligente. Pressione o microfone
                ou a tecla <kbd>Espaço</kbd> para começar a conversar.
            </p>
            <div class="welcome-hints">
                <span class="hint-chip">💬 "Qual a capital do Brasil?"</span>
                <span class="hint-chip">🌍 "Hello, how are you?"</span>
                <span class="hint-chip">📊 "Explique o que é BI"</span>
            </div>
        `;
        DOM.chatArea.appendChild(welcome);
        DOM.chatWelcome = welcome;

        showToast('Conversa limpa!', 'success');

    } catch (err) {
        showToast('Erro ao limpar conversa', 'error');
    }
}

// ─── Utilitários ─────────────────────────────────────────────
function scrollToBottom() {
    requestAnimationFrame(() => {
        DOM.chatArea.scrollTop = DOM.chatArea.scrollHeight;
    });
}

function formatTime(isoString) {
    if (!isoString) {
        return new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
    }
    return new Date(isoString).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showToast(message, type = 'info') {
    DOM.toast.textContent = message;
    DOM.toast.className = `toast ${type} show`;

    clearTimeout(DOM.toast._timeout);
    DOM.toast._timeout = setTimeout(() => {
        DOM.toast.classList.remove('show');
    }, 4000);
}

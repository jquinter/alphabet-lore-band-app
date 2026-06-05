// app.js - Alphabet Lore IPA Band Core Logic
// Chilean Spanish persona + Multi-language support (i18n)

const LOOP_DURATION = 6.434649; // Detected loop length in seconds
let audioCtx = null;
let masterGainNode = null;
let analyserNode = null;
let characterData = [];
let audioBuffers = {};
let activeSources = {};
let activeGains = {};
let masterStartTime = null;
let isMuted = false;
let globalVolume = 0.8;

// Recording variables
let isRecording = false;
let recordingStartTime = null;
let recordedEvents = [];
let isPlayingRecording = false;
let playbackTimeouts = [];

// Multilingual Translations Dictionary
const TRANSLATIONS = {
    es: {
        subtitle: "¡Acomoda tu ritmo y crea tu mezcla bacán! 🇨🇱✨",
        btnStop: "Parar Todo",
        btnStopTitle: "Detener todos los sonidos",
        btnRandom: "Mezcla Loca",
        btnRandomTitle: "Activa personajes al azar",
        btnRecord: "Grabar",
        btnRecordTitle: "Graba tus clics en tiempo real",
        btnRecordActive: "Parar",
        btnPlayRecord: "Tocar Grabación",
        btnPlayRecordTitle: "Toca tu mezcla grabada",
        recordingBadge: "GRABANDO",
        playbackBadge: "REPRODUCIENDO GRABACIÓN",
        loadingText: "Cargando los sonidos po, espérate un cachito...",
        visualizerTitle: "Visualizador de Ritmo",
        footerCredits: "Hecho para jugar y aprender • Toca las letras para encender/apagar",
        muteTitle: "Silenciar",
        volumeTitle: "Volumen general",
        loadingProgress: "cargado",
        langSelectTitle: "Seleccionar idioma"
    },
    en: {
        subtitle: "Find your rhythm and make your awesome mix! 🎶✨",
        btnStop: "Stop All",
        btnStopTitle: "Stop all sounds",
        btnRandom: "Random Mix",
        btnRandomTitle: "Activate random characters",
        btnRecord: "Record",
        btnRecordTitle: "Record your clicks in real time",
        btnRecordActive: "Stop",
        btnPlayRecord: "Play Mix",
        btnPlayRecordTitle: "Play your recorded mix",
        recordingBadge: "RECORDING",
        playbackBadge: "PLAYING MIX",
        loadingText: "Loading sounds, wait a second...",
        visualizerTitle: "Rhythm Visualizer",
        footerCredits: "Made for playing and learning • Tap letters to toggle on/off",
        muteTitle: "Mute / Unmute",
        volumeTitle: "Master volume",
        loadingProgress: "loaded",
        langSelectTitle: "Select language"
    },
    pt: {
        subtitle: "Encontre seu ritmo e crie sua própria mistura legal! 🇧🇷✨",
        btnStop: "Parar Tudo",
        btnStopTitle: "Parar todos os sons",
        btnRandom: "Mistura Louca",
        btnRandomTitle: "Ativar personagens aleatórios",
        btnRecord: "Gravar",
        btnRecordTitle: "Grave seus cliques em tempo real",
        btnRecordActive: "Parar",
        btnPlayRecord: "Tocar Gravação",
        btnPlayRecordTitle: "Tocar sua gravação",
        recordingBadge: "GRAVANDO",
        playbackBadge: "REPRODUZINDO GRAVAÇÃO",
        loadingText: "Carregando sons, espere um momento...",
        visualizerTitle: "Visualizador de Ritmo",
        footerCredits: "Feito para brincar e aprender • Toque nas letras para ligar/desligar",
        muteTitle: "Silenciar / Ativar som",
        volumeTitle: "Volume geral",
        loadingProgress: "carregado",
        langSelectTitle: "Selecionar idioma"
    },
    fr: {
        subtitle: "Trouve ton rythme et crée ton super mix ! 🇫🇷✨",
        btnStop: "Tout Arrêter",
        btnStopTitle: "Arrêter tous les sons",
        btnRandom: "Mix Aléatoire",
        btnRandomTitle: "Activer des personnages au hasard",
        btnRecord: "Enregistrer",
        btnRecordTitle: "Enregistrer tes clics en temps réel",
        btnRecordActive: "Arrêter",
        btnPlayRecord: "Jouer le Mix",
        btnPlayRecordTitle: "Jouer ton mix enregistré",
        recordingBadge: "ENREGISTREMENT",
        playbackBadge: "LECTURE DU MIX",
        loadingText: "Chargement des sons, attends un instant...",
        visualizerTitle: "Visualiseur de Rythme",
        footerCredits: "Fait pour jouer et apprendre • Appuie sur les lettres pour activer/désactiver",
        muteTitle: "Sourdine / Activer le son",
        volumeTitle: "Volume général",
        loadingProgress: "chargé",
        langSelectTitle: "Choisir la langue"
    }
};

let currentLang = localStorage.getItem('ipa_band_lang') || 'es';

// Apply translations dynamically to DOM
function applyTranslations() {
    const t = TRANSLATIONS[currentLang];
    
    document.querySelector('.main-header .subtitle').innerText = t.subtitle;
    
    // Stop Button
    const btnStop = document.getElementById('btn-stop');
    btnStop.title = t.btnStopTitle;
    btnStop.querySelector('span').innerText = t.btnStop;
    
    // Random Button
    const btnRandom = document.getElementById('btn-random');
    btnRandom.title = t.btnRandomTitle;
    btnRandom.querySelector('span').innerText = t.btnRandom;
    
    // Record Button
    const btnRecord = document.getElementById('btn-record');
    btnRecord.title = t.btnRecordTitle;
    if (isRecording) {
        btnRecord.querySelector('span').innerText = t.btnRecordActive;
    } else {
        btnRecord.querySelector('span').innerText = t.btnRecord;
    }
    
    // Play recording Button
    const btnPlayRecord = document.getElementById('btn-play-record');
    btnPlayRecord.title = t.btnPlayRecordTitle;
    btnPlayRecord.querySelector('span').innerText = t.btnPlayRecord;
    
    // Badges
    document.getElementById('recording-status').innerHTML = `<span class="rec-dot"></span> ${t.recordingBadge}`;
    document.getElementById('playback-status').innerHTML = `<i class="fa-solid fa-play"></i> ${t.playbackBadge}`;
    
    // Loading overlay
    document.querySelector('#loading-overlay h2').innerText = t.loadingText;
    
    // Visualizer header and credits
    document.querySelector('.main-footer .footer-info h3').innerText = t.visualizerTitle;
    document.querySelector('.main-footer .footer-credits p').innerText = t.footerCredits;
    
    // Accessibility / Select titles
    document.getElementById('btn-mute').title = t.muteTitle;
    document.getElementById('volume-slider').title = t.volumeTitle;
    document.getElementById('language-select').title = t.langSelectTitle;
    
    // Update progress text if loading is still visible
    updateLoadingProgressText(0);
}

function updateLoadingProgressText(loadedCount) {
    const total = characterData.length;
    const progressEl = document.getElementById('loading-progress');
    if (progressEl && total > 0) {
        const pct = Math.round((loadedCount / total) * 100);
        const t = TRANSLATIONS[currentLang];
        progressEl.innerText = `${pct}% ${t.loadingProgress} (${loadedCount}/${total})`;
    }
}

// Initialize Web Audio API
function initAudio() {
    if (audioCtx) return;
    
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    audioCtx = new AudioContextClass();
    
    masterGainNode = audioCtx.createGain();
    masterGainNode.gain.setValueAtTime(globalVolume, audioCtx.currentTime);
    
    analyserNode = audioCtx.createAnalyser();
    analyserNode.fftSize = 256;
    
    masterGainNode.connect(analyserNode);
    analyserNode.connect(audioCtx.destination);
    
    console.log("AudioContext initialized po!");
}

// Fetch character metadata and load audio buffers
async function loadApp() {
    try {
        // Set language selector value first
        document.getElementById('language-select').value = currentLang;
        
        const response = await fetch('assets/optimal_solos.json');
        characterData = await response.json();
        
        // Render grid and translate strings before starting
        renderGrid();
        applyTranslations();
        
        // Preload all audio assets in parallel
        await preloadAudioAssets();
        
        // Hide loading overlay
        document.getElementById('loading-overlay').classList.add('hidden');
        
        // Initialize Visualizer loop
        startVisualizer();
        
        // Setup event listeners
        setupControls();
        
    } catch (error) {
        console.error("Chuta, falló la carga po:", error);
        const progressEl = document.getElementById('loading-progress');
        if (progressEl) {
            progressEl.innerText = "Error. Reload page.";
        }
    }
}

// Render grid based on rows and columns in the data
function renderGrid() {
    const gridContainer = document.getElementById('character-grid');
    gridContainer.innerHTML = '';
    
    const rows = {};
    characterData.forEach(c => {
        if (!rows[c.row]) rows[c.row] = [];
        rows[c.row].push(c);
    });
    
    Object.keys(rows).sort((a,b)=>a-b).forEach(rowNum => {
        const rowDiv = document.createElement('div');
        rowDiv.className = 'grid-row';
        rowDiv.dataset.row = rowNum;
        
        rows[rowNum].forEach(c => {
            const card = document.createElement('div');
            card.className = 'char-card';
            card.dataset.id = c.id;
            card.title = `Fila ${c.row}, Col ${c.col}`;
            
            const img = document.createElement('img');
            img.src = `assets/images/static_${c.id}.png`;
            img.alt = `Letra ${c.id}`;
            card.appendChild(img);
            
            const barsContainer = document.createElement('div');
            barsContainer.className = 'playing-bars';
            for (let i = 0; i < 3; i++) {
                const bar = document.createElement('span');
                bar.className = 'bar';
                barsContainer.appendChild(bar);
            }
            card.appendChild(barsContainer);
            
            card.addEventListener('click', () => {
                toggleCharacter(c.id);
            });
            
            rowDiv.appendChild(card);
        });
        
        gridContainer.appendChild(rowDiv);
    });
}

// Preload audio buffers for all characters
async function preloadAudioAssets() {
    const total = characterData.length;
    let loadedCount = 0;
    
    updateLoadingProgressText(0);
    
    const promises = characterData.map(async (c) => {
        const url = `assets/audio/sound_${c.id}.mp3`;
        try {
            const response = await fetch(url);
            const arrayBuffer = await response.arrayBuffer();
            
            const tempCtx = new (window.AudioContext || window.webkitAudioContext)();
            const audioBuffer = await tempCtx.decodeAudioData(arrayBuffer);
            audioBuffers[c.id] = audioBuffer;
            tempCtx.close();
            
            loadedCount++;
            updateLoadingProgressText(loadedCount);
        } catch (err) {
            console.error(`Error loading audio of character ${c.id}:`, err);
        }
    });
    
    await Promise.all(promises);
}

// Toggle a character on/off
function toggleCharacter(id, bypassRecording = false) {
    initAudio();
    if (audioCtx.state === 'suspended') {
        audioCtx.resume();
    }
    
    const card = document.querySelector(`.char-card[data-id="${id}"]`);
    const img = card.querySelector('img');
    const isActive = card.classList.contains('active');
    
    if (isActive) {
        stopCharacterAudio(id);
        card.classList.remove('active');
        img.src = `assets/images/static_${id}.png`;
        
        if (isRecording && !bypassRecording) {
            recordEvent(id, 'off');
        }
    } else {
        card.classList.add('active');
        img.src = `assets/images/anim_${id}.webp`;
        playCharacterAudio(id);
        
        if (isRecording && !bypassRecording) {
            recordEvent(id, 'on');
        }
    }
}

// Play looping audio for character in sync
function playCharacterAudio(id) {
    if (activeSources[id]) {
        stopCharacterAudio(id);
    }
    
    const buffer = audioBuffers[id];
    if (!buffer) return;
    
    const source = audioCtx.createBufferSource();
    source.buffer = buffer;
    source.loop = true;
    
    const gainNode = audioCtx.createGain();
    gainNode.gain.setValueAtTime(0.01, audioCtx.currentTime);
    
    source.connect(gainNode);
    gainNode.connect(masterGainNode);
    
    let startOffset = 0;
    if (masterStartTime === null) {
        masterStartTime = audioCtx.currentTime;
    } else {
        const elapsed = audioCtx.currentTime - masterStartTime;
        startOffset = elapsed % LOOP_DURATION;
    }
    
    source.start(0, startOffset);
    gainNode.gain.exponentialRampToValueAtTime(1.0, audioCtx.currentTime + 0.05);
    
    activeSources[id] = source;
    activeGains[id] = gainNode;
}

// Stop character audio loop smoothly
function stopCharacterAudio(id) {
    const source = activeSources[id];
    const gainNode = activeGains[id];
    
    if (source && gainNode) {
        try {
            gainNode.gain.setValueAtTime(gainNode.gain.value, audioCtx.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + 0.08);
            source.stop(audioCtx.currentTime + 0.1);
        } catch (e) {
            // Already stopped
        }
    }
    
    delete activeSources[id];
    delete activeGains[id];
    
    if (Object.keys(activeSources).length === 0) {
        masterStartTime = null;
    }
}

// Controls Setup
function setupControls() {
    // 1. Stop All
    document.getElementById('btn-stop').addEventListener('click', stopAll);
    
    // 2. Random Mix
    document.getElementById('btn-random').addEventListener('click', playRandomMix);
    
    // 3. Record Session
    document.getElementById('btn-record').addEventListener('click', toggleRecording);
    
    // 4. Play Recorded Session
    document.getElementById('btn-play-record').addEventListener('click', playRecording);
    
    // 5. Language selector
    const langSelect = document.getElementById('language-select');
    langSelect.addEventListener('change', (e) => {
        currentLang = e.target.value;
        localStorage.setItem('ipa_band_lang', currentLang);
        applyTranslations();
        console.log(`Idioma cambiado a: ${currentLang}`);
    });
    
    // 6. Volume Slider
    const volumeSlider = document.getElementById('volume-slider');
    volumeSlider.addEventListener('input', (e) => {
        globalVolume = parseFloat(e.target.value);
        if (masterGainNode && !isMuted) {
            masterGainNode.gain.setValueAtTime(globalVolume, audioCtx.currentTime);
        }
        updateMuteIcon();
    });
    
    // 7. Mute Button
    document.getElementById('btn-mute').addEventListener('click', () => {
        isMuted = !isMuted;
        if (masterGainNode) {
            masterGainNode.gain.setValueAtTime(isMuted ? 0 : globalVolume, audioCtx.currentTime);
        }
        updateMuteIcon();
    });
}

function updateMuteIcon() {
    const muteIcon = document.getElementById('mute-icon');
    if (isMuted || globalVolume === 0) {
        muteIcon.className = 'fa-solid fa-volume-xmark';
        muteIcon.style.color = 'var(--color-accent-pink)';
    } else if (globalVolume < 0.4) {
        muteIcon.className = 'fa-solid fa-volume-low';
        muteIcon.style.color = 'var(--text-secondary)';
    } else {
        muteIcon.className = 'fa-solid fa-volume-high';
        muteIcon.style.color = 'var(--color-accent-blue)';
    }
}

// Stop all loops
function stopAll() {
    if (isPlayingRecording) {
        stopPlayback();
    }
    
    const activeCards = document.querySelectorAll('.char-card.active');
    activeCards.forEach(card => {
        const id = card.dataset.id;
        const img = card.querySelector('img');
        card.classList.remove('active');
        img.src = `assets/images/static_${id}.png`;
        stopCharacterAudio(id);
    });
    
    masterStartTime = null;
    console.log("¡Todo apagado po!");
}

// Play random mix
function playRandomMix() {
    stopAll();
    
    const totalChars = characterData.length;
    const numToSelect = Math.floor(Math.random() * 3) + 5; // 5 to 7
    const selectedIds = new Set();
    
    while (selectedIds.size < numToSelect) {
        const randIndex = Math.floor(Math.random() * totalChars);
        selectedIds.add(characterData[randIndex].id);
    }
    
    console.log("Mezcla loca po: ", Array.from(selectedIds));
    
    selectedIds.forEach(id => {
        toggleCharacter(id);
    });
}

// RECORDING ACTIONS
function toggleRecording() {
    initAudio();
    const btnRecord = document.getElementById('btn-record');
    const recBadge = document.getElementById('recording-status');
    const t = TRANSLATIONS[currentLang];
    
    if (!isRecording) {
        stopAll();
        isRecording = true;
        recordedEvents = [];
        recordingStartTime = audioCtx.currentTime;
        
        btnRecord.innerHTML = `<i class="fa-solid fa-stop"></i> <span>${t.btnRecordActive}</span>`;
        btnRecord.classList.add('recording');
        recBadge.classList.remove('hidden');
        
        document.getElementById('btn-play-record').disabled = true;
        console.log("Grabación iniciada po!");
    } else {
        isRecording = false;
        btnRecord.innerHTML = `<i class="fa-solid fa-circle"></i> <span>${t.btnRecord}</span>`;
        btnRecord.classList.remove('recording');
        recBadge.classList.add('hidden');
        
        if (recordedEvents.length > 0) {
            document.getElementById('btn-play-record').disabled = false;
            console.log("Grabación finalizada po!", recordedEvents);
        }
    }
}

function recordEvent(id, type) {
    const elapsed = audioCtx.currentTime - recordingStartTime;
    recordedEvents.push({
        time: elapsed,
        id: id,
        type: type
    });
}

function playRecording() {
    if (recordedEvents.length === 0) return;
    
    stopAll();
    isPlayingRecording = true;
    document.getElementById('playback-status').classList.remove('hidden');
    document.getElementById('btn-play-record').disabled = true;
    
    recordedEvents.forEach(event => {
        const timeout = setTimeout(() => {
            const card = document.querySelector(`.char-card[data-id="${event.id}"]`);
            const isActive = card.classList.contains('active');
            
            if (event.type === 'on' && !isActive) {
                toggleCharacter(event.id, true);
            } else if (event.type === 'off' && isActive) {
                toggleCharacter(event.id, true);
            }
        }, event.time * 1000);
        
        playbackTimeouts.push(timeout);
    });
    
    const lastEventTime = recordedEvents[recordedEvents.length - 1].time;
    const endTimeout = setTimeout(() => {
        stopPlayback();
    }, (lastEventTime + 2.0) * 1000);
    
    playbackTimeouts.push(endTimeout);
}

function stopPlayback() {
    playbackTimeouts.forEach(clearTimeout);
    playbackTimeouts = [];
    isPlayingRecording = false;
    document.getElementById('playback-status').classList.add('hidden');
    document.getElementById('btn-play-record').disabled = false;
}

// CANVAS VISUALIZER (Refined colors for Light Mode)
function startVisualizer() {
    const canvas = document.getElementById('visualizer-canvas');
    const ctx = canvas.getContext('2d');
    
    function resizeCanvas() {
        canvas.width = canvas.parentElement.clientWidth;
        canvas.height = canvas.parentElement.clientHeight;
    }
    window.addEventListener('resize', resizeCanvas);
    resizeCanvas();
    
    const bufferLength = analyserNode ? analyserNode.frequencyBinCount : 128;
    const dataArray = new Uint8Array(bufferLength);
    
    function draw() {
        requestAnimationFrame(draw);
        
        const width = canvas.width;
        const height = canvas.height;
        
        ctx.clearRect(0, 0, width, height);
        
        if (analyserNode && Object.keys(activeSources).length > 0) {
            analyserNode.getByteFrequencyData(dataArray);
            
            const barWidth = (width / bufferLength) * 2.5;
            let x = 0;
            
            for (let i = 0; i < bufferLength; i++) {
                const percent = dataArray[i] / 255;
                const barHeight = percent * height * 0.9;
                
                // Kid-friendly bright gradients (teal to purple)
                const grad = ctx.createLinearGradient(0, height, 0, height - barHeight);
                grad.addColorStop(0, '#0ea5e9');
                grad.addColorStop(1, '#db2777');
                
                ctx.fillStyle = grad;
                ctx.fillRect(x, height - barHeight, barWidth - 1, barHeight);
                
                x += barWidth;
            }
        } else {
            // Idle state: soft gray wave
            ctx.strokeStyle = 'rgba(100, 116, 139, 0.2)';
            ctx.lineWidth = 2.5;
            ctx.beginPath();
            
            const sliceWidth = width / 100;
            let x = 0;
            const time = Date.now() * 0.004;
            
            for (let i = 0; i <= 100; i++) {
                const y = (height / 2) + Math.sin(i * 0.15 + time) * 6;
                if (i === 0) {
                    ctx.moveTo(x, y);
                } else {
                    ctx.lineTo(x, y);
                }
                x += sliceWidth;
            }
            ctx.stroke();
        }
    }
    
    draw();
}

window.addEventListener('DOMContentLoaded', loadApp);

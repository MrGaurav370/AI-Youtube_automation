/**
 * YouTube Automation - Full Dashboard Application Logic
 * All buttons wired with real functionality.
 */

document.addEventListener('DOMContentLoaded', () => {

    // ═══════════════════════════════════════════
    // TOAST NOTIFICATION SYSTEM (replaces alert())
    // ═══════════════════════════════════════════
    const toastContainer = document.getElementById('toastContainer');
    function showToast(message, type = 'info', duration = 3500) {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
        toast.innerHTML = `<span class="toast-icon">${icons[type] || icons.info}</span><span class="toast-msg">${message}</span>`;
        toast.style.cssText = `
            display:flex; align-items:center; gap:10px; padding:14px 20px;
            background:rgba(24,24,27,0.95); border:1px solid rgba(255,255,255,0.1);
            border-radius:12px; color:#e4e4e7; font-size:0.9rem; font-weight:500;
            backdrop-filter:blur(12px); box-shadow:0 8px 32px rgba(0,0,0,0.5);
            animation: toastSlideIn 0.35s cubic-bezier(0.16,1,0.3,1) forwards;
            margin-bottom:10px; max-width:420px; pointer-events:all;
        `;
        if (toastContainer) toastContainer.appendChild(toast);
        setTimeout(() => {
            toast.style.animation = 'toastSlideOut 0.3s ease forwards';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }

    // Inject toast keyframes if not present
    if (!document.getElementById('toast-keyframes')) {
        const style = document.createElement('style');
        style.id = 'toast-keyframes';
        style.textContent = `
            @keyframes toastSlideIn { from { transform: translateX(100%); opacity:0; } to { transform: translateX(0); opacity:1; } }
            @keyframes toastSlideOut { from { transform: translateX(0); opacity:1; } to { transform: translateX(100%); opacity:0; } }
            #toastContainer { position:fixed; top:24px; right:24px; z-index:9999; display:flex; flex-direction:column; align-items:flex-end; pointer-events:none; }
        `;
        document.head.appendChild(style);
    }

    // ═══════════════════════════════════════════
    // NAVIGATION & ROUTING
    // ═══════════════════════════════════════════
    const navItems = document.querySelectorAll('.nav-item');
    const sections = document.querySelectorAll('.content-section');
    const pageTitle = document.getElementById('pageTitle');
    const pageSubtitle = document.getElementById('pageSubtitle');

    const sectionMeta = {
        dashboard:    { title: 'Dashboard',          subtitle: 'Overview of your YouTube automation pipeline' },
        research:     { title: 'Content Research',   subtitle: 'Discover trending topics, analyze keywords, and study competitors' },
        scriptwriting:{ title: 'Scriptwriting Studio',subtitle: 'AI-powered script generation with SEO optimization' },
        voiceover:    { title: 'Voiceover Studio',   subtitle: 'Generate natural-sounding voiceovers with AI text-to-speech' },
        video:        { title: 'Video Editor',       subtitle: 'Compose and render videos using Remotion AI integration' },
        pipeline:     { title: 'Pipeline Manager',   subtitle: 'Orchestrate and monitor end-to-end video production workflows' },
    };

    function switchSection(sectionName) {
        navItems.forEach(n => n.classList.remove('active'));
        sections.forEach(s => s.classList.remove('active'));
        const navEl = document.querySelector(`.nav-item[data-section="${sectionName}"]`);
        const secEl = document.getElementById(`section-${sectionName}`);
        if (navEl) navEl.classList.add('active');
        if (secEl) secEl.classList.add('active');
        const meta = sectionMeta[sectionName];
        if (meta) {
            if (pageTitle) pageTitle.textContent = meta.title;
            if (pageSubtitle) pageSubtitle.textContent = meta.subtitle;
        }
    }

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            switchSection(item.dataset.section);
        });
    });

    // Quick Actions → jump to section
    document.querySelectorAll('.action-card').forEach(card => {
        card.addEventListener('click', () => {
            if (card.dataset.section) switchSection(card.dataset.section);
        });
    });

    // ═══════════════════════════════════════════
    // HEADER CONTROLS
    // ═══════════════════════════════════════════

    // 1. Menu Toggle (mobile sidebar)
    const menuToggle = document.getElementById('menuToggle');
    const sidebar = document.getElementById('sidebar');
    if (menuToggle && sidebar) {
        menuToggle.addEventListener('click', () => {
            sidebar.classList.toggle('open');
        });
    }

    // 2. Search Input — filters nav items
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase().trim();
            navItems.forEach(item => {
                const label = item.textContent.toLowerCase();
                item.style.display = (!query || label.includes(query)) ? '' : 'none';
            });
        });
        searchInput.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') { searchInput.value = ''; searchInput.dispatchEvent(new Event('input')); }
            if (e.key === 'Enter') {
                const visible = [...document.querySelectorAll('.nav-item')].filter(n => n.style.display !== 'none');
                if (visible.length === 1) visible[0].click();
            }
        });
    }

    // 3. Notification Button
    const notificationBtn = document.getElementById('notificationBtn');
    if (notificationBtn) {
        notificationBtn.addEventListener('click', () => {
            const badge = notificationBtn.querySelector('.notification-badge');
            if (badge) badge.style.display = 'none';
            showToast('No new notifications', 'info');
        });
    }

    // ═══════════════════════════════════════════
    // KPI COUNTER ANIMATION
    // ═══════════════════════════════════════════
    function animateCounters() {
        document.querySelectorAll('.kpi-value[data-counter]').forEach(el => {
            const target = parseInt(el.getAttribute('data-counter'), 10);
            if (isNaN(target)) return;
            const duration = 1200;
            const start = performance.now();
            function tick(now) {
                const elapsed = now - start;
                const progress = Math.min(elapsed / duration, 1);
                const eased = 1 - Math.pow(1 - progress, 3);
                el.textContent = Math.round(target * eased).toLocaleString();
                if (progress < 1) requestAnimationFrame(tick);
            }
            requestAnimationFrame(tick);
        });
    }
    animateCounters();

    // ═══════════════════════════════════════════
    // DASHBOARD — Refresh History & View All
    // ═══════════════════════════════════════════
    const refreshHistoryBtn = document.getElementById('refreshHistoryBtn');
    if (refreshHistoryBtn) {
        refreshHistoryBtn.addEventListener('click', () => {
            refreshHistoryBtn.textContent = 'Refreshing...';
            updateVideoList().then(() => {
                refreshHistoryBtn.textContent = 'Refresh';
                showToast('Video list refreshed', 'success');
            });
        });
    }

    // "View All" activity button
    document.querySelectorAll('.text-btn').forEach(btn => {
        if (btn.textContent.trim() === 'View All') {
            btn.addEventListener('click', () => switchSection('pipeline'));
        }
    });

    // ═══════════════════════════════════════════
    // RESEARCH — Refresh Trending
    // ═══════════════════════════════════════════
    const refreshTrending = document.getElementById('refreshTrending');
    if (refreshTrending) {
        refreshTrending.addEventListener('click', async () => {
            refreshTrending.classList.add('spinning');
            try {
                const res = await fetch('/api/modules/research', {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic: 'AI Trends 2026' })
                });
                const data = await res.json();
                if (data.metrics) {
                    const list = document.getElementById('trendingTopics');
                    if (list) {
                        list.innerHTML = data.metrics.slice(0, 5).map((m, i) => {
                            const scoreClass = m.score >= 80 ? 'high' : m.score >= 60 ? 'medium' : 'low';
                            return `<li class="topic-item">
                                <span class="topic-rank">#${i + 1}</span>
                                <div class="topic-info">
                                    <span class="topic-name">${m.keyword}</span>
                                    <div class="topic-meta">
                                        <span class="topic-score ${scoreClass}">Score: ${m.score}</span>
                                        <span class="topic-volume">${m.volume}</span>
                                    </div>
                                </div>
                            </li>`;
                        }).join('');
                    }
                    showToast('Trending topics refreshed', 'success');
                }
            } catch (err) { showToast('Failed to refresh trends', 'error'); }
            refreshTrending.classList.remove('spinning');
        });
    }

    // ═══════════════════════════════════════════
    // RESEARCH — Keyword Analyzer
    // ═══════════════════════════════════════════
    const analyzeKeywordBtn = document.getElementById('analyzeKeywordBtn');
    if (analyzeKeywordBtn) {
        analyzeKeywordBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            const keyword = document.getElementById('keywordInput').value;
            if (!keyword) return showToast('Enter a keyword first', 'warning');
            analyzeKeywordBtn.innerHTML = 'Analyzing...';
            try {
                const res = await fetch('/api/modules/research', {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic: keyword })
                });
                const data = await res.json();
                if (data.metrics) {
                    const resultsContainer = document.getElementById('keywordResults');
                    resultsContainer.innerHTML = '';
                    data.metrics.forEach(m => {
                        resultsContainer.innerHTML += `
                        <div class="keyword-metric" style="margin-bottom:12px; padding:10px; background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.05); border-radius:8px;">
                            <span class="metric-label" style="font-weight:600; font-size:1.05rem; margin-bottom:8px; display:block; color:#fff;">${m.keyword}</span>
                            <div style="display:flex; justify-content:space-between; font-size:0.85rem; background:rgba(0,0,0,0.2); padding:8px; border-radius:4px;">
                                <span><span style="color:#a1a1aa">Volume:</span> <span style="color:#7C3AED; font-weight:600;">${m.volume}</span></span>
                                <span><span style="color:#a1a1aa">Comp:</span> <span style="color:#10B981; font-weight:600;">${m.competition}</span></span>
                                <span><span style="color:#a1a1aa">Score:</span> <span style="color:#FF0844; font-weight:600;">${m.score}/100</span></span>
                                <span><span style="color:#a1a1aa">CPC:</span> <span style="color:#F59E0B; font-weight:600;">${m.cpc}</span></span>
                            </div>
                        </div>`;
                    });
                    showToast(`Found ${data.metrics.length} keywords`, 'success');
                }
            } catch (err) { showToast('Error analyzing keyword', 'error'); }
            analyzeKeywordBtn.innerHTML = 'Analyze';
        });
    }

    // ═══════════════════════════════════════════
    // SCRIPTWRITING — Generate, Copy, Download
    // ═══════════════════════════════════════════
    const generateBtn = document.getElementById('generateScriptBtn');
    const topicInput = document.getElementById('scriptTopic');

    if (generateBtn) {
        generateBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            const topic = topicInput ? topicInput.value.trim() : '';
            const tone = document.getElementById('scriptTone')?.value || 'casual';
            const length = document.getElementById('scriptLength')?.value || 'medium';

            if (!topic) return showToast('Please enter a topic first!', 'warning');

            try {
                generateBtn.disabled = true;
                generateBtn.innerHTML = '<div class="step-spinner" style="width:18px;height:18px;display:inline-block;vertical-align:middle;margin-right:8px;"></div> Generating Script (Gemini API)...';

                const response = await fetch('/api/modules/script', {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic, tone, length })
                });
                const data = await response.json();
                if (response.ok) {
                    const editor = document.getElementById('scriptEditor');
                    if (editor) {
                        editor.innerHTML = `<textarea id="scriptTextArea" style="width:100%;height:300px;background:rgba(0,0,0,0.2);border:1px solid rgba(255,255,255,0.1);border-radius:8px;padding:15px;color:#e4e4e7;outline:none;font-family:inherit;resize:none;">${data.script}</textarea>`;
                    }
                    const voiceText = document.getElementById('voiceText');
                    if (voiceText) voiceText.value = data.script;

                    // Show script meta
                    const meta = document.getElementById('scriptMeta');
                    if (meta) {
                        const wordCount = data.script.split(/\s+/).length;
                        const readTime = Math.ceil(wordCount / 150);
                        meta.style.display = 'flex';
                        meta.innerHTML = `
                            <span class="meta-chip">🕐 Est. ${readTime} min read</span>
                            <span class="meta-chip">📊 ${wordCount} words</span>
                            <span class="meta-chip">🎯 Topic: ${topic}</span>
                        `;
                    }
                    showToast('Script generated successfully!', 'success');
                } else {
                    showToast(data.error || 'Failed to generate script', 'error');
                }
            } catch (err) {
                showToast('Server error! Make sure the FastAPI backend is running.', 'error');
            } finally {
                generateBtn.disabled = false;
                generateBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10"/></svg> Generate Script';
            }
        });
    }

    // Copy Script
    const copyScript = document.getElementById('copyScript');
    if (copyScript) {
        copyScript.addEventListener('click', () => {
            const textarea = document.getElementById('scriptTextArea');
            const text = textarea ? textarea.value : '';
            if (!text) return showToast('No script to copy — generate one first', 'warning');
            navigator.clipboard.writeText(text).then(() => {
                showToast('Script copied to clipboard!', 'success');
            }).catch(() => showToast('Failed to copy', 'error'));
        });
    }

    // Download Script
    const downloadScript = document.getElementById('downloadScript');
    if (downloadScript) {
        downloadScript.addEventListener('click', () => {
            const textarea = document.getElementById('scriptTextArea');
            const text = textarea ? textarea.value : '';
            if (!text) return showToast('No script to download — generate one first', 'warning');
            const topic = topicInput ? topicInput.value.trim() : 'script';
            const safeName = topic.replace(/[^a-z0-9]/gi, '_').toLowerCase() || 'script';
            const blob = new Blob([text], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url; a.download = `${safeName}.txt`;
            document.body.appendChild(a); a.click();
            document.body.removeChild(a); URL.revokeObjectURL(url);
            showToast('Script downloaded!', 'success');
        });
    }

    // ═══════════════════════════════════════════
    // VOICEOVER — Sliders, Generate, Play, Volume
    // ═══════════════════════════════════════════

    // Speed Slider
    const voiceSpeed = document.getElementById('voiceSpeed');
    const speedValue = document.getElementById('speedValue');
    if (voiceSpeed && speedValue) {
        voiceSpeed.addEventListener('input', () => {
            speedValue.textContent = parseFloat(voiceSpeed.value).toFixed(1) + 'x';
        });
    }

    // Stability Slider
    const voiceStability = document.getElementById('voiceStability');
    const stabilityValue = document.getElementById('stabilityValue');
    if (voiceStability && stabilityValue) {
        voiceStability.addEventListener('input', () => {
            stabilityValue.textContent = parseFloat(voiceStability.value).toFixed(2);
        });
    }

    // Voice Selectors
    document.querySelectorAll('.voice-option').forEach(opt => {
        opt.addEventListener('click', () => {
            document.querySelectorAll('.voice-option').forEach(o => o.classList.remove('selected'));
            opt.classList.add('selected');
        });
    });

    // Generate Voiceover
    const generateVoiceoverBtn = document.getElementById('generateVoiceover');
    if (generateVoiceoverBtn) {
        generateVoiceoverBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            const text = document.getElementById('voiceText').value;
            if (!text) return showToast('Enter script text first', 'warning');

            const selectedVoiceEl = document.querySelector('.voice-option.selected');
            const voice = selectedVoiceEl ? selectedVoiceEl.dataset.voice : 'adam';

            generateVoiceoverBtn.disabled = true;
            generateVoiceoverBtn.innerHTML = '<div class="step-spinner" style="width:18px;height:18px;display:inline-block;vertical-align:middle;margin-right:8px;"></div> Generating TTS...';
            try {
                const res = await fetch('/api/modules/voiceover', {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text, voice })
                });
                const data = await res.json();
                if (data.audio_path) {
                    const preview = document.getElementById('audioPreview');
                    preview.innerHTML = `
                        <div class="waveform-container" id="waveformContainer">
                            <div class="waveform" id="waveform" style="display:flex;align-items:center;justify-content:center;height:80px;color:#10B981;font-size:0.9rem;font-weight:500;">Audio Ready ✓</div>
                        </div>
                        <div class="audio-controls">
                            <button class="play-btn" id="playAudioBtn" aria-label="Play">
                                <svg viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>
                            </button>
                            <span class="audio-time" id="audioTime">0:00 / 0:00</span>
                            <div class="volume-control">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 010 14.14"/><path d="M15.54 8.46a5 5 0 010 7.07"/></svg>
                                <input type="range" min="0" max="1" step="0.01" value="0.8" class="range-slider small" id="volumeSlider" />
                            </div>
                        </div>
                        <audio id="audioElement" src="${data.audio_path}" preload="auto"></audio>
                    `;
                    // Wire up play/volume after DOM update
                    wireAudioControls();
                    showToast('Voiceover generated!', 'success');
                }
            } catch (err) { showToast('Error generating voiceover', 'error'); }
            generateVoiceoverBtn.disabled = false;
            generateVoiceoverBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon"><path d="M12 1a3 3 0 00-3 3v8a3 3 0 006 0V4a3 3 0 00-3-3z"/><path d="M19 10v2a7 7 0 01-14 0v-2"/></svg> Generate Voiceover';
        });
    }

    // Play/Pause & Volume (wired after audio element created)
    function wireAudioControls() {
        const audio = document.getElementById('audioElement');
        const playBtn = document.getElementById('playAudioBtn');
        const timeDisplay = document.getElementById('audioTime');
        const volSlider = document.getElementById('volumeSlider');

        if (playBtn && audio) {
            playBtn.addEventListener('click', () => {
                if (audio.paused) {
                    audio.play();
                    playBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg>';
                } else {
                    audio.pause();
                    playBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>';
                }
            });
            audio.addEventListener('ended', () => {
                playBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>';
            });
        }
        if (audio && timeDisplay) {
            audio.addEventListener('timeupdate', () => {
                const cur = formatTime(audio.currentTime);
                const dur = formatTime(audio.duration || 0);
                timeDisplay.textContent = `${cur} / ${dur}`;
            });
        }
        if (volSlider && audio) {
            volSlider.addEventListener('input', () => { audio.volume = parseFloat(volSlider.value); });
        }
    }
    // Wire on initial load too (in case audio already exists)
    wireAudioControls();

    function formatTime(s) {
        if (isNaN(s)) return '0:00';
        const m = Math.floor(s / 60);
        const sec = Math.floor(s % 60);
        return `${m}:${sec.toString().padStart(2, '0')}`;
    }

    // ═══════════════════════════════════════════
    // VIDEO EDITOR — Start Render, Add Scene, Upload
    // ═══════════════════════════════════════════

    const startRenderBtn = document.getElementById('startRenderBtn');
    if (startRenderBtn) {
        startRenderBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            const topic = topicInput ? topicInput.value.trim() : 'YouTube Video';
            const script = document.getElementById('voiceText')?.value || '';
            const audioEl = document.querySelector('#audioElement');
            const audioPath = audioEl ? audioEl.getAttribute('src') : '';

            try {
                startRenderBtn.innerHTML = '<div class="step-spinner" style="width:18px;height:18px;display:inline-block;vertical-align:middle;margin-right:8px;"></div> Initializing Render...';
                startRenderBtn.disabled = true;

                const barContainer = document.getElementById('renderProgressBarContainer');
                if (barContainer) barContainer.style.display = 'block';

                const response = await fetch('/api/modules/render', {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic, script, audio_path: audioPath })
                });
                const data = await response.json();
                if (response.ok) {
                    showToast('Render started! Track progress below.', 'success');
                } else {
                    showToast(data.error || 'Failed to start render', 'error');
                    startRenderBtn.disabled = false;
                }
            } catch (err) {
                showToast('Server error! Check if backend is running.', 'error');
                startRenderBtn.disabled = false;
                startRenderBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon"><polygon points="5 3 19 12 5 21 5 3"/></svg> Start Render';
            }
        });
    }

    // Add Scene button
    const addSceneBtn = document.getElementById('addSceneBtn');
    if (addSceneBtn) {
        let sceneCount = document.querySelectorAll('.scene-item').length;
        addSceneBtn.addEventListener('click', () => {
            sceneCount++;
            const sceneList = document.getElementById('sceneList');
            if (!sceneList) return;
            const newScene = document.createElement('div');
            newScene.className = 'scene-item';
            newScene.innerHTML = `
                <span class="scene-num">${String(sceneCount).padStart(2, '0')}</span>
                <input type="text" class="input-field scene-input" value="New Scene" />
                <span class="scene-duration">—</span>
                <button class="icon-btn remove-scene-btn" aria-label="Remove" style="margin-left:8px;color:#EF4444;cursor:pointer;" title="Remove scene">✕</button>
            `;
            sceneList.appendChild(newScene);
            // Wire remove button
            newScene.querySelector('.remove-scene-btn').addEventListener('click', () => {
                newScene.remove();
                showToast('Scene removed', 'info');
            });
            showToast(`Scene ${sceneCount} added`, 'success');
        });
    }

    // Upload Asset button
    const uploadAssetBtn = document.getElementById('uploadAssetBtn');
    if (uploadAssetBtn) {
        uploadAssetBtn.addEventListener('click', () => {
            const input = document.createElement('input');
            input.type = 'file';
            input.accept = 'image/*,video/*,audio/*';
            input.multiple = true;
            input.addEventListener('change', () => {
                const assetGrid = document.getElementById('assetGrid');
                if (!assetGrid || !input.files.length) return;

                // Remove the "Drop files here" placeholder
                const placeholder = assetGrid.querySelector('.upload-placeholder');

                Array.from(input.files).forEach(file => {
                    const ext = file.name.split('.').pop().toLowerCase();
                    const typeIcons = { mp4: '🎬', mov: '🎬', avi: '🎬', png: '🖼️', jpg: '🖼️', jpeg: '🖼️', webp: '🖼️', svg: '🖼️', mp3: '🎵', wav: '🎵', flac: '🎵' };
                    const icon = typeIcons[ext] || '📄';
                    const size = file.size < 1024 * 1024 ? `${(file.size / 1024).toFixed(1)} KB` : `${(file.size / (1024 * 1024)).toFixed(1)} MB`;
                    const item = document.createElement('div');
                    item.className = 'asset-item';
                    item.innerHTML = `
                        <div class="asset-thumb">${icon}</div>
                        <span class="asset-name">${file.name}</span>
                        <span class="asset-size">${size}</span>
                    `;
                    if (placeholder) assetGrid.insertBefore(item, placeholder);
                    else assetGrid.appendChild(item);
                });
                showToast(`${input.files.length} asset(s) added`, 'success');
            });
            input.click();
        });
    }

    // ═══════════════════════════════════════════
    // PIPELINE — New Pipeline, Details/View
    // ═══════════════════════════════════════════
    const newPipelineBtn = document.getElementById('newPipelineBtn');
    if (newPipelineBtn) {
        newPipelineBtn.addEventListener('click', () => {
            switchSection('research');
            showToast('Start by researching a topic, then generate a script!', 'info');
        });
    }

    // Pipeline row Details/View buttons
    document.querySelectorAll('.pipeline-row .btn-ghost').forEach(btn => {
        btn.addEventListener('click', () => {
            const row = btn.closest('.pipeline-row');
            const name = row ? row.querySelector('strong')?.textContent : 'Pipeline';
            const stages = row ? row.querySelectorAll('.stage') : [];
            const completed = [...stages].filter(s => s.classList.contains('done')).length;
            showToast(`${name}: ${completed}/${stages.length} stages complete`, 'info', 4000);
        });
    });

    // ═══════════════════════════════════════════
    // STATUS POLLING
    // ═══════════════════════════════════════════
    const dynamicPipelineSteps = document.getElementById('dynamicPipelineSteps');
    const renderProgressContainer = document.querySelector('.video-preview');
    const totalVideosKpi = document.querySelectorAll('.kpi-value')[0];

    let statusInterval = null;

    function startStatusPolling() {
        if (statusInterval) return;
        statusInterval = setInterval(pollStatus, 2000);
    }

    async function pollStatus() {
        try {
            const res = await fetch('/api/status');
            const data = await res.json();

            // Render Progress Bar
            const barContainer = document.getElementById('renderProgressBarContainer');
            const bar = document.getElementById('renderProgressBar');
            const percentText = document.getElementById('renderProgressPercent');
            const renderBtn = document.getElementById('startRenderBtn');

            if (data.is_running && data.render_progress > 0) {
                if (barContainer) barContainer.style.display = 'block';
                if (bar) bar.style.width = data.render_progress + '%';
                if (percentText) percentText.innerText = data.render_progress + '%';
                if (renderBtn) {
                    renderBtn.disabled = true;
                    renderBtn.innerHTML = `<div class="step-spinner" style="width:18px;height:18px;display:inline-block;vertical-align:middle;margin-right:8px;"></div> Rendering (${data.render_progress}%)`;
                }
            } else if (!data.is_running) {
                if (barContainer) barContainer.style.display = 'none';
                if (renderBtn && renderBtn.disabled) {
                    renderBtn.disabled = false;
                    renderBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon"><polygon points="5 3 19 12 5 21 5 3"/></svg> Start Render';
                    updateVideoList();
                }
            }

            // Pipeline Visualizer
            let logText = '';
            if (data.logs && data.logs.length > 0) {
                logText = data.logs.join(' ');
            }
            updatePipelineVisualizer(data.is_running, logText);

        } catch (e) {
            console.error('Status fetch error:', e);
        }
    }

    function updatePipelineVisualizer(isRunning, logs) {
        if (!dynamicPipelineSteps) return;
        if (!isRunning && !logs.includes('Pipeline finished')) {
            dynamicPipelineSteps.innerHTML = '<div style="padding:1rem;color:#a1a1aa;font-size:0.9rem;">System Idle. Create a new project to start!</div>';
            return;
        }
        const stages = [
            { name: 'Research', check: 'Running research', pass: 'Generating script' },
            { name: 'Script Generation', check: 'Generating script', pass: 'Generating voiceover' },
            { name: 'Voiceover', check: 'Generating voiceover', pass: 'Rendering video' },
            { name: 'Video Render', check: 'Rendering video', pass: 'Pipeline finished' }
        ];
        let html = '';
        stages.forEach(stage => {
            let statusClass = 'pending', icon = '', detail = 'Pending';
            if (logs.includes(stage.pass) || logs.includes('Pipeline finished successfully')) {
                statusClass = 'completed';
                icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="20 6 9 17 4 12"/></svg>';
                detail = 'Done';
            } else if (logs.includes(stage.check) && isRunning) {
                statusClass = 'active';
                icon = '<div class="step-spinner"></div>';
                detail = 'Working...';
            }
            html += `<div class="pipeline-step ${statusClass}"><div class="step-connector"></div><div class="step-dot">${icon}</div><div class="step-info"><span class="step-name">${stage.name}</span><span class="step-detail">${detail}</span></div></div>`;
        });
        dynamicPipelineSteps.innerHTML = html;
    }

    // ═══════════════════════════════════════════
    // DATA FETCHERS
    // ═══════════════════════════════════════════
    async function updateVideoList() {
        try {
            const res = await fetch('/api/videos');
            const data = await res.json();
            const historyList = document.getElementById('historyList');

            if (data.videos && data.videos.length > 0) {
                if (totalVideosKpi) {
                    totalVideosKpi.innerText = data.videos.length.toString();
                    totalVideosKpi.setAttribute('data-counter', data.videos.length);
                }
                const latest = data.videos[0];
                if (renderProgressContainer) {
                    renderProgressContainer.innerHTML = `
                        <video src="${latest.path}" width="100%" controls loop style="border-radius:8px; box-shadow:0 4px 12px rgba(0,0,0,0.5);"></video>
                        <p style="margin-top:10px; font-weight:500; font-size:0.9rem; color:#a1a1aa;">${latest.filename} — ${latest.size_mb} MB</p>
                    `;
                }
                if (historyList) {
                    historyList.innerHTML = data.videos.map(v => `
                        <div class="glass-card" style="padding:12px; display:flex; align-items:center; gap:12px;">
                            <div class="video-thumb" style="width:60px;height:40px;background:#000;border-radius:4px;display:flex;align-items:center;justify-content:center;font-size:0.8rem;">🎬</div>
                            <div style="flex:1; min-width:0;">
                                <div style="font-weight:600; font-size:0.85rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${v.filename}</div>
                                <div style="font-size:0.72rem; color:var(--text-muted);">${v.size_mb} MB</div>
                            </div>
                            <a href="${v.path}" target="_blank" class="icon-btn" title="Download"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg></a>
                        </div>
                    `).join('');
                }
            }
        } catch (e) {
            console.error('Video fetch error:', e);
        }
    }

    async function updateApiLimits() {
        try {
            const res = await fetch('/api/limits');
            const data = await res.json();
            if (data.gemini) {
                const pct = Math.min((data.gemini.used / data.gemini.total) * 100, 100);
                document.getElementById('geminiBar').style.width = pct + '%';
                document.getElementById('geminiBar').style.background = pct > 85 ? '#EF4444' : pct > 60 ? '#F59E0B' : '#10B981';
                document.getElementById('geminiUsageText').innerText = `${data.gemini.used.toLocaleString()} / ${data.gemini.total.toLocaleString()} ${data.gemini.unit}`;
                document.getElementById('geminiStatus').innerText = data.gemini.status;
                document.getElementById('geminiStatus').style.color = pct > 85 ? '#EF4444' : pct > 60 ? '#F59E0B' : '#10B981';
            }
            if (data.tts) {
                const pct = Math.min((data.tts.used / data.tts.total) * 100, 100);
                document.getElementById('ttsBar').style.width = pct + '%';
                document.getElementById('ttsBar').style.background = pct > 85 ? '#EF4444' : pct > 60 ? '#F59E0B' : '#10B981';
                document.getElementById('ttsUsageText').innerText = `${(data.tts.used / 1000).toFixed(1)}K / ${(data.tts.total / 1000).toFixed(1)}K ${data.tts.unit}`;
                document.getElementById('ttsStatus').innerText = data.tts.status;
                document.getElementById('ttsStatus').style.color = pct > 85 ? '#EF4444' : pct > 60 ? '#F59E0B' : '#10B981';
            }
        } catch (e) {
            console.error('API Limits fetch error:', e);
        }
    }

    // ═══════════════════════════════════════════
    // INITIALIZE
    // ═══════════════════════════════════════════
    updateVideoList();
    updateApiLimits();
    startStatusPolling();
});

// Main application logic
let characters = [];
let scenes = [];
let selectedCharId = null;
let selectedSceneId = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadData();
    setupEventListeners();
});

async function loadData() {
    try {
        const [charsResp, scenesResp, graphResp] = await Promise.all([
            fetch('/characters'),
            fetch('/scenes'),
            fetch('/graph'),
        ]);

        characters = await charsResp.json();
        scenes = await scenesResp.json();
        const graphData = await graphResp.json();

        renderCharacterList(characters);
        if (graphData.nodes && graphData.nodes.length > 0) {
            renderGraph('graph-container', graphData);
            document.getElementById('start-sim-btn').disabled = false;
        }
    } catch (err) {
        console.log('No data loaded yet');
    }
}

function setupEventListeners() {
    // File upload
    document.getElementById('novel-file').addEventListener('change', handleUpload);

    // Start simulation
    document.getElementById('start-sim-btn').addEventListener('click', openSimModal);

    // Modal buttons
    document.getElementById('sim-cancel').addEventListener('click', closeSimModal);
    document.getElementById('sim-start').addEventListener('click', startSimulation);

    // Chat
    document.getElementById('chat-send').addEventListener('click', sendMessage);
    document.getElementById('chat-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });
    document.getElementById('chat-close').addEventListener('click', closeChat);
}

async function handleUpload(e) {
    const file = e.target.files[0];
    if (!file) return;

    const progressDiv = document.getElementById('upload-progress');
    const progressText = document.getElementById('progress-text');
    progressDiv.classList.remove('hidden');
    progressText.textContent = '正在上传并提取人物信息，这可能需要几分钟...';

    const formData = new FormData();
    formData.append('file', file);

    try {
        const resp = await fetch('/upload', { method: 'POST', body: formData });
        const data = await resp.json();
        progressText.textContent = `提取完成！人物: ${data.characters_count}，场景: ${data.scenes_count}，关系: ${data.relationships_count}`;

        setTimeout(() => {
            progressDiv.classList.add('hidden');
            loadData();
            document.getElementById('start-sim-btn').disabled = false;
        }, 2000);
    } catch (err) {
        progressText.textContent = '上传失败: ' + err.message;
    }
}

function openSimModal() {
    const modal = document.getElementById('sim-modal');
    modal.classList.remove('hidden');

    // Render character selection
    const charList = document.getElementById('char-select-list');
    charList.innerHTML = '';
    selectedCharId = null;

    characters.forEach(char => {
        const item = document.createElement('div');
        item.className = 'select-item';
        item.dataset.id = char.id;
        item.innerHTML = `
            <div class="item-name">${char.name}</div>
            <div class="item-desc">${(char.personality || '').substring(0, 60)}</div>
        `;
        item.addEventListener('click', () => {
            charList.querySelectorAll('.select-item').forEach(i => i.classList.remove('selected'));
            item.classList.add('selected');
            selectedCharId = char.id;
        });
        charList.appendChild(item);
    });

    // Render scene selection
    const sceneList = document.getElementById('scene-select-list');
    sceneList.innerHTML = '';
    selectedSceneId = null;

    scenes.forEach(scene => {
        const item = document.createElement('div');
        item.className = 'select-item';
        item.dataset.id = scene.id;
        item.innerHTML = `
            <div class="item-name">${scene.name}</div>
            <div class="item-desc">${scene.location} | ${(scene.participants || []).join('、')}</div>
        `;
        item.addEventListener('click', () => {
            sceneList.querySelectorAll('.select-item').forEach(i => i.classList.remove('selected'));
            item.classList.add('selected');
            selectedSceneId = scene.id;
        });
        sceneList.appendChild(item);
    });
}

function closeSimModal() {
    document.getElementById('sim-modal').classList.add('hidden');
}

function startSimulation() {
    const manualName = document.getElementById('manual-char-name').value.trim();
    const manualPersonality = document.getElementById('manual-char-personality').value.trim();
    const manualBackground = document.getElementById('manual-char-background').value.trim();

    let characterId = selectedCharId;
    let characterName = '';

    if (manualName) {
        // Use manual character
        characterId = 'manual_' + Date.now();
        characterName = manualName;
        // Store manual character data temporarily
        window._manualCharacters = window._manualCharacters || {};
        window._manualCharacters[characterId] = {
            id: characterId,
            name: manualName,
            personality: manualPersonality,
            background: manualBackground,
            events: [],
            relationships: [],
        };
    } else if (characterId) {
        const char = characters.find(c => c.id === characterId);
        characterName = char ? char.name : characterId;
    } else {
        alert('请选择一个角色或手动输入角色信息');
        return;
    }

    closeSimModal();
    initChat(characterName, characterId, selectedSceneId);
}

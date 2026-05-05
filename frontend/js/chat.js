// Chat interface
let currentSessionId = null;
let currentCharacterId = null;
let currentSceneId = null;

function initChat(characterName, characterId, sceneId) {
    currentSessionId = 'session_' + Date.now();
    currentCharacterId = characterId;
    currentSceneId = sceneId;

    document.getElementById('chat-title').textContent = `与 ${characterName} 对话`;
    document.getElementById('chat-messages').innerHTML = '';
    document.getElementById('chat-panel').classList.remove('hidden');

    // Add initial greeting
    addMessage('assistant', characterName, `你好，我是${characterName}。`);
}

function addMessage(role, name, content) {
    const container = document.getElementById('chat-messages');
    const msg = document.createElement('div');
    msg.className = `msg ${role}`;
    msg.innerHTML = `
        <div>
            <div class="msg-name">${name}</div>
            <div class="msg-bubble">${content}</div>
        </div>
    `;
    container.appendChild(msg);
    container.scrollTop = container.scrollHeight;
}

async function sendMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    if (!message) return;

    input.value = '';
    addMessage('user', '你', message);

    // Disable send button while waiting
    const sendBtn = document.getElementById('chat-send');
    sendBtn.disabled = true;
    sendBtn.textContent = '发送中...';

    const body = {
        session_id: currentSessionId,
        character_id: currentCharacterId,
        message: message,
        scene_id: currentSceneId,
    };

    // Include manual character data if available
    if (window._manualCharacters && window._manualCharacters[currentCharacterId]) {
        body.manual_character = window._manualCharacters[currentCharacterId];
    }

    try {
        const resp = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });

        const data = await resp.json();
        addMessage('assistant', data.character_name, data.response);
    } catch (err) {
        addMessage('assistant', '系统', '发送失败，请重试');
    } finally {
        sendBtn.disabled = false;
        sendBtn.textContent = '发送';
    }
}

function closeChat() {
    document.getElementById('chat-panel').classList.add('hidden');
    if (currentSessionId) {
        fetch(`/sessions/${currentSessionId}`, { method: 'DELETE' });
        currentSessionId = null;
    }
}

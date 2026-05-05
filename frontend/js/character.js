// Character list rendering
function renderCharacterList(characters) {
    const container = document.getElementById('character-list');
    container.innerHTML = '';

    if (characters.length === 0) {
        container.innerHTML = '<p style="padding:16px;color:#999;">暂无人物数据，请先上传小说文件</p>';
        return;
    }

    characters.forEach(char => {
        const card = document.createElement('div');
        card.className = 'char-card';
        card.dataset.id = char.id;

        const eventsHtml = (char.events || []).map(e => `<li>${e}</li>`).join('');
        const relsHtml = (char.relationships || []).map(r => {
            const other = r.source === char.name ? r.target : r.source;
            return `<div class="char-rel">- 与${other}：${r.relation}</div>`;
        }).join('');

        card.innerHTML = `
            <div class="char-header">
                <span class="char-name">${char.name}</span>
                <span class="char-toggle">▼</span>
            </div>
            <div class="char-body">
                <div class="char-field">
                    <label>性格</label>
                    <p>${char.personality || '未知'}</p>
                </div>
                <div class="char-field">
                    <label>背景</label>
                    <p>${char.background || '未知'}</p>
                </div>
                ${eventsHtml ? `<div class="char-field"><label>经历事件</label><ul>${eventsHtml}</ul></div>` : ''}
                ${relsHtml ? `<div class="char-field"><label>人际关系</label>${relsHtml}</div>` : ''}
            </div>
        `;

        card.querySelector('.char-header').addEventListener('click', () => {
            const body = card.querySelector('.char-body');
            const toggle = card.querySelector('.char-toggle');
            body.classList.toggle('expanded');
            toggle.textContent = body.classList.contains('expanded') ? '▲' : '▼';
        });

        container.appendChild(card);
    });
}

// Graph visualization using vis.js
let network = null;

function renderGraph(containerId, graphData) {
    const container = document.getElementById(containerId);

    if (!graphData.nodes || graphData.nodes.length === 0) {
        container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#999;font-size:16px;">请先上传小说文件以生成人物关系图谱</div>';
        return;
    }

    // Clear any placeholder
    container.innerHTML = '';

    if (typeof vis === 'undefined') {
        container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#c00;font-size:16px;">vis.js 加载失败，请刷新页面重试</div>';
        return;
    }

    console.log('Rendering graph:', graphData.nodes.length, 'nodes,', graphData.edges.length, 'edges');

    const nodes = new vis.DataSet(graphData.nodes.map(n => ({
        ...n,
        shape: 'dot',
        size: 30,
        font: { size: 14, color: '#333', face: 'Microsoft YaHei, sans-serif' },
        color: { background: '#ff6b35', border: '#e55a28', highlight: { background: '#ff8c5a', border: '#ff6b35' } },
    })));

    const edges = new vis.DataSet(graphData.edges.map(e => ({
        ...e,
        color: { color: '#aaa', highlight: '#ff6b35' },
        font: { size: 11, color: '#666', strokeWidth: 0 },
        arrows: 'to',
        smooth: { type: 'curvedCW', roundness: 0.2 },
    })));

    const options = {
        physics: {
            barnesHut: { gravitationalConstant: -3000, springLength: 150 },
            stabilization: { iterations: 100 },
        },
        interaction: {
            hover: true,
            tooltipDelay: 200,
        },
    };

    network = new vis.Network(container, { nodes, edges }, options);
    console.log('Graph rendered successfully');

    // Click event to highlight character in list
    network.on('click', function(params) {
        if (params.nodes.length > 0) {
            const nodeId = params.nodes[0];
            highlightCharacter(nodeId);
        }
    });
}

function highlightCharacter(charId) {
    document.querySelectorAll('.char-card').forEach(card => {
        card.style.borderColor = card.dataset.id === charId ? '#ff6b35' : '#e0e0e0';
        if (card.dataset.id === charId) {
            const body = card.querySelector('.char-body');
            if (!body.classList.contains('expanded')) {
                body.classList.add('expanded');
                card.querySelector('.char-toggle').textContent = '▲';
            }
        }
    });
}

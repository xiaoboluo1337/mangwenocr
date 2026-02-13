// ==================== 批量处理功能 ====================
async function processBatch() {
    if (state.batchFiles.length === 0) {
        alert('请先上传图片');
        return;
    }

    state.batchResults = [];
    document.getElementById('batchLoading').classList.add('show');
    document.getElementById('batchResultsSection').classList.remove('show');

    const totalFiles = state.batchFiles.length;

    for (let i = 0; i < totalFiles; i++) {
        const file = state.batchFiles[i];
        document.getElementById('batchLoadingText').textContent = `正在处理第 ${i + 1} / ${totalFiles} 张...`;

        // 更新列表状态
        updateBatchItemStatus(i, 'processing');

        try {
            const imageData = await fileToDataURL(file);
            const params = {
                scenario: state.scenario,
                contrast: parseFloat(document.getElementById('contrast').value),
                brightness: parseInt(document.getElementById('brightness').value),
                sharpen: parseFloat(document.getElementById('sharpen').value),
                confidence: parseFloat(document.getElementById('confidence').value),
                lighting: state.currentLighting,
                settings: state.settings
            };

            const result = await recognizeImage(imageData, params);
            result.fileName = file.name;
            result.fileIndex = i + 1;

            state.batchResults.push(result);
            updateBatchItemStatus(i, 'done');

            // 添加到历史记录
            addToHistory(result);
        } catch (error) {
            console.error(`处理文件 ${file.name} 失败:`, error);
            updateBatchItemStatus(i, 'error');
        }

        // 模拟处理延迟
        await new Promise(resolve => setTimeout(resolve, 500));
    }

    displayBatchResults();
    document.getElementById('batchLoading').classList.remove('show');
    document.getElementById('batchResultsSection').classList.add('show');
}

function fileToDataURL(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = reject;
        reader.readAsDataURL(file);
    });
}

function updateBatchItemStatus(index, status) {
    const items = document.querySelectorAll('.batch-item');
    if (items[index]) {
        const statusEl = items[index].querySelector('.batch-item-status');
        statusEl.textContent = status === 'processing' ? '处理中...' : status === 'done' ? '✓ 完成' : '✗ 失败';
        statusEl.className = `batch-item-status ${status}`;
    }
}

function displayBatchResults() {
    const batchResults = document.getElementById('batchResults');

    const summary = `
        <div class="result-item">
            <div class="result-label">处理统计</div>
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-value">${state.batchResults.length}</div>
                    <div class="stat-label">已处理</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${(state.batchResults.reduce((sum, r) => sum + r.accuracy, 0) / state.batchResults.length * 100).toFixed(1)}%</div>
                    <div class="stat-label">平均准确度</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${state.batchResults.reduce((sum, r) => sum + r.charCount, 0)}</div>
                    <div class="stat-label">总字数</div>
                </div>
            </div>
        </div>
    `;

    const details = state.batchResults.map((result, index) => `
        <div class="result-item">
            <div class="result-label">第 ${result.fileIndex} 张 - ${result.fileName}</div>
            <div style="margin-bottom: 10px;">
                <strong>识别结果：</strong>
                <div class="result-content chinese">${result.chinese}</div>
            </div>
            <div style="margin-bottom: 10px;">
                <strong>准确度：</strong> ${(result.accuracy * 100).toFixed(1)}% |
                <strong>字数：</strong> ${result.charCount}
            </div>
        </div>
    `).join('');

    batchResults.innerHTML = summary + details;
}

function clearBatchList() {
    state.batchFiles = [];
    state.batchResults = [];
    document.getElementById('batchFileInput').value = '';
    document.getElementById('batchList').innerHTML = '';
    document.getElementById('batchProcessBtn').disabled = true;
    document.getElementById('batchResultsSection').classList.remove('show');
}

function downloadBatchReport() {
    if (state.batchResults.length === 0) {
        alert('没有结果可下载');
        return;
    }

    const report = `
中文盲文OCR批量处理报告
========================
生成时间: ${new Date().toLocaleString()}
处理文件数: ${state.batchResults.length}
平均准确度: ${(state.batchResults.reduce((sum, r) => sum + r.accuracy, 0) / state.batchResults.length * 100).toFixed(1)}%
总字数: ${state.batchResults.reduce((sum, r) => sum + r.charCount, 0)}

详细结果:
${state.batchResults.map((result, index) => `
第 ${index + 1} 张: ${result.fileName}
识别结果: ${result.chinese}
准确度: ${(result.accuracy * 100).toFixed(1)}%
字数: ${result.charCount}
---
`).join('')}
    `;

    const blob = new Blob([report], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `braille_batch_report_${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
}

console.log('批量处理功能已加载');

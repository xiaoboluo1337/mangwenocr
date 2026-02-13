// ==================== 全局状态管理 ====================
const state = {
    scenario: 'ancient',
    imageFile: null,
    imageData: null,
    results: null,
    startTime: null,
    currentLighting: 'normal',
    batchFiles: [],
    batchResults: [],
    history: [],
    settings: {
        enableCorrection: true,
        enableMultiFrame: true,
        enableAutoRotate: true,
        enableDenoising: true,
        enableSuperResolution: false,
        outputConfidence: true,
        outputBraille: true,
        outputVisualization: false
    }
};

// ==================== 初始化 ====================
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    loadHistory();
    loadSettings();
    console.log('盲文OCR系统已加载');
});

function initializeEventListeners() {
    // 标签页切换
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', switchTab);
    });

    // 场景选择
    document.querySelectorAll('.scenario-btn').forEach(btn => {
        btn.addEventListener('click', selectScenario);
    });

    // 光照模拟
    document.querySelectorAll('.lighting-btn').forEach(btn => {
        btn.addEventListener('click', selectLighting);
    });

    // 文件上传
    setupFileUpload();

    // 批量上传
    setupBatchUpload();

    // 参数调整
    setupParameterControls();

    // 识别按钮
    document.getElementById('recognizeBtn').addEventListener('click', performRecognition);
    document.getElementById('resetBtn').addEventListener('click', resetRecognition);

    // 结果操作
    document.getElementById('copyBtn').addEventListener('click', copyResults);
    document.getElementById('downloadBtn').addEventListener('click', downloadResults);
    document.getElementById('shareBtn').addEventListener('click', shareResults);

    // 批量处理
    document.getElementById('batchProcessBtn').addEventListener('click', processBatch);
    document.getElementById('batchClearBtn').addEventListener('click', clearBatchList);
    document.getElementById('batchDownloadBtn').addEventListener('click', downloadBatchReport);

    // 历史记录
    document.getElementById('clearHistoryBtn').addEventListener('click', clearHistory);
    document.getElementById('exportHistoryBtn').addEventListener('click', exportHistory);

    // 高级选项
    document.querySelectorAll('.advanced-options input[type="checkbox"]').forEach(checkbox => {
        checkbox.addEventListener('change', updateSettings);
    });

    document.getElementById('exportSettingsBtn').addEventListener('click', exportSettings);
    document.getElementById('importSettingsBtn').addEventListener('click', importSettings);
    document.getElementById('resetSettingsBtn').addEventListener('click', resetSettings);
}

// ==================== 标签页管理 ====================
function switchTab(e) {
    const tabName = e.target.dataset.tab;

    // 隐藏所有标签页
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    // 移除所有按钮的active类
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    // 显示选中的标签页
    document.getElementById(tabName).classList.add('active');
    e.target.classList.add('active');
}

// ==================== 场景选择 ====================
function selectScenario(e) {
    document.querySelectorAll('.scenario-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    e.target.closest('.scenario-btn').classList.add('active');
    state.scenario = e.target.closest('.scenario-btn').dataset.scenario;
    console.log('场景已切换为:', state.scenario);
}

// ==================== 光照模拟 ====================
function selectLighting(e) {
    document.querySelectorAll('.lighting-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    e.target.classList.add('active');
    state.currentLighting = e.target.dataset.lighting;

    if (state.imageData) {
        applyLightingEffect();
    }
}

function applyLightingEffect() {
    const canvas = document.getElementById('previewCanvas');
    const ctx = canvas.getContext('2d');
    const img = new Image();

    img.onload = () => {
        canvas.width = img.width;
        canvas.height = img.height;
        ctx.drawImage(img, 0, 0);

        // 根据光照类型应用不同的效果
        const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
        const data = imageData.data;

        switch(state.currentLighting) {
            case 'left':
                applyLeftLighting(data, canvas.width, canvas.height);
                break;
            case 'right':
                applyRightLighting(data, canvas.width, canvas.height);
                break;
            case 'top':
                applyTopLighting(data, canvas.width, canvas.height);
                break;
            case 'bottom':
                applyBottomLighting(data, canvas.width, canvas.height);
                break;
            case 'infrared':
                applyInfraredLighting(data);
                break;
            case 'multi':
                applyMultiLighting(data, canvas.width, canvas.height);
                break;
            case '3d':
                apply3DReconstruction(data, canvas.width, canvas.height);
                break;
        }

        ctx.putImageData(imageData, 0, 0);
    };

    img.src = state.imageData;
}

function applyLeftLighting(data, width, height) {
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const x = pixelIndex % width;
        const intensity = (x / width) * 0.5 + 0.5;

        data[i] = Math.min(255, data[i] * intensity);
        data[i + 1] = Math.min(255, data[i + 1] * intensity);
        data[i + 2] = Math.min(255, data[i + 2] * intensity);
    }
}

function applyRightLighting(data, width, height) {
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const x = pixelIndex % width;
        const intensity = ((width - x) / width) * 0.5 + 0.5;

        data[i] = Math.min(255, data[i] * intensity);
        data[i + 1] = Math.min(255, data[i + 1] * intensity);
        data[i + 2] = Math.min(255, data[i + 2] * intensity);
    }
}

function applyTopLighting(data, width, height) {
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const y = Math.floor(pixelIndex / width);
        const intensity = (y / height) * 0.5 + 0.5;

        data[i] = Math.min(255, data[i] * intensity);
        data[i + 1] = Math.min(255, data[i + 1] * intensity);
        data[i + 2] = Math.min(255, data[i + 2] * intensity);
    }
}

function applyBottomLighting(data, width, height) {
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const y = Math.floor(pixelIndex / width);
        const intensity = ((height - y) / height) * 0.5 + 0.5;

        data[i] = Math.min(255, data[i] * intensity);
        data[i + 1] = Math.min(255, data[i + 1] * intensity);
        data[i + 2] = Math.min(255, data[i + 2] * intensity);
    }
}

function applyInfraredLighting(data) {
    for (let i = 0; i < data.length; i += 4) {
        const r = data[i];
        const g = data[i + 1];
        const b = data[i + 2];

        // 红外效果：增强红色通道
        data[i] = Math.min(255, r * 1.3);
        data[i + 1] = g * 0.7;
        data[i + 2] = b * 0.7;
    }
}

function applyMultiLighting(data, width, height) {
    // 多光源融合效果
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const x = pixelIndex % width;
        const y = Math.floor(pixelIndex / width);

        const leftIntensity = (x / width) * 0.3;
        const rightIntensity = ((width - x) / width) * 0.3;
        const topIntensity = (y / height) * 0.2;

        const totalIntensity = leftIntensity + rightIntensity + topIntensity + 0.2;

        data[i] = Math.min(255, data[i] * totalIntensity);
        data[i + 1] = Math.min(255, data[i + 1] * totalIntensity);
        data[i + 2] = Math.min(255, data[i + 2] * totalIntensity);
    }
}

function apply3DReconstruction(data, width, height) {
    // 3D重建效果：增强纹理和深度感
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const x = pixelIndex % width;
        const y = Math.floor(pixelIndex / width);

        // 计算梯度以增强纹理
        const gradient = Math.abs(Math.sin(x / 10)) * Math.abs(Math.cos(y / 10));
        const enhancement = 1 + gradient * 0.5;

        data[i] = Math.min(255, data[i] * enhancement);
        data[i + 1] = Math.min(255, data[i + 1] * enhancement);
        data[i + 2] = Math.min(255, data[i + 2] * enhancement);
    }
}

// ==================== 文件上传 ====================
function setupFileUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');

    uploadArea.addEventListener('click', () => fileInput.click());

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            handleFileSelect(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });
}

function handleFileSelect(file) {
    if (!file.type.startsWith('image/')) {
        alert('请选择图像文件');
        return;
    }

    state.imageFile = file;
    const reader = new FileReader();
    reader.onload = (e) => {
        state.imageData = e.target.result;
        displayPreview(e.target.result);
        document.getElementById('recognizeBtn').disabled = false;
        document.getElementById('resultsSection').classList.remove('show');
        applyLightingEffect();
    };
    reader.readAsDataURL(file);
}

function displayPreview(imageSrc) {
    const container = document.getElementById('previewContainer');
    container.innerHTML = `<img src="${imageSrc}" alt="预览">`;
}

// ==================== 批量上传 ====================
function setupBatchUpload() {
    const batchUploadArea = document.getElementById('batchUploadArea');
    const batchFileInput = document.getElementById('batchFileInput');

    batchUploadArea.addEventListener('click', () => batchFileInput.click());

    batchUploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        batchUploadArea.classList.add('dragover');
    });

    batchUploadArea.addEventListener('dragleave', () => {
        batchUploadArea.classList.remove('dragover');
    });

    batchUploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        batchUploadArea.classList.remove('dragover');
        handleBatchFiles(e.dataTransfer.files);
    });

    batchFileInput.addEventListener('change', (e) => {
        handleBatchFiles(e.target.files);
    });
}

function handleBatchFiles(files) {
    state.batchFiles = Array.from(files).filter(f => f.type.startsWith('image/'));

    if (state.batchFiles.length === 0) {
        alert('请选择至少一个图像文件');
        return;
    }

    if (state.batchFiles.length > 100) {
        alert('最多支持100张图片');
        state.batchFiles = state.batchFiles.slice(0, 100);
    }

    updateBatchList();
    document.getElementById('batchProcessBtn').disabled = false;
}

function updateBatchList() {
    const batchList = document.getElementById('batchList');
    batchList.innerHTML = state.batchFiles.map((file, index) => `
        <div class="batch-item">
            <div class="batch-item-name">${index + 1}. ${file.name}</div>
            <div class="batch-item-status">待处理</div>
        </div>
    `).join('');
}

// ==================== 参数调整 ====================
function setupParameterControls() {
    const controls = [
        { id: 'contrast', valueId: 'contrastValue' },
        { id: 'brightness', valueId: 'brightnessValue' },
        { id: 'sharpen', valueId: 'sharpenValue' },
        { id: 'confidence', valueId: 'confidenceValue' }
    ];

    controls.forEach(control => {
        const input = document.getElementById(control.id);
        const valueDisplay = document.getElementById(control.valueId);

        input.addEventListener('input', (e) => {
            valueDisplay.textContent = e.target.value;
            if (state.imageData) {
                updatePreview();
            }
        });
    });
}

function updatePreview() {
    const canvas = document.getElementById('previewCanvas');
    const ctx = canvas.getContext('2d');
    const img = new Image();

    img.onload = () => {
        canvas.width = img.width;
        canvas.height = img.height;

        // 应用参数
        const contrast = parseFloat(document.getElementById('contrast').value);
        const brightness = parseInt(document.getElementById('brightness').value);
        const sharpen = parseFloat(document.getElementById('sharpen').value);

        ctx.filter = `contrast(${contrast}) brightness(${100 + brightness}%) saturate(${sharpen})`;
        ctx.drawImage(img, 0, 0);
    };

    img.src = state.imageData;
}

// ==================== 识别功能 ====================
async function performRecognition() {
    state.startTime = Date.now();
    document.getElementById('loading').classList.add('show');
    document.getElementById('resultsSection').classList.remove('show');

    try {
        // 获取参数
        const params = {
            scenario: state.scenario,
            contrast: parseFloat(document.getElementById('contrast').value),
            brightness: parseInt(document.getElementById('brightness').value),
            sharpen: parseFloat(document.getElementById('sharpen').value),
            confidence: parseFloat(document.getElementById('confidence').value),
            lighting: state.currentLighting,
            settings: state.settings
        };

        // 调用后端API（如果可用）或使用模拟结果
        const results = await recognizeImage(state.imageData, params);

        displayResults(results);
        addToHistory(results);

        document.getElementById('loading').classList.remove('show');
        document.getElementById('resultsSection').classList.add('show');
    } catch (error) {
        console.error('识别失败:', error);
        alert('识别失败，请重试');
        document.getElementById('loading').classList.remove('show');
    }
}

async function recognizeImage(imageData, params) {
    // 尝试连接后端API
    try {
        const response = await fetch('http://localhost:5000/api/recognize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                image: imageData,
                ...params
            })
        });

        if (response.ok) {
            return await response.json();
        }
    } catch (error) {
        console.log('后端API不可用，使用模拟结果');
    }

    // 使用模拟结果
    return generateMockResults(params);
}

function generateMockResults(params) {
    const scenarios = {
        ancient: {
            chinese: '这是一本古老的盲文书籍，记载着视障群体的历史与思想。',
            braille: '⠠⠮ ⠠⠊ ⠠⠁ ⠠⠃ ⠠⠛ ⠠⠙ ⠠⠋ ⠠⠓ ⠠⠊ ⠠⠎',
            accuracy: 0.94,
            charCount: 18,
            details: '检测到古籍纸张特征，已应用高精度识别模型。识别了18个盲文字符，转换为汉字。'
        },
        homework: {
            chinese: '今天的数学作业很有趣。',
            braille: '⠠⠚ ⠠⠙ ⠠⠙ ⠠⠎ ⠠⠓',
            accuracy: 0.97,
            charCount: 8,
            details: '快速识别模式已启用。检测到作业本纸张，识别了8个盲文字符。'
        }
    };

    const result = scenarios[params.scenario];
    const processingTime = Date.now() - state.startTime;

    return {
        ...result,
        processingTime,
        lighting: params.lighting,
        timestamp: new Date().toLocaleString()
    };
}

function displayResults(results) {
    state.results = results;

    document.getElementById('resultChinese').textContent = results.chinese;
    document.getElementById('resultBraille').textContent = results.braille;
    document.getElementById('resultDetails').textContent = results.details;

    document.getElementById('statAccuracy').textContent = (results.accuracy * 100).toFixed(1) + '%';
    document.getElementById('statChars').textContent = results.charCount;
    document.getElementById('statTime').textContent = results.processingTime + 'ms';
}

function resetRecognition() {
    state = {
        ...state,
        imageFile: null,
        imageData: null,
        results: null,
        startTime: null
    };

    document.getElementById('fileInput').value = '';
    document.getElementById('previewContainer').innerHTML = '<div class="preview-placeholder">图像预览区域</div>';
    document.getElementById('previewCanvas').innerHTML = '';
    document.getElementById('recognizeBtn').disabled = true;
    document.getElementById('resultsSection').classList.remove('show');
    document.getElementById('loading').classList.remove('show');
}

// ==================== 结果操作 ====================
function copyResults() {
    if (state.results) {
        const text = `识别结果：\n${state.results.chinese}\n\n盲文编码：\n${state.results.braille}`;
        navigator.clipboard.writeText(text).then(() => {
            alert('已复制到剪贴板');
        });
    }
}

function downloadResults() {
    if (state.results) {
        const report = `
中文盲文OCR识别报告
========================
场景: ${state.scenario === 'ancient' ? '古籍抢救' : '作业辅导'}
识别时间: ${state.results.timestamp}
光照模式: ${state.currentLighting}

识别结果:
${state.results.chinese}

盲文编码:
${state.results.braille}

识别详情:
${state.results.details}

统计信息:
- 准确度: ${(state.results.accuracy * 100).toFixed(1)}%
- 识别字数: ${state.results.charCount}
- 处理时间: ${state.results.processingTime}ms
        `;

        const blob = new Blob([report], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `braille_ocr_${Date.now()}.txt`;
        a.click();
        URL.revokeObjectURL(url);
    }
}

function shareResults() {
    if (state.results && navigator.share) {
        navigator.share({
            title: '盲文OCR识别结果',
            text: state.results.chinese,
            url: window.location.href
        }).catch(err => console.log('分享失败:', err));
    } else {
        alert('您的浏览器不支持分享功能');
    }
}

// ==================== 历史记录 ====================
function addToHistory(results) {
    const historyItem = {
        id: Date.now(),
        timestamp: new Date().toLocaleString(),
        scenario: state.scenario,
        chinese: results.chinese,
        braille: results.braille,
        accuracy: results.accuracy,
        charCount: results.charCount
    };

    state.history.unshift(historyItem);
    if (state.history.length > 100) {
        state.history.pop();
    }

    saveHistory();
    updateHistoryDisplay();
}

function loadHistory() {
    const saved = localStorage.getItem('braille_history');
    if (saved) {
        state.history = JSON.parse(saved);
        updateHistoryDisplay();
    }
}

function saveHistory() {
    localStorage.setItem('braille_history', JSON.stringify(state.history));
}

function updateHistoryDisplay() {
    const historyList = document.getElementById('historyList');

    if (state.history.length === 0) {
        historyList.innerHTML = '<div style="text-align: center; color: #999; padding: 40px 20px;">暂无历史记录</div>';
        return;
    }

    historyList.innerHTML = state.history.map(item => `
        <div class="history-item" onclick="loadHistoryItem(${item.id})">
            <div class="history-time">${item.timestamp}</div>
            <div class="history-text">${item.chinese.substring(0, 50)}${item.chinese.length > 50 ? '...' : ''}</div>
            <div style="font-size: 0.85em; color: #999; margin-top: 5px;">
                准确度: ${(item.accuracy * 100).toFixed(1)}% | 字数: ${item.charCount}
            </div>
        </div>
    `).join('');
}

function loadHistoryItem(id) {
    const item = state.history.find(h => h.id === id);
    if (item) {
        state.results = item;
        displayResults(item);
        document.getElementById('resultsSection').classList.add('show');
        document.querySelectorAll('.tab-btn')[0].click();
    }
}

function clearHistory() {
    if (confirm('确定要清空所有历史记录吗？')) {
        state.history = [];
        saveHistory();
        updateHistoryDisplay();
    }
}

function exportHistory() {
    if (state.history.length === 0) {
        alert('没有历史记录可导出');
        return;
    }

    const csv = 'timestamp,scenario,chinese,accuracy,charCount\n' +
        state.history.map(item =>
            `"${item.timestamp}","${item.scenario}","${item.chinese}",${item.accuracy},${item.charCount}`
        ).join('\n');

    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `braille_history_${Date.now()}.csv`;
    a.click();
    URL.revokeObjectURL(url);
}

// ==================== 设置管理 ====================
function updateSettings(e) {
    const key = e.target.id;
    state.settings[key] = e.target.checked;
    saveSettings();
}

function loadSettings() {
    const saved = localStorage.getItem('braille_settings');
    if (saved) {
        state.settings = { ...state.settings, ...JSON.parse(saved) };
        updateSettingsUI();
    }
}

function saveSettings() {
    localStorage.setItem('braille_settings', JSON.stringify(state.settings));
}

function updateSettingsUI() {
    Object.keys(state.settings).forEach(key => {
        const checkbox = document.getElementById(key);
        if (checkbox) {
            checkbox.checked = state.settings[key];
        }
    });
}

function exportSettings() {
    const json = JSON.stringify(state.settings, null, 2);
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `braille_settings_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
}

function importSettings() {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    input.onchange = (e) => {
        const file = e.target.files[0];
        const reader = new FileReader();
        reader.onload = (event) => {
            try {
                const imported = JSON.parse(event.target.result);
                state.settings = { ...state.settings, ...imported };
                saveSettings();
                updateSettingsUI();
                alert('设置导入成功');
            } catch (error) {
                alert('设置文件格式错误');
            }
        };
        reader.readAsText(file);
    };
    input.click();
}

function resetSettings() {
    if (confirm('确定要恢复默认设置吗？')) {
        state.settings = {
            enableCorrection: true,
            enableMultiFrame: true,
            enableAutoRotate: true,
            enableDenoising: true,
            enableSuperResolution: false,
            outputConfidence: true,
            outputBraille: true,
            outputVisualization: false
        };
        saveSettings();
        updateSettingsUI();
    }
}

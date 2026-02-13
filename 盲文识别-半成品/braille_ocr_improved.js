// ==================== 改进的识别功能 ====================
// 替换原来的 generateMockResults 函数

async function recognizeImage(imageData, params) {
    """真实的图像识别函数"""
    try {
        // 尝试连接后端API
        const response = await fetch('http://localhost:5000/api/recognize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                image: imageData,
                scenario: params.scenario,
                contrast: params.contrast,
                brightness: params.brightness,
                sharpen: params.sharpen,
                confidence: params.confidence,
                lighting: params.lighting,
                settings: params.settings
            }),
            timeout: 30000
        });

        if (response.ok) {
            const result = await response.json();
            console.log('后端识别结果:', result);
            return result;
        } else {
            console.error('后端返回错误:', response.status);
            return null;
        }
    } catch (error) {
        console.error('后端API调用失败:', error);
        return null;
    }
}

async function performRecognition() {
    """改进的识别函数"""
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

        // 调用真实的识别函数
        let results = await recognizeImage(state.imageData, params);

        // 如果后端失败，显示错误信息
        if (!results) {
            document.getElementById('loading').classList.remove('show');
            alert('识别失败：无法连接到后端服务器。\n\n请确保：\n1. Flask服务器已启动\n2. 运行命令：python app_real.py\n3. 服务器地址：http://localhost:5000');
            return;
        }

        // 添加处理时间
        results.processingTime = Date.now() - state.startTime;
        results.timestamp = new Date().toLocaleString();

        displayResults(results);
        addToHistory(results);

        document.getElementById('loading').classList.remove('show');
        document.getElementById('resultsSection').classList.add('show');
    } catch (error) {
        console.error('识别失败:', error);
        document.getElementById('loading').classList.remove('show');
        alert('识别失败：' + error.message);
    }
}

// ==================== 改进的预览功能 ====================

async function updatePreview() {
    """改进的实时预览函数"""
    if (!state.imageData) return;

    const canvas = document.getElementById('previewCanvas');
    const ctx = canvas.getContext('2d');
    const img = new Image();

    img.onload = () => {
        canvas.width = img.width;
        canvas.height = img.height;

        // 获取参数
        const contrast = parseFloat(document.getElementById('contrast').value);
        const brightness = parseInt(document.getElementById('brightness').value);
        const sharpen = parseFloat(document.getElementById('sharpen').value);

        // 应用滤镜
        ctx.filter = `contrast(${contrast}) brightness(${100 + brightness}%) saturate(${sharpen})`;
        ctx.drawImage(img, 0, 0);

        // 如果启用了光照效果，应用光照
        if (state.currentLighting !== 'normal') {
            applyLightingEffectToCanvas(canvas, state.currentLighting);
        }
    };

    img.src = state.imageData;
}

function applyLightingEffectToCanvas(canvas, lightingType) {
    """在Canvas上应用光照效果"""
    const ctx = canvas.getContext('2d');
    const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
    const data = imageData.data;

    switch(lightingType) {
        case 'left':
            applyLeftLightingToData(data, canvas.width, canvas.height);
            break;
        case 'right':
            applyRightLightingToData(data, canvas.width, canvas.height);
            break;
        case 'top':
            applyTopLightingToData(data, canvas.width, canvas.height);
            break;
        case 'bottom':
            applyBottomLightingToData(data, canvas.width, canvas.height);
            break;
        case 'infrared':
            applyInfraredLightingToData(data);
            break;
        case 'multi':
            applyMultiLightingToData(data, canvas.width, canvas.height);
            break;
        case '3d':
            apply3DReconstructionToData(data, canvas.width, canvas.height);
            break;
    }

    ctx.putImageData(imageData, 0, 0);
}

function applyLeftLightingToData(data, width, height) {
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const x = pixelIndex % width;
        const intensity = (x / width) * 0.5 + 0.5;

        data[i] = Math.min(255, data[i] * intensity);
        data[i + 1] = Math.min(255, data[i + 1] * intensity);
        data[i + 2] = Math.min(255, data[i + 2] * intensity);
    }
}

function applyRightLightingToData(data, width, height) {
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const x = pixelIndex % width;
        const intensity = ((width - x) / width) * 0.5 + 0.5;

        data[i] = Math.min(255, data[i] * intensity);
        data[i + 1] = Math.min(255, data[i + 1] * intensity);
        data[i + 2] = Math.min(255, data[i + 2] * intensity);
    }
}

function applyTopLightingToData(data, width, height) {
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const y = Math.floor(pixelIndex / width);
        const intensity = (y / height) * 0.5 + 0.5;

        data[i] = Math.min(255, data[i] * intensity);
        data[i + 1] = Math.min(255, data[i + 1] * intensity);
        data[i + 2] = Math.min(255, data[i + 2] * intensity);
    }
}

function applyBottomLightingToData(data, width, height) {
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const y = Math.floor(pixelIndex / width);
        const intensity = ((height - y) / height) * 0.5 + 0.5;

        data[i] = Math.min(255, data[i] * intensity);
        data[i + 1] = Math.min(255, data[i + 1] * intensity);
        data[i + 2] = Math.min(255, data[i + 2] * intensity);
    }
}

function applyInfraredLightingToData(data) {
    for (let i = 0; i < data.length; i += 4) {
        const r = data[i];
        const g = data[i + 1];
        const b = data[i + 2];

        data[i] = Math.min(255, r * 1.3);
        data[i + 1] = g * 0.7;
        data[i + 2] = b * 0.7;
    }
}

function applyMultiLightingToData(data, width, height) {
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

function apply3DReconstructionToData(data, width, height) {
    for (let i = 0; i < data.length; i += 4) {
        const pixelIndex = i / 4;
        const x = pixelIndex % width;
        const y = Math.floor(pixelIndex / width);

        const gradient = Math.abs(Math.sin(x / 10)) * Math.abs(Math.cos(y / 10));
        const enhancement = 1 + gradient * 0.5;

        data[i] = Math.min(255, data[i] * enhancement);
        data[i + 1] = Math.min(255, data[i + 1] * enhancement);
        data[i + 2] = Math.min(255, data[i + 2] * enhancement);
    }
}

// ==================== 改进的参数控制 ====================

function setupParameterControls() {
    """改进的参数控制设置"""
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

// ==================== 改进的结果显示 ====================

function displayResults(results) {
    """改进的结果显示函数"""
    state.results = results;

    // 显示识别结果
    document.getElementById('resultChinese').textContent = results.chinese || '识别失败';
    document.getElementById('resultBraille').textContent = results.braille || '-';
    document.getElementById('resultDetails').textContent = results.details || '-';

    // 显示统计信息
    document.getElementById('statAccuracy').textContent = (results.accuracy * 100).toFixed(1) + '%';
    document.getElementById('statChars').textContent = results.charCount || 0;
    document.getElementById('statTime').textContent = results.processingTime + 'ms';

    // 如果有字符详情，显示详细信息
    if (results.characters && results.characters.length > 0) {
        const detailsHtml = results.characters.map((char, idx) => `
            <div style="margin-top: 10px; padding: 10px; background: #f5f5f5; border-radius: 5px;">
                <strong>第${idx + 1}个字符：</strong> ${char.char}
                <br/>置信度：${(char.confidence * 100).toFixed(1)}%
                <br/>点阵：${char.pattern.join('')}
            </div>
        `).join('');

        const resultDetails = document.getElementById('resultDetails');
        resultDetails.innerHTML = results.details + detailsHtml;
    }
}

console.log('改进的识别功能已加载');

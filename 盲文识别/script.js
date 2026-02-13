// 盲文字符映射表
const brailleMap = {
    'a': '⠁', 'b': '⠃', 'c': '⠉', 'd': '⠙', 'e': '⠑',
    'f': '⠋', 'g': '⠛', 'h': '⠓', 'i': '⠊', 'j': '⠚',
    'k': '⠅', 'l': '⠇', 'm': '⠍', 'n': '⠝', 'o': '⠕',
    'p': '⠏', 'q': '⠟', 'r': '⠗', 's': '⠎', 't': '⠞',
    'u': '⠥', 'v': '⠧', 'w': '⠺', 'x': '⠭', 'y': '⠽', 'z': '⠵',
    '0': '⠼', '1': '⠼', '2': '⠼', '3': '⠼', '4': '⠼',
    '5': '⠼', '6': '⠼', '7': '⠼', '8': '⠼', '9': '⠼',
    '.': '⠲', ',': '⠂', '!': '⠖', '?': '⠦', ';': '⠆',
    ':': '⠒', '-': '⠤', "'": '⠄', '"': '⠐⠂', ' ': ' ',
    '\n': '\n'
};

// 反向映射（盲文转文字）
const reverseBrailleMap = {};
for (let [key, value] of Object.entries(brailleMap)) {
    reverseBrailleMap[value] = key;
}

// 中文盲文直接映射表（中国盲文）
const chineseBrailleMap = {
    // 声母
    'b': '⠃', 'p': '⠋', 'm': '⠍', 'f': '⠃',
    'd': '⠙', 't': '⠞', 'n': '⠝', 'l': '⠇',
    'g': '⠛', 'k': '⠅', 'h': '⠓',
    'j': '⠚', 'q': '⠟', 'x': '⠭',
    'zh': '⠾', 'ch': '⠹', 'sh': '⠱',
    'r': '⠗', 'z': '⠵', 'c': '⠉', 's': '⠎',
    'y': '⠽', 'w': '⠺',

    // 韵母（单韵母）
    'a': '⠁', 'o': '⠕', 'e': '⠑', 'i': '⠊', 'u': '⠥', 'v': '⠧', 'ü': '⠧',

    // 复韵母
    'ai': '⠁⠊', 'ei': '⠑⠊', 'ui': '⠥⠊',
    'ao': '⠁⠕', 'ou': '⠕⠥', 'iu': '⠊⠥',
    'ie': '⠊⠑', 've': '⠧⠑', 'üe': '⠧⠑',
    'er': '⠑⠗',

    // 鼻韵母
    'an': '⠁⠝', 'en': '⠑⠝', 'in': '⠊⠝', 'un': '⠥⠝', 'vn': '⠧⠝',
    'ang': '⠁⠝⠣', 'eng': '⠑⠝⠣', 'ing': '⠊⠝⠣', 'ong': '⠕⠝⠣',

    // 数字（使用数字符号⠼）
    '0': '⠼⠚', '1': '⠼⠁', '2': '⠼⠃', '3': '⠼⠉', '4': '⠼⠙',
    '5': '⠼⠑', '6': '⠼⠋', '7': '⠼⠛', '8': '⠼⠓', '9': '⠼⠊',

    // 标点符号
    '。': '⠲', '，': '⠂', '、': '⠂', '；': '⠆', '：': '⠒',
    '？': '⠦', '！': '⠖', '（': '⠐⠣', '）': '⠣⠄',
    '《': '⠐⠣', '》': '⠣⠄', '“': '⠐⠂', '”': '⠂⠄',
    '‘': '⠄', '’': '⠄', '——': '⠤⠤', '…': '⠲⠲⠲',
    '.': '⠲', ',': '⠂', '!': '⠖', '?': '⠦', ';': '⠆',
    ':': '⠒', '-': '⠤', "'": '⠄', '"': '⠐⠂',
    ' ': ' ', '\n': '\n',

    // 常用中文词组
    '的': '⠙', '了': '⠇', '是': '⠱', '在': '⠵', '我': '⠾',
    '有': '⠽', '和': '⠓', '就': '⠚', '不': '⠃', '人': '⠗',
    '都': '⠙', '一': '⠁', '个': '⠛', '上': '⠱', '也': '⠑',
    '很': '⠓', '到': '⠞', '说': '⠱', '要': '⠽', '去': '⠅',
    '你': '⠝', '会': '⠓', '着': '⠾', '没有': '⠍⠾',
    '看': '⠅', '好': '⠓', '自己': '⠵⠊⠾',
};

// 中文盲文反向映射
const reverseChineseBrailleMap = {};
for (let [key, value] of Object.entries(chineseBrailleMap)) {
    if (Array.isArray(value)) {
        for (let v of value) {
            reverseChineseBrailleMap[v] = key;
        }
    } else {
        reverseChineseBrailleMap[value] = key;
    }
}

// 盲文6点制布局定义
// 盲文单元格有6个位置:
// 1 4
// 2 5
// 3 6
const BRAILLE_PATTERNS = {
    // 基础字母 (只使用前3行)
    '⠁': '1',      // a: 点1
    '⠃': '12',     // b: 点1,2
    '⠉': '14',     // c: 点1,4
    '⠙': '145',    // d: 点1,4,5
    '⠑': '15',     // e: 点1,5
    '⠋': '124',    // f: 点1,2,4
    '⠛': '1245',   // g: 点1,2,4,5
    '⠓': '125',    // h: 点1,2,5
    '⠊': '24',     // i: 点2,4
    '⠚': '245',    // j: 点2,4,5
    '⠅': '13',     // k: 点1,3
    '⠇': '123',    // l: 点1,2,3
    '⠍': '134',    // m: 点1,3,4
    '⠝': '1345',   // n: 点1,3,4,5
    '⠕': '135',    // o: 点1,3,5
    '⠏': '1234',   // p: 点1,2,3,4
    '⠟': '12345',  // q: 点1,2,3,4,5
    '⠗': '1235',   // r: 点1,2,3,5
    '⠎': '234',    // s: 点2,3,4
    '⠞': '2345',   // t: 点2,3,4,5
    '⠥': '136',    // u: 点1,3,6
    '⠧': '1236',   // v: 点1,2,3,6
    '⠺': '2456',   // w: 点2,4,5,6
    '⠭': '1346',   // x: 点1,3,4,6
    '⠽': '13456',  // y: 点1,3,4,5,6
    '⠵': '1356',   // z: 点1,3,5,6

    // 数字前缀
    '⠼': '3456',   // 数字符号

    // 标点
    '⠲': '26',     // .
    '⠂': '2',      // ,
    '⠖': '235',    // !
    '⠦': '236',    // ?
    '⠆': '23',     // ;
    '⠒': '25',     // :
    '⠤': '36',     // -
    '⠄': '3',      // '
    '⠐⠂': '35',   // "
};

// 点位到数字映射
const DOT_TO_NUM = { '1': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6 };

// 反向查找：从点阵模式到字符
function getCharFromPattern(pattern) {
    for (let [char, pat] of Object.entries(BRAILLE_PATTERNS)) {
        if (pat === pattern) return char;
    }
    return null;
}

// 检测盲文点阵的模式
function getBraillePattern(dots, dotSize, dotGap) {
    if (dots.length === 0) return '';

    // 计算盲文单元格的典型尺寸
    const cellWidth = dotGap * 2 + dotSize;
    const cellHeight = dotSize * 3 + dotGap * 2;

    // 按位置分组点
    const groups = {};

    for (let dot of dots) {
        // 计算这个点属于哪个盲文单元格
        const cellX = Math.floor(dot.x / cellWidth);
        const cellY = Math.floor(dot.y / cellHeight);

        const key = `${cellX},${cellY}`;

        if (!groups[key]) groups[key] = [];
        groups[key].push(dot);
    }

    // 找到包含最多点的组（主要单元格）
    let mainCellKey = null;
    let maxDots = 0;

    for (let [key, groupDots] of Object.entries(groups)) {
        if (groupDots.length > maxDots) {
            maxDots = groupDots.length;
            mainCellKey = key;
        }
    }

    if (!mainCellKey || maxDots < 1) return '';

    // 分析主单元格中的点位模式
    const cellDots = groups[mainCellKey];

    // 计算单元格的基准点
    const minX = Math.min(...cellDots.map(d => d.x));
    const minY = Math.min(...cellDots.map(d => d.y));
    const maxX = Math.max(...cellDots.map(d => d.x));
    const maxY = Math.max(...cellDots.map(d => d.y));

    // 计算点的相对位置来判断是哪个位置
    const pattern = [];

    for (let dot of cellDots) {
        const relX = (dot.x - minX) / (maxX - minX || 1);
        const relY = (dot.y - minY) / (maxY - minY || 1);

        // 判断点的位置
        if (relX < 0.5) {
            // 左列
            if (relY < 0.33) pattern.push('1');
            else if (relY < 0.66) pattern.push('2');
            else pattern.push('3');
        } else {
            // 右列
            if (relY < 0.33) pattern.push('4');
            else if (relY < 0.66) pattern.push('5');
            else pattern.push('6');
        }
    }

    return pattern.sort().join('');
}

// 分析整行盲文，识别所有字符
function analyzeBrailleLine(dots, width, height) {
    if (dots.length === 0) return '';

    const dotSizes = dots.map(d => d.size);
    const avgDotSize = dotSizes.reduce((a, b) => a + b, 0) / dotSizes.length;

    // 计算点之间的典型距离
    const distances = [];
    for (let i = 0; i < Math.min(dots.length, 20); i++) {
        for (let j = i + 1; j < Math.min(dots.length, 20); j++) {
            const dx = dots[i].x - dots[j].x;
            const dy = dots[i].y - dots[j].y;
            distances.push(Math.sqrt(dx * dx + dy * dy));
        }
    }
    const avgDist = distances.length > 0
        ? distances.reduce((a, b) => a + b, 0) / distances.length
        : avgDotSize * 3;

    const dotGap = avgDist / 3;

    // 按行分组点
    const rowThreshold = avgDotSize * 2;
    const rows = [];

    for (let dot of dots) {
        let foundRow = false;
        for (let row of rows) {
            if (Math.abs(dot.y - row.y) < rowThreshold) {
                row.dots.push(dot);
                row.y = row.dots.reduce((s, d) => s + d.y, 0) / row.dots.length;
                foundRow = true;
                break;
            }
        }
        if (!foundRow) {
            rows.push({ y: dot.y, dots: [dot] });
        }
    }

    // 只处理主要行
    if (rows.length === 0) return '';

    // 找到最密集的行（通常是盲文行）
    rows.sort((a, b) => b.dots.length - a.dots.length);
    const mainRow = rows[0];
    const mainDots = mainRow.dots;

    // 计算盲文单元格的宽度
    mainDots.sort((a, b) => a.x - b.x);

    // 识别每个盲文单元格
    let result = '';
    const cellWidth = avgDist * 2;

    for (let i = 0; i < mainDots.length; ) {
        const startX = mainDots[i].x;
        let cellDots = [];

        // 收集同一单元格的所有点
        for (let j = i; j < mainDots.length; j++) {
            if (mainDots[j].x - startX < cellWidth * 1.5) {
                cellDots.push(mainDots[j]);
            } else {
                break;
            }
        }

        // 分析这个单元格的模式
        if (cellDots.length >= 1 && cellDots.length <= 6) {
            // 计算点的相对位置
            const minX = Math.min(...cellDots.map(d => d.x));
            const minY = Math.min(...cellDots.map(d => d.y));
            const maxX = Math.max(...cellDots.map(d => d.x));
            const maxY = Math.max(...cellDots.map(d => d.y));

            const pattern = [];

            for (let dot of cellDots) {
                const relX = (dot.x - minX) / (maxX - minX || 1);
                const relY = (dot.y - minY) / (maxY - minY || 1);

                if (relX < 0.5) {
                    if (relY < 0.33) pattern.push('1');
                    else if (relY < 0.66) pattern.push('2');
                    else pattern.push('3');
                } else {
                    if (relY < 0.33) pattern.push('4');
                    else if (relY < 0.66) pattern.push('5');
                    else pattern.push('6');
                }
            }

            const patternStr = pattern.sort().join('');

            // 查找对应的字符
            let char = '';
            for (let [brailleChar, pat] of Object.entries(BRAILLE_PATTERNS)) {
                if (pat === patternStr) {
                    char = brailleChar;
                    break;
                }
            }

            if (char) {
                result += char;
            }
        }

        i += cellDots.length;
    }

    return result;
}

// 盲文图像识别（核心函数）
async function recognizeBrailleImage(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = function(e) {
            const img = new Image();
            img.onload = function() {
                const canvas = document.createElement('canvas');
                const ctx = canvas.getContext('2d');

                // 缩放图片以提高处理速度
                const maxSize = 1000;
                let width = img.width;
                let height = img.height;

                if (width > maxSize || height > maxSize) {
                    if (width > height) {
                        height = Math.round(height * maxSize / width);
                        width = maxSize;
                    } else {
                        width = Math.round(width * maxSize / height);
                        height = maxSize;
                    }
                }

                canvas.width = width;
                canvas.height = height;
                ctx.drawImage(img, 0, 0, width, height);

                // 获取图像数据
                const imageData = ctx.getImageData(0, 0, width, height);
                const data = imageData.data;

                // 转换为灰度
                const gray = new Uint8ClampedArray(width * height);
                for (let i = 0; i < data.length; i += 4) {
                    gray[i / 4] = data[i] * 0.299 + data[i + 1] * 0.587 + data[i + 2] * 0.114;
                }

                // 高斯模糊去噪
                const blurred = gaussianBlur(gray, width, height, 1);

                // 自适应阈值二值化
                const binary = adaptiveThreshold(blurred, width, height, 31, 10);

                // 检测盲文点
                const dots = detectBrailleDotsNew(binary, width, height);

                console.log(`检测到 ${dots.length} 个盲文点`);

                if (dots.length === 0) {
                    resolve({ text: '', error: '未检测到盲文点' });
                    return;
                }

                // 分析盲文并转换为字符
                let brailleText = analyzeBrailleLine(dots, width, height);

                // 如果没有识别到，尝试简单模式匹配
                if (!brailleText) {
                    const avgDotSize = dots.reduce((s, d) => s + d.size, 0) / dots.length;
                    const avgGap = Math.sqrt(width * height / dots.length);

                    for (let dot of dots) {
                        const pattern = getBraillePattern([dot], avgDotSize, avgGap);
                        const char = getCharFromPattern(pattern);
                        if (char) brailleText += char;
                    }
                }

                resolve({ text: brailleText, dots: dots.length });
            };
            img.onerror = () => reject(new Error('图片加载失败'));
            img.src = e.target.result;
        };
        reader.onerror = () => reject(new Error('文件读取失败'));
        reader.readAsDataURL(file);
    });
}

// 高斯模糊
function gaussianBlur(data, width, height, radius) {
    const result = new Uint8ClampedArray(data.length);
    const kernel = [];
    const size = radius * 2 + 1;
    let sum = 0;

    for (let i = 0; i < size; i++) {
        const x = i - radius;
        kernel.push(Math.exp(-x * x / (2 * radius * radius)));
    }
    sum = kernel.reduce((a, b) => a + b, 0);

    // 水平模糊
    const temp = new Uint8ClampedArray(data.length);
    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            let val = 0;
            for (let k = -radius; k <= radius; k++) {
                const nx = Math.min(Math.max(x + k, 0), width - 1);
                val += data[y * width + nx] * kernel[k + radius];
            }
            temp[y * width + x] = val / sum;
        }
    }

    // 垂直模糊
    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            let val = 0;
            for (let k = -radius; k <= radius; k++) {
                const ny = Math.min(Math.max(y + k, 0), height - 1);
                val += temp[ny * width + x] * kernel[k + radius];
            }
            result[y * width + x] = val / sum;
        }
    }

    return result;
}

// 改进的盲文点检测
function detectBrailleDotsNew(binaryData, width, height) {
    const dots = [];
    const visited = new Uint8Array(width * height);

    const minDotSize = 3;
    const maxDotSize = Math.max(width, height) / 15;

    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            const idx = y * width + x;

            // 盲文点是黑色的（二值化后为0）
            if (binaryData[idx] === 0 && !visited[idx]) {
                const blob = floodFillNew(binaryData, visited, width, height, x, y);

                if (blob.pixels.length >= minDotSize && blob.pixels.length <= maxDotSize) {
                    // 计算圆形度（盲文点接近圆形）
                    const circularity = calculateCircularity(blob, width);

                    if (circularity > 0.5) {
                        dots.push({
                            x: blob.centerX,
                            y: blob.centerY,
                            size: blob.pixels.length
                        });
                    }
                }
            }
        }
    }

    return dots;
}

// 洪水填充算法（新版本）
function floodFillNew(binaryData, visited, width, height, startX, startY) {
    const pixels = [];
    const queue = [{ x: startX, y: startY }];
    let sumX = 0, sumY = 0;

    while (queue.length > 0) {
        const { x, y } = queue.shift();
        const idx = y * width + x;

        if (x < 0 || x >= width || y < 0 || y >= height) continue;
        if (visited[idx] || binaryData[idx] !== 0) continue;

        visited[idx] = 1;
        pixels.push({ x, y });
        sumX += x;
        sumY += y;

        queue.push({ x: x + 1, y });
        queue.push({ x: x - 1, y });
        queue.push({ x, y: y + 1 });
        queue.push({ x, y: y - 1 });
    }

    return {
        pixels,
        centerX: Math.round(sumX / pixels.length),
        centerY: Math.round(sumY / pixels.length)
    };
}

// 计算圆形度
function calculateCircularity(blob, width) {
    if (blob.pixels.length < 3) return 0;

    let minX = Infinity, maxX = -Infinity;
    let minY = Infinity, maxY = -Infinity;

    for (let p of blob.pixels) {
        if (p.x < minX) minX = p.x;
        if (p.x > maxX) maxX = p.x;
        if (p.y < minY) minY = p.y;
        if (p.y > maxY) maxY = p.y;
    }

    const area = blob.pixels.length;
    const perimeter = blob.pixels.length; // 简化计算
    const equivalentRadius = Math.sqrt(area / Math.PI);

    return equivalentRadius > 0 ? Math.min(1, area / (Math.PI * equivalentRadius * equivalentRadius)) : 0;
}

// 处理文件上传（盲文识别版本）
async function handleBrailleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const statusDiv = document.getElementById('uploadStatus');
    const output = document.getElementById('outputText');
    const previewDiv = document.getElementById('imagePreview');

    const fileType = file.type;

    if (!fileType.startsWith('image/')) {
        statusDiv.textContent = '请上传图片文件';
        statusDiv.className = 'upload-status error';
        return;
    }

    // 显示预览
    const reader = new FileReader();
    reader.onload = function(e) {
        previewDiv.innerHTML = `<img src="${e.target.result}" alt="预览">`;
    };
    reader.readAsDataURL(file);

    statusDiv.textContent = '正在识别盲文...';
    statusDiv.className = 'upload-status processing';

    try {
        const result = await recognizeBrailleImage(file);

        if (result.error) {
            statusDiv.textContent = result.error;
            statusDiv.className = 'upload-status error';
        } else if (result.text) {
            document.getElementById('inputText').value = result.text;
            updateCharCount();

            // 转换为普通文字
            let plainText = '';
            for (let char of result.text) {
                if (reverseBrailleMap[char]) {
                    plainText += reverseBrailleMap[char];
                } else {
                    plainText += char;
                }
            }

            output.textContent = plainText || result.text;
            statusDiv.textContent = `✓ 识别成功！检测到 ${result.dots} 个盲文点`;
            statusDiv.className = 'upload-status success';

            setTimeout(() => {
                statusDiv.textContent = '';
                statusDiv.className = 'upload-status';
            }, 3000);
        } else {
            statusDiv.textContent = '未能识别出盲文内容，请尝试调整图片';
            statusDiv.className = 'upload-status error';
        }
    } catch (error) {
        console.error('识别错误:', error);
        statusDiv.textContent = '识别失败，请重试';
        statusDiv.className = 'upload-status error';
    }
}

// 更新字符计数
function updateCharCount() {
    const input = document.getElementById('inputText');
    const charCount = document.getElementById('charCount');
    charCount.textContent = input.value.length;
}

// 检测文本语言并更新徽章
function detectAndUpdateLanguage(text) {
    const badge = document.getElementById('languageDetect');

    if (!text || text === '翻译结果将显示在这里...') {
        badge.textContent = '';
        badge.className = 'language-badge';
        return;
    }

    // 检测是否包含中文字符
    const chineseRegex = /[\u4e00-\u9fa5]/;
    const hasChinese = chineseRegex.test(text);

    // 检测是否包含盲文字符
    const brailleRegex = /[\u2800-\u28FF]/;
    const hasBraille = brailleRegex.test(text);

    if (hasBraille) {
        badge.textContent = '盲文';
        badge.className = 'language-badge';
    } else if (hasChinese) {
        badge.textContent = '中文';
        badge.className = 'language-badge chinese';
    } else {
        badge.textContent = '英文';
        badge.className = 'language-badge english';
    }
}

// 文字转盲文
function translateToBraille() {
    const input = document.getElementById('inputText').value;
    const output = document.getElementById('outputText');

    if (!input.trim()) {
        output.textContent = '请先输入要翻译的文字...';
        return;
    }

    let result = '';
    for (let char of input.toLowerCase()) {
        if (brailleMap[char]) {
            result += brailleMap[char];
        } else {
            result += char; // 保留未映射的字符
        }
    }

    output.textContent = result;
    output.style.fontSize = '24px';
    detectAndUpdateLanguage(result);
}

// 盲文转文字
function translateToText() {
    const input = document.getElementById('inputText').value;
    const output = document.getElementById('outputText');

    if (!input.trim()) {
        output.textContent = '请先输入要翻译的盲文...';
        return;
    }

    let result = '';
    for (let char of input) {
        if (reverseBrailleMap[char]) {
            result += reverseBrailleMap[char];
        } else {
            result += char; // 保留未映射的字符
        }
    }

    output.textContent = result;
    output.style.fontSize = '18px';
    detectAndUpdateLanguage(result);
}

// 英文翻译成中文
async function translateEnglishToChinese() {
    const input = document.getElementById('inputText').value;
    const output = document.getElementById('outputText');

    if (!input.trim()) {
        output.textContent = '请先输入要翻译的英文...';
        return;
    }

    // 显示加载状态
    output.textContent = '正在翻译中...';

    try {
        // 使用 MyMemory Translation API (免费，无需API密钥)
        const url = `https://api.mymemory.translated.net/get?q=${encodeURIComponent(input)}&langpair=en|zh`;
        const response = await fetch(url);
        const data = await response.json();

        if (data.responseStatus === 200 && data.responseData) {
            output.textContent = data.responseData.translatedText;
            output.style.fontSize = '18px';
            detectAndUpdateLanguage(data.responseData.translatedText);
        } else {
            output.textContent = '翻译失败，请稍后重试...';
            detectAndUpdateLanguage('');
        }
    } catch (error) {
        console.error('翻译错误:', error);
        output.textContent = '翻译服务暂时不可用，请检查网络连接...';
        detectAndUpdateLanguage('');
    }
}

// 盲文翻译成中文
async function translateBrailleToChinese() {
    const input = document.getElementById('inputText').value;
    const output = document.getElementById('outputText');

    if (!input.trim()) {
        output.textContent = '请先输入要翻译的盲文...';
        return;
    }

    // 检测是否包含盲文字符
    const brailleChars = input.match(/[\u2800-\u28FF]/g);
    if (!brailleChars || brailleChars.length < input.length * 0.3) {
        output.textContent = '未检测到足够的盲文字符，请输入盲文内容...';
        return;
    }

    // 第一步：将盲文转换为英文
    let englishText = '';
    for (let char of input) {
        if (reverseBrailleMap[char]) {
            englishText += reverseBrailleMap[char];
        } else {
            englishText += char;
        }
    }

    // 显示中间结果
    output.textContent = `盲文转英文: ${englishText}\n正在翻译成中文...`;

    if (!englishText.trim()) {
        output.textContent = '盲文转文字失败，无法进行翻译...';
        return;
    }

    // 第二步：将英文翻译成中文
    try {
        const url = `https://api.mymemory.translated.net/get?q=${encodeURIComponent(englishText)}&langpair=en|zh`;
        const response = await fetch(url);
        const data = await response.json();

        if (data.responseStatus === 200 && data.responseData) {
            output.textContent = `原文(盲文): ${input}\n\n英文原文: ${englishText}\n\n中文翻译: ${data.responseData.translatedText}`;
            output.style.fontSize = '16px';
            detectAndUpdateLanguage(data.responseData.translatedText);
        } else {
            output.textContent = `原文(盲文): ${input}\n\n英文原文: ${englishText}\n\n翻译失败，请稍后重试...`;
            detectAndUpdateLanguage('');
        }
    } catch (error) {
        console.error('翻译错误:', error);
        output.textContent = `原文(盲文): ${input}\n\n英文原文: ${englishText}\n\n翻译服务暂时不可用...`;
        detectAndUpdateLanguage('');
    }
}

// 中文直接翻译成盲文
function translateChineseToBraille() {
    const input = document.getElementById('inputText').value;
    const output = document.getElementById('outputText');

    if (!input.trim()) {
        output.textContent = '请先输入要翻译的中文...';
        return;
    }

    // 检测是否包含中文字符
    const chineseRegex = /[\u4e00-\u9fa5]/;
    const hasChinese = chineseRegex.test(input);

    if (!hasChinese) {
        output.textContent = '未检测到中文字符，请输入中文内容...';
        return;
    }

    // 直接将中文转换为盲文（使用中国盲文）
    let brailleResult = '';
    let i = 0;

    while (i < input.length) {
        let char = input[i];
        let brailleChar = '';

        // 先检查双字符声母（zh, ch, sh）
        if (i + 1 < input.length) {
            const twoChars = input.substring(i, i + 2);
            if (chineseBrailleMap[twoChars]) {
                brailleChar = chineseBrailleMap[twoChars];
                i += 2;
            } else {
                // 检查单字符
                if (chineseBrailleMap[char]) {
                    brailleChar = chineseBrailleMap[char];
                }
                i++;
            }
        } else {
            // 最后一个字符
            if (chineseBrailleMap[char]) {
                brailleChar = chineseBrailleMap[char];
            }
            i++;
        }

        // 如果没有找到映射，尝试用声母韵母分别映射
        if (!brailleChar) {
            brailleResult += char; // 保留原字符
        } else {
            brailleResult += brailleChar;
        }
    }

    output.textContent = `原文(中文): ${input}\n\n盲文结果:\n${brailleResult}`;
    output.style.fontSize = '18px';
    detectAndUpdateLanguage(brailleResult);
}

// 自动翻译（实时翻译）
function autoTranslate() {
    updateCharCount();
    const input = document.getElementById('inputText').value;

    if (!input.trim()) {
        document.getElementById('outputText').textContent = '翻译结果将显示在这里...';
        detectAndUpdateLanguage('');
        return;
    }

    // 检测输入是否主要是盲文字符
    const brailleChars = input.match(/[\u2800-\u28FF]/g);
    const isBraille = brailleChars && brailleChars.length > input.length * 0.5;

    if (isBraille) {
        translateToText();
    } else {
        translateToBraille();
    }
}

// 清空所有内容
function clearAll() {
    document.getElementById('inputText').value = '';
    document.getElementById('outputText').textContent = '翻译结果将显示在这里...';
    document.getElementById('charCount').textContent = '0';
}

// 复制翻译结果
function copyResult() {
    const output = document.getElementById('outputText').textContent;
    const copyBtn = document.getElementById('copyText');

    if (output === '翻译结果将显示在这里...' || !output.trim()) {
        return;
    }

    navigator.clipboard.writeText(output).then(() => {
        copyBtn.textContent = '已复制!';
        setTimeout(() => {
            copyBtn.textContent = '复制';
        }, 2000);
    }).catch(err => {
        console.error('复制失败:', err);
    });
}

// 对比度增强 - 使用直方图均衡化
function enhanceContrast(grayData) {
    const enhanced = new Uint8ClampedArray(grayData.length);

    // 计算直方图
    const histogram = new Array(256).fill(0);
    for (let i = 0; i < grayData.length; i++) {
        histogram[grayData[i]]++;
    }

    // 计算累积分布函数
    const cdf = new Array(256).fill(0);
    cdf[0] = histogram[0];
    for (let i = 1; i < 256; i++) {
        cdf[i] = cdf[i - 1] + histogram[i];
    }

    // 找到最小非零CDF值
    let cdfMin = 0;
    for (let i = 0; i < 256; i++) {
        if (cdf[i] > 0) {
            cdfMin = cdf[i];
            break;
        }
    }

    // 应用直方图均衡化
    const totalPixels = grayData.length;
    for (let i = 0; i < grayData.length; i++) {
        const oldValue = grayData[i];
        const newValue = Math.round(((cdf[oldValue] - cdfMin) / (totalPixels - cdfMin)) * 255);
        enhanced[i] = Math.max(0, Math.min(255, newValue));
    }

    return enhanced;
}

// 图片去噪处理
function denoiseImage(grayData, width, height) {
    const denoised = new Uint8ClampedArray(grayData.length);
    const kernelSize = 3;
    const halfKernel = Math.floor(kernelSize / 2);

    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            const idx = y * width + x;
            const values = [];

            // 收集邻域像素值
            for (let dy = -halfKernel; dy <= halfKernel; dy++) {
                for (let dx = -halfKernel; dx <= halfKernel; dx++) {
                    const ny = y + dy;
                    const nx = x + dx;
                    if (ny >= 0 && ny < height && nx >= 0 && nx < width) {
                        values.push(grayData[ny * width + nx]);
                    }
                }
            }

            // 使用中值滤波去噪
            values.sort((a, b) => a - b);
            denoised[idx] = values[Math.floor(values.length / 2)];
        }
    }

    return denoised;
}

// 图片锐化处理
function sharpenImage(grayData, width, height) {
    const sharpened = new Uint8ClampedArray(grayData.length);
    // 锐化卷积核
    const kernel = [
        [0, -1, 0],
        [-1, 5, -1],
        [0, -1, 0]
    ];

    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            const idx = y * width + x;
            let sum = 0;

            for (let ky = 0; ky < 3; ky++) {
                for (let kx = 0; kx < 3; kx++) {
                    const ny = y + ky - 1;
                    const nx = x + kx - 1;
                    if (ny >= 0 && ny < height && nx >= 0 && nx < width) {
                        sum += grayData[ny * width + nx] * kernel[ky][kx];
                    }
                }
            }

            sharpened[idx] = Math.max(0, Math.min(255, sum));
        }
    }

    return sharpened;
}

// 光影校正 - 使用局部自适应算法
function correctLighting(grayData, width, height) {
    const blockSize = 15; // 局部区域大小
    const corrected = new Uint8ClampedArray(grayData.length);

    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            const idx = y * width + x;

            // 计算局部区域的平均亮度
            let sum = 0;
            let count = 0;
            const halfBlock = Math.floor(blockSize / 2);

            for (let dy = -halfBlock; dy <= halfBlock; dy++) {
                for (let dx = -halfBlock; dx <= halfBlock; dx++) {
                    const ny = y + dy;
                    const nx = x + dx;
                    if (ny >= 0 && ny < height && nx >= 0 && nx < width) {
                        sum += grayData[ny * width + nx];
                        count++;
                    }
                }
            }

            const localMean = sum / count;
            const globalMean = 128; // 目标亮度

            // 根据局部亮度调整像素值
            const diff = globalMean - localMean;
            corrected[idx] = Math.max(0, Math.min(255, grayData[idx] + diff * 0.5));
        }
    }

    return corrected;
}

// 双面识别处理 - 分离正面和背面的盲文点
function separateDoubleSided(grayData, width, height) {
    const separated = new Uint8ClampedArray(grayData.length);

    // 检测凸起（较暗）和凹陷（较亮）的点
    // 正面的盲文点通常是凸起的（阴影较暗）
    // 背面透过来的点通常是凹陷的（相对较亮）

    for (let y = 1; y < height - 1; y++) {
        for (let x = 1; x < width - 1; x++) {
            const idx = y * width + x;
            const center = grayData[idx];

            // 计算周围8个点的平均值
            let sum = 0;
            let count = 0;

            for (let dy = -1; dy <= 1; dy++) {
                for (let dx = -1; dx <= 1; dx++) {
                    if (dx === 0 && dy === 0) continue;
                    const nidx = (y + dy) * width + (x + dx);
                    sum += grayData[nidx];
                    count++;
                }
            }

            const avg = sum / count;

            // 如果中心点比周围暗（凸起），保留
            // 如果中心点比周围亮（凹陷），可能是背面透过来的，减弱
            if (center < avg - 10) {
                // 凸起的点，保留
                separated[idx] = center;
            } else if (center > avg + 10) {
                // 凹陷的点，可能是背面，减弱处理
                separated[idx] = Math.min(255, center + 50);
            } else {
                // 平坦区域
                separated[idx] = center;
            }
        }
    }

    return separated;
}

// 检测文档四个角点
function detectCorners(edges, width, height) {
    // 简化版：假设文档占据大部分图像区域
    // 寻找边缘点的边界
    let minX = width, maxX = 0, minY = height, maxY = 0;
    let edgeCount = 0;

    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            if (edges[y * width + x] > 128) {
                minX = Math.min(minX, x);
                maxX = Math.max(maxX, x);
                minY = Math.min(minY, y);
                maxY = Math.max(maxY, y);
                edgeCount++;
            }
        }
    }

    // 如果边缘点太少，返回null
    if (edgeCount < width * height * 0.01) {
        return null;
    }

    // 返回四个角点（顺时针：左上、右上、右下、左下）
    return [
        { x: minX, y: minY },
        { x: maxX, y: minY },
        { x: maxX, y: maxY },
        { x: minX, y: maxY }
    ];
}

// 透视变换
function perspectiveTransform(grayData, width, height, srcCorners, dstCorners) {
    if (!srcCorners || srcCorners.length !== 4) {
        return grayData; // 无法进行透视变换
    }

    const transformed = new Uint8ClampedArray(grayData.length);
    transformed.fill(255); // 填充白色背景

    // 计算透视变换矩阵（简化版：使用双线性插值）
    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            // 计算在源图像中的对应位置
            const u = x / width;
            const v = y / height;

            // 双线性插值计算源坐标
            const srcX = (1 - u) * (1 - v) * srcCorners[0].x +
                         u * (1 - v) * srcCorners[1].x +
                         u * v * srcCorners[2].x +
                         (1 - u) * v * srcCorners[3].x;

            const srcY = (1 - u) * (1 - v) * srcCorners[0].y +
                         u * (1 - v) * srcCorners[1].y +
                         u * v * srcCorners[2].y +
                         (1 - u) * v * srcCorners[3].y;

            const sx = Math.round(srcX);
            const sy = Math.round(srcY);

            if (sx >= 0 && sx < width && sy >= 0 && sy < height) {
                transformed[y * width + x] = grayData[sy * width + sx];
            }
        }
    }

    return transformed;
}

// 霍夫变换检测直线
function houghTransform(edges, width, height) {
    const maxRho = Math.sqrt(width * width + height * height);
    const rhoStep = 1;
    const thetaStep = Math.PI / 180; // 1度

    const numRho = Math.ceil(maxRho * 2 / rhoStep);
    const numTheta = Math.ceil(Math.PI / thetaStep);

    // 累加器
    const accumulator = new Array(numRho).fill(0).map(() => new Array(numTheta).fill(0));

    // 对每个边缘点进行霍夫变换
    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            if (edges[y * width + x] > 128) {
                // 对每个角度计算rho
                for (let thetaIdx = 0; thetaIdx < numTheta; thetaIdx++) {
                    const theta = thetaIdx * thetaStep;
                    const rho = x * Math.cos(theta) + y * Math.sin(theta);
                    const rhoIdx = Math.round((rho + maxRho) / rhoStep);

                    if (rhoIdx >= 0 && rhoIdx < numRho) {
                        accumulator[rhoIdx][thetaIdx]++;
                    }
                }
            }
        }
    }

    // 找到最强的线条
    const lines = [];
    const threshold = Math.max(width, height) * 0.3; // 阈值

    for (let rhoIdx = 0; rhoIdx < numRho; rhoIdx++) {
        for (let thetaIdx = 0; thetaIdx < numTheta; thetaIdx++) {
            if (accumulator[rhoIdx][thetaIdx] > threshold) {
                const rho = rhoIdx * rhoStep - maxRho;
                const theta = thetaIdx * thetaStep;
                lines.push({ rho, theta, votes: accumulator[rhoIdx][thetaIdx] });
            }
        }
    }

    return lines;
}

// 检测图片倾斜角度
function detectSkewAngle(grayData, width, height) {
    // 使用边缘检测后的数据
    const edges = detectBrailleEdges(grayData, width, height);

    // 简化的角度检测：统计水平和垂直方向的边缘强度
    const angles = [];
    const angleRange = 15; // 检测±15度范围
    const angleStep = 0.5; // 每0.5度检测一次

    for (let angle = -angleRange; angle <= angleRange; angle += angleStep) {
        const rad = angle * Math.PI / 180;
        let score = 0;

        // 采样检测
        for (let y = 10; y < height - 10; y += 5) {
            for (let x = 10; x < width - 10; x += 5) {
                const idx = y * width + x;
                if (edges[idx] > 128) {
                    // 检查该点是否在预期的角度线上
                    const nx = Math.round(x + 10 * Math.cos(rad));
                    const ny = Math.round(y + 10 * Math.sin(rad));
                    if (nx >= 0 && nx < width && ny >= 0 && ny < height) {
                        const nidx = ny * width + nx;
                        if (edges[nidx] > 128) {
                            score++;
                        }
                    }
                }
            }
        }

        angles.push({ angle, score });
    }

    // 找到得分最高的角度
    angles.sort((a, b) => b.score - a.score);
    return angles[0].angle;
}

// 旋转图片校正倾斜
function rotateImage(grayData, width, height, angle) {
    if (Math.abs(angle) < 0.1) return grayData; // 角度太小，不需要旋转

    const rad = -angle * Math.PI / 180;
    const cos = Math.cos(rad);
    const sin = Math.sin(rad);

    const rotated = new Uint8ClampedArray(grayData.length);
    rotated.fill(255); // 填充白色背景

    const centerX = width / 2;
    const centerY = height / 2;

    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            // 计算旋转前的坐标
            const dx = x - centerX;
            const dy = y - centerY;
            const srcX = Math.round(dx * cos - dy * sin + centerX);
            const srcY = Math.round(dx * sin + dy * cos + centerY);

            if (srcX >= 0 && srcX < width && srcY >= 0 && srcY < height) {
                rotated[y * width + x] = grayData[srcY * width + srcX];
            }
        }
    }

    return rotated;
}

// 自适应阈值处理 - 适用于光照不均匀的图片
function adaptiveThreshold(grayData, width, height, blockSize = 15, C = 5) {
    const binary = new Uint8ClampedArray(grayData.length);
    const halfBlock = Math.floor(blockSize / 2);

    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            const idx = y * width + x;

            // 计算局部区域的平均值
            let sum = 0;
            let count = 0;

            for (let dy = -halfBlock; dy <= halfBlock; dy++) {
                for (let dx = -halfBlock; dx <= halfBlock; dx++) {
                    const ny = y + dy;
                    const nx = x + dx;
                    if (ny >= 0 && ny < height && nx >= 0 && nx < width) {
                        sum += grayData[ny * width + nx];
                        count++;
                    }
                }
            }

            const localMean = sum / count;
            // 使用局部平均值减去常数C作为阈值
            binary[idx] = grayData[idx] > (localMean - C) ? 255 : 0;
        }
    }

    return binary;
}

// 盲文图片二值化处理 - 将图片转换为纯黑白
function binarizeForBraille(grayData, width, height) {
    const binary = new Uint8ClampedArray(grayData.length);

    // 使用Otsu算法自动计算最佳阈值
    const histogram = new Array(256).fill(0);
    for (let i = 0; i < grayData.length; i++) {
        histogram[grayData[i]]++;
    }

    // 计算总像素数
    const total = grayData.length;
    let sum = 0;
    for (let i = 0; i < 256; i++) {
        sum += i * histogram[i];
    }

    let sumB = 0;
    let wB = 0;
    let wF = 0;
    let maxVariance = 0;
    let threshold = 0;

    for (let t = 0; t < 256; t++) {
        wB += histogram[t];
        if (wB === 0) continue;

        wF = total - wB;
        if (wF === 0) break;

        sumB += t * histogram[t];
        const mB = sumB / wB;
        const mF = (sum - sumB) / wF;

        const variance = wB * wF * (mB - mF) * (mB - mF);

        if (variance > maxVariance) {
            maxVariance = variance;
            threshold = t;
        }
    }

    // 应用阈值进行二值化
    for (let i = 0; i < grayData.length; i++) {
        binary[i] = grayData[i] > threshold ? 255 : 0;
    }

    return binary;
}

// 盲文边缘检测 - 使用Sobel算子增强凸起的盲文点
function detectBrailleEdges(grayData, width, height) {
    const edges = new Uint8ClampedArray(grayData.length);

    // Sobel算子
    const sobelX = [
        [-1, 0, 1],
        [-2, 0, 2],
        [-1, 0, 1]
    ];

    const sobelY = [
        [-1, -2, -1],
        [0, 0, 0],
        [1, 2, 1]
    ];

    for (let y = 1; y < height - 1; y++) {
        for (let x = 1; x < width - 1; x++) {
            let gx = 0;
            let gy = 0;

            // 应用Sobel算子
            for (let ky = 0; ky < 3; ky++) {
                for (let kx = 0; kx < 3; kx++) {
                    const idx = (y + ky - 1) * width + (x + kx - 1);
                    const pixel = grayData[idx];
                    gx += pixel * sobelX[ky][kx];
                    gy += pixel * sobelY[ky][kx];
                }
            }

            // 计算梯度幅值
            const magnitude = Math.sqrt(gx * gx + gy * gy);
            edges[y * width + x] = Math.min(255, magnitude);
        }
    }

    return edges;
}

// 检测盲文点 - 使用blob检测算法
function detectBrailleDots(binaryData, width, height) {
    const dots = [];
    const visited = new Uint8Array(width * height);

    // 最小和最大点大小（像素数）
    const minDotSize = 5;
    const maxDotSize = 200;

    // 遍历图像寻找盲文点
    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            const idx = y * width + x;

            // 如果是黑色像素且未访问过
            if (binaryData[idx] === 0 && !visited[idx]) {
                // 使用洪水填充算法找到连通区域
                const blob = floodFill(binaryData, visited, width, height, x, y);

                // 如果blob大小在合理范围内，认为是盲文点
                if (blob.pixels.length >= minDotSize && blob.pixels.length <= maxDotSize) {
                    dots.push({
                        x: blob.centerX,
                        y: blob.centerY,
                        size: blob.pixels.length
                    });
                }
            }
        }
    }

    return dots;
}

// 洪水填充算法 - 找到连通的黑色像素区域
function floodFill(binaryData, visited, width, height, startX, startY) {
    const pixels = [];
    const queue = [{ x: startX, y: startY }];
    let sumX = 0, sumY = 0;

    while (queue.length > 0) {
        const { x, y } = queue.shift();
        const idx = y * width + x;

        // 边界检查
        if (x < 0 || x >= width || y < 0 || y >= height) continue;
        if (visited[idx] || binaryData[idx] !== 0) continue;

        // 标记为已访问
        visited[idx] = 1;
        pixels.push({ x, y });
        sumX += x;
        sumY += y;

        // 添加相邻像素到队列（4连通）
        queue.push({ x: x + 1, y });
        queue.push({ x: x - 1, y });
        queue.push({ x, y: y + 1 });
        queue.push({ x, y: y - 1 });
    }

    return {
        pixels,
        centerX: Math.round(sumX / pixels.length),
        centerY: Math.round(sumY / pixels.length)
    };
}

// 盲文图片专用预处理
function preprocessBrailleImage(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = function(e) {
            const img = new Image();
            img.onload = function() {
                const canvas = document.createElement('canvas');
                const ctx = canvas.getContext('2d');

                canvas.width = img.width;
                canvas.height = img.height;

                // 绘制原图
                ctx.drawImage(img, 0, 0);

                // 获取图片数据
                const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
                const data = imageData.data;

                // 步骤1: 转换为灰度图
                let processedData = new Uint8ClampedArray(canvas.width * canvas.height);
                for (let i = 0; i < data.length; i += 4) {
                    const gray = data[i] * 0.299 + data[i + 1] * 0.587 + data[i + 2] * 0.114;
                    processedData[i / 4] = gray;
                }

                // 步骤2: 双面识别处理 - 分离正面和背面的盲文点（如果启用）
                const doubleSidedEnabled = document.getElementById('doubleSidedProcessing').checked;
                if (doubleSidedEnabled) {
                    processedData = separateDoubleSided(processedData, canvas.width, canvas.height);
                }

                // 步骤3: 倾斜校正（如果启用）
                const skewCorrectionEnabled = document.getElementById('skewCorrection').checked;
                if (skewCorrectionEnabled) {
                    const skewAngle = detectSkewAngle(processedData, canvas.width, canvas.height);
                    if (Math.abs(skewAngle) > 0.5) {
                        processedData = rotateImage(processedData, canvas.width, canvas.height, skewAngle);
                    }
                }

                // 步骤4: 透视变换校正（如果启用且检测到文档边界）
                const perspectiveCorrectionEnabled = document.getElementById('perspectiveCorrection').checked;
                if (perspectiveCorrectionEnabled) {
                    const edges = detectBrailleEdges(processedData, canvas.width, canvas.height);
                    const corners = detectCorners(edges, canvas.width, canvas.height);
                    if (corners) {
                        const dstCorners = [
                            { x: 0, y: 0 },
                            { x: canvas.width - 1, y: 0 },
                            { x: canvas.width - 1, y: canvas.height - 1 },
                            { x: 0, y: canvas.height - 1 }
                        ];
                        processedData = perspectiveTransform(processedData, canvas.width, canvas.height, corners, dstCorners);
                    }
                }

                // 步骤5: 去噪处理
                processedData = denoiseImage(processedData, canvas.width, canvas.height);

                // 步骤6: 边缘检测增强盲文点
                processedData = detectBrailleEdges(processedData, canvas.width, canvas.height);

                // 步骤7: 对比度增强
                processedData = enhanceContrast(processedData);

                // 步骤8: 二值化处理（根据用户选择使用自适应阈值或Otsu算法）
                const adaptiveThresholdEnabled = document.getElementById('adaptiveThresholding').checked;
                const binaryData = adaptiveThresholdEnabled
                    ? adaptiveThreshold(processedData, canvas.width, canvas.height, 15, 5)
                    : binarizeForBraille(processedData, canvas.width, canvas.height);

                // 步骤9: 盲文点检测（如果启用）
                const useBrailleDotDetection = document.getElementById('useBrailleDotDetection').checked;
                let detectedDots = null;
                if (useBrailleDotDetection) {
                    detectedDots = detectBrailleDots(binaryData, canvas.width, canvas.height);
                    console.log(`检测到 ${detectedDots.length} 个盲文点`);
                }

                // 将处理后的数据写回canvas
                for (let i = 0; i < data.length; i += 4) {
                    const value = binaryData[i / 4];
                    data[i] = data[i + 1] = data[i + 2] = value;
                }

                ctx.putImageData(imageData, 0, 0);

                // 如果启用了盲文点检测，将检测结果附加到canvas对象上
                if (detectedDots) {
                    canvas.brailleDots = detectedDots;
                }

                resolve(canvas);
            };
            img.onerror = reject;
            img.src = e.target.result;
        };
        reader.onerror = reject;
        reader.readAsDataURL(file);
    });
}

// 图片预处理 - 提高识别准确度（包含光影校正）
function preprocessImage(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = function(e) {
            const img = new Image();
            img.onload = function() {
                // 创建canvas进行图片预处理
                const canvas = document.createElement('canvas');
                const ctx = canvas.getContext('2d');

                canvas.width = img.width;
                canvas.height = img.height;

                // 绘制原图
                ctx.drawImage(img, 0, 0);

                // 获取图片数据
                const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
                const data = imageData.data;

                // 步骤1: 转换为灰度图
                let processedData = new Uint8ClampedArray(canvas.width * canvas.height);
                for (let i = 0; i < data.length; i += 4) {
                    const gray = data[i] * 0.299 + data[i + 1] * 0.587 + data[i + 2] * 0.114;
                    processedData[i / 4] = gray;
                }

                // 步骤2: 检查是否启用自动修复
                const autoFix = document.getElementById('autoFixImage').checked;
                if (autoFix) {
                    // 去噪处理
                    processedData = denoiseImage(processedData, canvas.width, canvas.height);
                    // 锐化处理
                    processedData = sharpenImage(processedData, canvas.width, canvas.height);
                }

                // 步骤3: 光影校正 - 使用局部自适应处理
                processedData = correctLighting(processedData, canvas.width, canvas.height);

                // 步骤4: 对比度增强
                const enhancedData = enhanceContrast(processedData);

                // 步骤4: 将处理后的数据写回canvas
                for (let i = 0; i < data.length; i += 4) {
                    const value = enhancedData[i / 4];
                    data[i] = data[i + 1] = data[i + 2] = value;
                }

                ctx.putImageData(imageData, 0, 0);
                resolve(canvas);
            };
            img.onerror = reject;
            img.src = e.target.result;
        };
        reader.onerror = reject;
        reader.readAsDataURL(file);
    });
}

// 处理图片OCR识别
async function processImageOCR(file, statusDiv, output) {
    statusDiv.textContent = '正在预处理图片...';
    statusDiv.className = 'upload-status processing';

    try {
        // 检查是否启用盲文OCR模式
        const isBrailleMode = document.getElementById('brailleOCR').checked;

        // 根据模式选择不同的预处理方法
        const processedCanvas = isBrailleMode
            ? await preprocessBrailleImage(file)
            : await preprocessImage(file);

        statusDiv.textContent = isBrailleMode
            ? '正在识别盲文点阵...'
            : '正在识别图片中的文字...';

        // 使用 Tesseract.js 进行 OCR 识别（优化参数）
        const result = await Tesseract.recognize(
            processedCanvas,
            'chi_sim+eng', // 支持中文简体和英文
            {
                logger: (m) => {
                    if (m.status === 'recognizing text') {
                        const progress = Math.round(m.progress * 100);
                        statusDiv.textContent = `正在识别... ${progress}%`;
                    }
                },
                // 优化识别参数
                tessedit_pageseg_mode: Tesseract.PSM.AUTO,
                tessedit_ocr_engine_mode: Tesseract.OEM.LSTM_ONLY
            }
        );

        // 识别成功
        const recognizedText = result.data.text.trim();
        if (recognizedText) {
            document.getElementById('inputText').value = recognizedText;
            updateCharCount();
            statusDiv.textContent = '✓ 识别成功！文字已填入输入框';
            statusDiv.className = 'upload-status success';

            // 3秒后清除状态
            setTimeout(() => {
                statusDiv.textContent = '';
                statusDiv.className = 'upload-status';
            }, 3000);
        } else {
            statusDiv.textContent = '未识别到文字内容';
            statusDiv.className = 'upload-status error';
        }
    } catch (error) {
        console.error('OCR识别错误:', error);
        statusDiv.textContent = '识别失败，请重试';
        statusDiv.className = 'upload-status error';
    }
}

// 处理文件上传
async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const statusDiv = document.getElementById('uploadStatus');
    const output = document.getElementById('outputText');
    const previewDiv = document.getElementById('imagePreview');

    // 检查文件类型
    const fileType = file.type;
    const fileName = file.name.toLowerCase();

    if (fileType.startsWith('image/')) {
        // 显示图片预览
        const reader = new FileReader();
        reader.onload = function(e) {
            previewDiv.innerHTML = `<img src="${e.target.result}" alt="预览图片">`;
        };
        reader.readAsDataURL(file);

        // 检查是否启用盲文OCR模式
        const isBrailleMode = document.getElementById('brailleOCR').checked;

        if (isBrailleMode) {
            // 使用新的盲文识别算法
            statusDiv.textContent = '正在识别盲文...';
            statusDiv.className = 'upload-status processing';

            try {
                const result = await recognizeBrailleImage(file);

                if (result.error) {
                    statusDiv.textContent = result.error;
                    statusDiv.className = 'upload-status error';
                } else if (result.text) {
                    document.getElementById('inputText').value = result.text;
                    updateCharCount();

                    // 转换为普通文字
                    let plainText = '';
                    for (let char of result.text) {
                        if (reverseBrailleMap[char]) {
                            plainText += reverseBrailleMap[char];
                        } else {
                            plainText += char;
                        }
                    }

                    output.textContent = plainText || result.text;
                    statusDiv.textContent = `✓ 识别成功！检测到 ${result.dots} 个盲文点`;
                    statusDiv.className = 'upload-status success';

                    setTimeout(() => {
                        statusDiv.textContent = '';
                        statusDiv.className = 'upload-status';
                    }, 3000);
                } else {
                    statusDiv.textContent = '未能识别出盲文内容，请尝试调整图片';
                    statusDiv.className = 'upload-status error';
                }
            } catch (error) {
                console.error('识别错误:', error);
                statusDiv.textContent = '识别失败，请重试';
                statusDiv.className = 'upload-status error';
            }
        } else {
            // 使用原来的OCR处理
            await processImageOCR(file, statusDiv, output);
        }
    } else if (fileName.endsWith('.pdf')) {
        previewDiv.innerHTML = '';
        statusDiv.textContent = 'PDF识别功能开发中...';
        statusDiv.className = 'upload-status error';
    } else {
        previewDiv.innerHTML = '';
        statusDiv.textContent = '不支持的文件格式';
        statusDiv.className = 'upload-status error';
    }
}

// 切换高级选项显示/隐藏
function toggleAdvancedOptions() {
    const brailleOCR = document.getElementById('brailleOCR');
    const advancedOptions = document.getElementById('advancedOptions');

    if (brailleOCR.checked) {
        advancedOptions.style.display = 'block';
    } else {
        advancedOptions.style.display = 'none';
    }
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    updateCharCount();

    // 为盲文OCR复选框添加事件监听器
    const brailleOCR = document.getElementById('brailleOCR');
    brailleOCR.addEventListener('change', toggleAdvancedOptions);

    // 表情包移动和反弹效果
    initMemeBounce();
});

// 表情包移动和反弹效果
function initMemeBounce() {
    const meme = document.querySelector('.meme-decoration');
    if (!meme) return;

    // 初始位置和速度
    let x = Math.random() * (window.innerWidth - 200);
    let y = Math.random() * (window.innerHeight - 200);
    let vx = (Math.random() - 0.5) * 12; // 随机水平速度
    let vy = (Math.random() - 0.5) * 12; // 随机垂直速度

    // 动画循环
    function animate() {
        // 更新位置
        x += vx;
        y += vy;

        // 检测边缘碰撞并反弹
        if (x <= 0 || x >= window.innerWidth - 200) {
            vx = -vx;
            x = Math.max(0, Math.min(x, window.innerWidth - 200));
        }
        if (y <= 0 || y >= window.innerHeight - 200) {
            vy = -vy;
            y = Math.max(0, Math.min(y, window.innerHeight - 200));
        }

        // 应用位置
        meme.style.left = x + 'px';
        meme.style.top = y + 'px';

        requestAnimationFrame(animate);
    }

    animate();
}

// 触发盲文识别
function startBrailleRecognition() {
    const fileInput = document.getElementById('fileInput');
    if (fileInput) {
        fileInput.click();
    }
}

// 切换高级选项显示/隐藏
function toggleAdvancedOptions() {
    const brailleOCR = document.getElementById('brailleOCR');
    const advancedOptions = document.getElementById('advancedOptions');

    if (brailleOCR && advancedOptions) {
        if (brailleOCR.checked) {
            advancedOptions.style.display = 'block';
        } else {
            advancedOptions.style.display = 'none';
        }
    }
}

// -*- coding: utf-8 -*-
// 双拼盲文识别系统 - 前端逻辑

document.addEventListener('DOMContentLoaded', function() {
    // DOM Elements
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const previewContainer = document.getElementById('previewContainer');
    const originalImage = document.getElementById('originalImage');
    const detectionImage = document.getElementById('detectionImage');
    const resultSection = document.getElementById('resultSection');
    const resultText = document.getElementById('resultText');
    const confidenceValue = document.getElementById('confidenceValue');
    const confidenceBadge = document.getElementById('confidenceBadge');
    const copyBtn = document.getElementById('copyBtn');
    const convertBtn = document.getElementById('convertBtn');
    const brailleBox = document.getElementById('brailleBox');
    const brailleOutput = document.getElementById('brailleOutput');
    const detailsSection = document.getElementById('detailsSection');
    const detailsTableBody = document.getElementById('detailsTableBody');
    const loadingOverlay = document.getElementById('loadingOverlay');

    // Tool elements
    const textToBrailleBtn = document.getElementById('textToBrailleBtn');
    const brailleToTextBtn = document.getElementById('brailleToTextBtn');
    const textToBrailleInput = document.getElementById('textToBrailleInput');
    const brailleToTextInput = document.getElementById('brailleToTextInput');
    const textToBrailleResult = document.getElementById('textToBrailleResult');
    const brailleToTextResult = document.getElementById('brailleToTextResult');

    // File Upload Events
    uploadArea.addEventListener('click', () => fileInput.click());

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFile(e.target.files[0]);
        }
    });

    // Handle File
    function handleFile(file) {
        if (!file.type.startsWith('image/')) {
            showToast('请上传图片文件', 'error');
            return;
        }

        if (file.size > 16 * 1024 * 1024) {
            showToast('文件大小不能超过16MB', 'error');
            return;
        }

        // Show loading
        loadingOverlay.style.display = 'flex';

        const formData = new FormData();
        formData.append('file', file);

        fetch('/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            loadingOverlay.style.display = 'none';

            if (data.error) {
                showToast(data.error, 'error');
                return;
            }

            // Show preview
            previewContainer.style.display = 'grid';
            originalImage.src = data.original_image;
            detectionImage.src = data.visualization_image;

            // Show result
            resultSection.style.display = 'block';
            resultText.value = data.text;
            confidenceValue.textContent = Math.round(data.confidence * 100) + '%';

            // Update confidence badge color
            if (data.confidence >= 0.8) {
                confidenceBadge.style.background = '#28a745';
            } else if (data.confidence >= 0.5) {
                confidenceBadge.style.background = '#ffc107';
                confidenceBadge.style.color = '#212529';
            } else {
                confidenceBadge.style.background = '#dc3545';
            }

            // Enable copy button
            copyBtn.disabled = false;

            // Show details
            showDetails(data.details);

            // Show raw result if available
            if (data.raw_result) {
                document.getElementById('rawResultSection').style.display = 'block';
                document.getElementById('rawResult').textContent = data.raw_result;
            }

            // Scroll to result
            resultSection.scrollIntoView({ behavior: 'smooth' });
        })
        .catch(error => {
            loadingOverlay.style.display = 'none';
            showToast('识别失败，请重试', 'error');
            console.error('Error:', error);
        });
    }

    // Show Details Table
    function showDetails(details) {
        detailsTableBody.innerHTML = '';

        if (!details || details.length === 0) {
            detailsSection.style.display = 'none';
            return;
        }

        detailsSection.style.display = 'block';

        details.forEach((item, index) => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${index + 1}</td>
                <td><strong>${item.char || '?'}</strong></td>
                <td>${Math.round(item.confidence * 100)}%</td>
            `;
            detailsTableBody.appendChild(row);
        });
    }

    // Copy Button
    copyBtn.addEventListener('click', () => {
        navigator.clipboard.writeText(resultText.value)
            .then(() => showToast('已复制到剪贴板', 'success'))
            .catch(() => showToast('复制失败', 'error'));
    });

    // Convert Button
    convertBtn.addEventListener('click', () => {
        const text = resultText.value;
        if (!text) {
            showToast('没有可转换的文本', 'error');
            return;
        }

        fetch('/convert', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: text,
                mode: 'to_braille'
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                brailleBox.style.display = 'block';
                brailleOutput.textContent = data.result;
            } else {
                showToast(data.error, 'error');
            }
        })
        .catch(error => showToast('转换失败', 'error'));
    });

    // Tool Functions
    textToBrailleBtn.addEventListener('click', () => {
        const text = textToBrailleInput.value.trim();
        if (!text) {
            showToast('请输入文本', 'error');
            return;
        }

        fetch('/convert', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: text,
                mode: 'to_braille'
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                textToBrailleResult.innerHTML = `<strong>盲文结果：</strong><br><span style="font-size: 1.5rem; letter-spacing: 3px;">${data.result}</span>`;
            }
        });
    });

    brailleToTextBtn.addEventListener('click', () => {
        const braille = brailleToTextInput.value.trim();
        if (!braille) {
            showToast('请输入盲文', 'error');
            return;
        }

        fetch('/convert', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: braille,
                mode: 'to_text'
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                brailleToTextResult.innerHTML = `<strong>文本结果：</strong><br>${data.result}`;
            }
        });
    });

    // Toast Notification
    function showToast(message, type = 'success') {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        document.body.appendChild(toast);

        setTimeout(() => {
            toast.remove();
        }, 3000);
    }
});

import os
import tempfile
from pathlib import Path
from flask import Flask, request, jsonify, render_template_string
from werkzeug.utils import secure_filename
from markitdown import MarkItDown

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500 MB limit

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MarkItDown — Tüm Dosyaları Tek Markdown'da Birleştir</title>
  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
  <style>
    :root {
      --bg: #0f172a;
      --panel: #1e293b;
      --panel-hover: #273549;
      --border: #334155;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent-hover: #0ea5e9;
      --success: #22c55e;
      --danger: #ef4444;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }
    header {
      padding: 16px 32px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: rgba(30, 41, 59, 0.75);
      backdrop-filter: blur(10px);
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .brand-icon {
      width: 38px;
      height: 38px;
      border-radius: 10px;
      background: linear-gradient(135deg, #38bdf8, #6366f1);
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 800;
      font-size: 18px;
      color: #fff;
      box-shadow: 0 4px 14px rgba(56, 189, 248, 0.35);
    }
    .brand h1 {
      font-size: 20px;
      font-weight: 700;
      letter-spacing: -0.3px;
    }
    .brand span {
      font-size: 12px;
      color: var(--muted);
      background: rgba(148, 163, 184, 0.15);
      padding: 3px 10px;
      border-radius: 999px;
      margin-left: 6px;
    }
    main {
      flex: 1;
      display: grid;
      grid-template-columns: 400px 1fr;
      gap: 24px;
      padding: 24px 32px;
      max-width: 1650px;
      width: 100%;
      margin: 0 auto;
    }
    @media (max-width: 960px) {
      main { grid-template-columns: 1fr; }
    }
    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .dropzone {
      border: 2px dashed var(--border);
      border-radius: 12px;
      padding: 28px 18px;
      text-align: center;
      cursor: pointer;
      transition: all 0.2s ease;
      background: rgba(15, 23, 42, 0.4);
    }
    .dropzone:hover, .dropzone.dragover {
      border-color: var(--accent);
      background: rgba(56, 189, 248, 0.08);
    }
    .dropzone-icon {
      font-size: 34px;
      margin-bottom: 8px;
    }
    .dropzone h3 {
      font-size: 15px;
      margin-bottom: 6px;
    }
    .dropzone p {
      font-size: 12.5px;
      color: var(--muted);
      line-height: 1.5;
    }
    .supported-badges {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      justify-content: center;
      margin-top: 12px;
    }
    .badge {
      font-size: 11px;
      padding: 3px 8px;
      border-radius: 6px;
      background: rgba(148, 163, 184, 0.12);
      color: #cbd5e1;
    }
    .divider {
      display: flex;
      align-items: center;
      gap: 10px;
      color: var(--muted);
      font-size: 11.5px;
    }
    .divider::before, .divider::after {
      content: "";
      flex: 1;
      height: 1px;
      background: var(--border);
    }
    .input-group {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .input-group label {
      font-size: 13px;
      font-weight: 600;
      color: #cbd5e1;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .url-row {
      display: flex;
      gap: 8px;
    }
    input[type="text"] {
      flex: 1;
      background: #0f172a;
      border: 1px solid var(--border);
      color: var(--text);
      padding: 9px 12px;
      border-radius: 8px;
      font-size: 13px;
      outline: none;
    }
    input[type="text"]:focus {
      border-color: var(--accent);
    }
    button {
      background: var(--accent);
      color: #0f172a;
      border: none;
      border-radius: 8px;
      padding: 9px 15px;
      font-weight: 600;
      font-size: 13px;
      cursor: pointer;
      transition: all 0.15s ease;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
    }
    button:hover {
      background: var(--accent-hover);
      color: #fff;
    }
    .btn-secondary {
      background: rgba(148, 163, 184, 0.15);
      color: var(--text);
    }
    .btn-secondary:hover {
      background: rgba(148, 163, 184, 0.25);
    }
    .btn-danger {
      background: rgba(239, 68, 68, 0.15);
      color: #fca5a5;
      padding: 4px 10px;
      font-size: 12px;
    }
    .btn-danger:hover {
      background: var(--danger);
      color: #fff;
    }
    .btn-success {
      background: var(--success);
      color: #052e16;
    }
    .btn-success:hover {
      background: #16a34a;
      color: #fff;
    }
    .options-box {
      border-top: 1px solid var(--border);
      padding-top: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      font-size: 12.5px;
    }
    .checkbox-row {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      color: #cbd5e1;
    }
    .file-list {
      display: flex;
      flex-direction: column;
      gap: 6px;
      max-height: 260px;
      overflow-y: auto;
    }
    .file-item {
      padding: 9px 12px;
      border-radius: 8px;
      background: rgba(15, 23, 42, 0.6);
      border: 1px solid transparent;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 13px;
      gap: 8px;
    }
    .file-item:hover {
      background: rgba(56, 189, 248, 0.06);
    }
    .file-item.active {
      border-color: var(--accent);
      background: rgba(56, 189, 248, 0.14);
    }
    .file-item.combined-row {
      background: rgba(34, 197, 94, 0.12);
      border-color: rgba(34, 197, 94, 0.4);
      font-weight: 600;
    }
    .file-item.combined-row.active {
      border-color: var(--success);
      background: rgba(34, 197, 94, 0.22);
    }
    .remove-btn {
      background: transparent;
      color: var(--muted);
      padding: 2px 6px;
      font-size: 14px;
      border-radius: 4px;
    }
    .remove-btn:hover {
      background: rgba(239, 68, 68, 0.2);
      color: #ef4444;
    }
    .output-card {
      height: calc(100vh - 120px);
      min-height: 540px;
    }
    .output-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }
    .tabs {
      display: flex;
      gap: 6px;
      background: #0f172a;
      padding: 4px;
      border-radius: 8px;
    }
    .tab {
      padding: 6px 14px;
      border-radius: 6px;
      font-size: 13px;
      background: transparent;
      color: var(--muted);
    }
    .tab.active {
      background: var(--panel);
      color: var(--text);
    }
    .stats {
      font-size: 12px;
      color: var(--muted);
      display: flex;
      gap: 12px;
    }
    .actions {
      display: flex;
      gap: 8px;
      align-items: center;
    }
    .filename-input {
      width: 190px;
      font-size: 12.5px !important;
      padding: 7px 10px !important;
    }
    .editor-container {
      flex: 1;
      position: relative;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }
    textarea#markdownOutput {
      width: 100%;
      height: 100%;
      background: #0b1120;
      color: #e2e8f0;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px;
      font-family: "SF Mono", Menlo, Monaco, Consolas, monospace;
      font-size: 13.5px;
      line-height: 1.6;
      resize: none;
      outline: none;
    }
    #previewOutput {
      display: none;
      width: 100%;
      height: 100%;
      background: #0b1120;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 24px;
      overflow-y: auto;
      line-height: 1.65;
      color: #e2e8f0;
    }
    #previewOutput h1, #previewOutput h2, #previewOutput h3 {
      margin-top: 16px;
      margin-bottom: 8px;
      color: #fff;
    }
    #previewOutput hr {
      border: none;
      border-top: 1px solid var(--border);
      margin: 24px 0;
    }
    #previewOutput p, #previewOutput ul, #previewOutput ol {
      margin-bottom: 12px;
    }
    #previewOutput table {
      border-collapse: collapse;
      width: 100%;
      margin: 14px 0;
    }
    #previewOutput th, #previewOutput td {
      border: 1px solid var(--border);
      padding: 8px 12px;
      text-align: left;
    }
    #previewOutput th {
      background: rgba(51, 65, 85, 0.5);
    }
    #previewOutput pre {
      background: #1e293b;
      padding: 12px;
      border-radius: 8px;
      overflow-x: auto;
      margin-bottom: 12px;
    }
    .spinner {
      display: none;
      align-items: center;
      gap: 10px;
      color: var(--accent);
      font-size: 13.5px;
      font-weight: 500;
    }
    .spinner.show { display: flex; }
    .loader {
      width: 18px;
      height: 18px;
      border: 2.5px solid rgba(56, 189, 248, 0.3);
      border-top-color: var(--accent);
      border-radius: 50%;
      animation: spin 0.8s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    .toast {
      position: fixed;
      bottom: 24px;
      right: 24px;
      background: var(--success);
      color: #fff;
      padding: 10px 18px;
      border-radius: 8px;
      font-weight: 600;
      font-size: 13.5px;
      opacity: 0;
      transform: translateY(10px);
      transition: all 0.25s ease;
      pointer-events: none;
    }
    .toast.show {
      opacity: 1;
      transform: translateY(0);
    }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <div class="brand-icon">M↓</div>
      <h1>MarkItDown</h1>
      <span>Çoklu Dosya Birleştirici • v0.1.9</span>
    </div>
    <div class="spinner" id="loadingIndicator">
      <div class="loader"></div>
      <span id="loadingText">Dönüştürülüyor...</span>
    </div>
  </header>

  <main>
    <div class="card">
      <div class="dropzone" id="dropzone" onclick="document.getElementById('fileInput').click()">
        <div class="dropzone-icon">📚</div>
        <h3>Dosyaları buraya sürükleyin veya tıklayın</h3>
        <p>Yüklediğiniz <b>tüm dosyalar otomatik olarak tek bir .md</b> belgesinde birleştirilir</p>
        <div class="supported-badges">
          <span class="badge">PDF</span>
          <span class="badge">Word (.docx)</span>
          <span class="badge">PowerPoint (.pptx)</span>
          <span class="badge">Excel (.xlsx/.xls)</span>
          <span class="badge">Görsel / Ses</span>
          <span class="badge">HTML / JSON / CSV</span>
          <span class="badge">EPUB / ZIP</span>
        </div>
        <input type="file" id="fileInput" multiple style="display:none" />
      </div>

      <div class="divider">VEYA URL / YOUTUBE EKLE</div>

      <div class="input-group">
        <label>Web Sayfası veya YouTube Bağlantısı</label>
        <div class="url-row">
          <input type="text" id="urlInput" placeholder="https://..." />
          <button onclick="convertUrl()">Ekle</button>
        </div>
      </div>

      <div class="options-box">
        <label class="checkbox-row">
          <input type="checkbox" id="includeToc" checked onchange="rebuildCombined()" />
          <span>Başta "İçindekiler / Dosya Listesi" oluştur</span>
        </label>
        <label class="checkbox-row">
          <input type="checkbox" id="enablePlugins" checked />
          <span>Eklentileri Etkinleştir (markitdown-ocr dahil)</span>
        </label>
      </div>

      <div class="input-group" id="fileListSection" style="display:none;">
        <label>
          <span>Eklenen Dosyalar (<span id="fileCountBadge">0</span>)</span>
          <button class="btn-danger" onclick="clearAllFiles()">🗑️ Tümünü Temizle</button>
        </label>
        <div class="file-list" id="fileList"></div>
      </div>
    </div>

    <div class="card output-card">
      <div class="output-header">
        <div class="tabs">
          <button class="tab active" id="tabRaw" onclick="switchTab('raw')">Markdown Kodu</button>
          <button class="tab" id="tabPreview" onclick="switchTab('preview')">Canlı Önizleme</button>
        </div>
        <div class="stats" id="statsBar">
          <span id="charCount">0 karakter</span>
          <span id="wordCount">0 kelime</span>
          <span id="tokenCount">~0 token</span>
        </div>
        <div class="actions">
          <input type="text" id="outFilename" class="filename-input" value="birlestirilmis-belgeler.md" title="İndirilecek dosya adı" />
          <button class="btn-secondary" onclick="copyCombinedMarkdown()">📋 Tümünü Kopyala</button>
          <button class="btn-success" onclick="downloadCombinedMarkdown()">⬇️ Tek .md Olarak İndir</button>
        </div>
      </div>

      <div class="editor-container">
        <textarea id="markdownOutput" placeholder="Dosyalarınızı sol taraftan yükleyin; hepsi otomatik olarak burada tek bir Markdown belgesinde birleştirilecek..." oninput="onEditorInput()"></textarea>
        <div id="previewOutput"></div>
      </div>
    </div>
  </main>

  <div class="toast" id="toast">Panoya kopyalandı!</div>

  <script>
    let convertedFiles = [];
    // currentIndex = -1 means viewing the Combined Document of all files
    let currentIndex = -1;
    let combinedMarkdown = "";
    let currentTab = 'raw';

    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const markdownOutput = document.getElementById('markdownOutput');
    const previewOutput = document.getElementById('previewOutput');

    dropzone.addEventListener('dragover', (e) => {
      e.preventDefault();
      dropzone.classList.add('dragover');
    });
    dropzone.addEventListener('dragleave', () => {
      dropzone.classList.remove('dragover');
    });
    dropzone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropzone.classList.remove('dragover');
      if (e.dataTransfer.files.length > 0) {
        handleFiles(e.dataTransfer.files);
      }
    });
    fileInput.addEventListener('change', (e) => {
      if (e.target.files.length > 0) {
        handleFiles(e.target.files);
      }
    });

    function setLoading(isLoading, text = 'Dönüştürülüyor...') {
      const el = document.getElementById('loadingIndicator');
      document.getElementById('loadingText').textContent = text;
      if (isLoading) el.classList.add('show');
      else el.classList.remove('show');
    }

    function buildCombinedMarkdownString() {
      if (convertedFiles.length === 0) return "";
      const includeToc = document.getElementById('includeToc').checked;
      let parts = [];

      if (includeToc && convertedFiles.length > 1) {
        let toc = `# 📚 Birleştirilmiş Belgeler (${convertedFiles.length} Dosya)\n\n`;
        toc += `**İçindekiler:**\n`;
        convertedFiles.forEach((f, i) => {
          toc += `${i + 1}. \`${f.name}\`\n`;
        });
        toc += `\n---\n`;
        parts.push(toc);
      }

      convertedFiles.forEach((f, i) => {
        const header = `# 📄 [Dosya ${i + 1}/${convertedFiles.length}] ${f.name}\n\n`;
        const body = (f.markdown || "").trim();
        parts.push(header + body);
      });

      return parts.join("\n\n---\n\n") + "\n";
    }

    function rebuildCombined() {
      combinedMarkdown = buildCombinedMarkdownString();
      if (currentIndex === -1) {
        markdownOutput.value = combinedMarkdown;
        updateStatsDisplay();
      }
      renderFileList();
    }

    async function handleFiles(files) {
      const enablePlugins = document.getElementById('enablePlugins').checked;
      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        setLoading(true, `${file.name} dönüştürülüyor (${i + 1}/${files.length})...`);
        const formData = new FormData();
        formData.append('file', file);
        formData.append('enable_plugins', enablePlugins ? '1' : '0');

        try {
          const res = await fetch('/api/convert-file', {
            method: 'POST',
            body: formData
          });
          const data = await res.json();
          if (data.error) {
            convertedFiles.push({
              name: file.name,
              markdown: `> ⚠️ **Dönüştürme Hatası:** \`${data.error}\``,
              error: true
            });
          } else {
            convertedFiles.push({
              name: file.name,
              markdown: data.markdown || ""
            });
          }
          // Always show the combined view when adding files
          currentIndex = -1;
          rebuildCombined();
        } catch (err) {
          alert('Dönüştürme hatası: ' + err.message);
        }
      }
      setLoading(false);
      fileInput.value = '';
    }

    async function convertUrl() {
      const urlInput = document.getElementById('urlInput');
      const url = urlInput.value.trim();
      if (!url) return;
      const enablePlugins = document.getElementById('enablePlugins').checked;
      setLoading(true, 'Bağlantı dönüştürülüyor...');
      try {
        const res = await fetch('/api/convert-url', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ url, enable_plugins: enablePlugins })
        });
        const data = await res.json();
        if (data.error) {
          alert('Hata: ' + data.error);
        } else {
          convertedFiles.push({
            name: url,
            markdown: data.markdown || ''
          });
          urlInput.value = '';
          currentIndex = -1;
          rebuildCombined();
        }
      } catch (err) {
        alert('Bağlantı hatası: ' + err.message);
      }
      setLoading(false);
    }

    function removeFile(idx, event) {
      event.stopPropagation();
      convertedFiles.splice(idx, 1);
      currentIndex = -1;
      rebuildCombined();
    }

    function clearAllFiles() {
      convertedFiles = [];
      currentIndex = -1;
      rebuildCombined();
    }

    function renderFileList() {
      const section = document.getElementById('fileListSection');
      const list = document.getElementById('fileList');
      document.getElementById('fileCountBadge').textContent = convertedFiles.length;
      if (convertedFiles.length === 0) {
        section.style.display = 'none';
        return;
      }
      section.style.display = 'flex';
      list.innerHTML = '';

      // Top item: Combined View
      const combDiv = document.createElement('div');
      combDiv.className = 'file-item combined-row' + (currentIndex === -1 ? ' active' : '');
      combDiv.onclick = () => selectView(-1);
      combDiv.innerHTML = `
        <span>📚 BİRLEŞTİRİLMİŞ TÜM DOSYALAR (${convertedFiles.length})</span>
        <span style="font-size:11px;color:#4ade80;">Aktif Çıktı</span>
      `;
      list.appendChild(combDiv);

      convertedFiles.forEach((item, idx) => {
        const div = document.createElement('div');
        div.className = 'file-item' + (idx === currentIndex ? ' active' : '');
        div.onclick = () => selectView(idx);
        div.innerHTML = `
          <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:250px;">${idx + 1}. ${item.name}</span>
          <div style="display:flex;align-items:center;gap:6px;">
            <span style="font-size:11px;color:${item.error ? '#ef4444' : '#22c55e'};">${item.error ? 'Hata' : 'Eklendi'}</span>
            <button class="remove-btn" title="Bu dosyayı çıkar" onclick="removeFile(${idx}, event)">✕</button>
          </div>
        `;
        list.appendChild(div);
      });
    }

    function selectView(idx) {
      currentIndex = idx;
      if (idx === -1) {
        markdownOutput.value = combinedMarkdown;
      } else {
        markdownOutput.value = convertedFiles[idx].markdown;
      }
      updateStatsDisplay();
      renderFileList();
    }

    function onEditorInput() {
      const text = markdownOutput.value || '';
      if (currentIndex === -1) {
        combinedMarkdown = text;
      } else if (convertedFiles[currentIndex]) {
        convertedFiles[currentIndex].markdown = text;
        combinedMarkdown = buildCombinedMarkdownString();
      }
      updateStatsDisplay();
    }

    function updateStatsDisplay() {
      const text = markdownOutput.value || '';
      const chars = text.length;
      const words = text.trim() ? text.trim().split(/\s+/).length : 0;
      const tokens = Math.round(chars / 4);
      document.getElementById('charCount').textContent = `${chars.toLocaleString('tr-TR')} karakter`;
      document.getElementById('wordCount').textContent = `${words.toLocaleString('tr-TR')} kelime`;
      document.getElementById('tokenCount').textContent = `~${tokens.toLocaleString('tr-TR')} token`;
      if (currentTab === 'preview') {
        previewOutput.innerHTML = marked.parse(text);
      }
    }

    function switchTab(tab) {
      currentTab = tab;
      document.getElementById('tabRaw').classList.toggle('active', tab === 'raw');
      document.getElementById('tabPreview').classList.toggle('active', tab === 'preview');
      if (tab === 'raw') {
        markdownOutput.style.display = 'block';
        previewOutput.style.display = 'none';
      } else {
        markdownOutput.style.display = 'none';
        previewOutput.style.display = 'block';
        previewOutput.innerHTML = marked.parse(markdownOutput.value || '');
      }
    }

    function showToast(msg) {
      const toast = document.getElementById('toast');
      toast.textContent = msg;
      toast.classList.add('show');
      setTimeout(() => toast.classList.remove('show'), 2200);
    }

    function copyCombinedMarkdown() {
      const textToCopy = (currentIndex === -1 ? markdownOutput.value : combinedMarkdown) || '';
      navigator.clipboard.writeText(textToCopy);
      showToast(`Tüm dosyalar (${convertedFiles.length} adet) panoya kopyalandı!`);
    }

    function downloadCombinedMarkdown() {
      const textToDownload = (currentIndex === -1 ? markdownOutput.value : combinedMarkdown) || '';
      let filename = (document.getElementById('outFilename').value || 'birlestirilmis-belgeler.md').trim();
      if (!filename.endsWith('.md')) filename += '.md';
      const blob = new Blob([textToDownload], { type: 'text/markdown;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(url);
      showToast(`${filename} indirildi!`);
    }
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/convert-file", methods=["POST"])
def convert_file():
    if "file" not in request.files:
        return jsonify({"error": "Dosya bulunamadı."}), 400
    f = request.files["file"]
    if not f.filename:
        return jsonify({"error": "Dosya adı boş."}), 400

    enable_plugins = request.form.get("enable_plugins", "1") == "1"
    suffix = Path(f.filename).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        f.save(tmp.name)
        tmp_path = tmp.name

    try:
        md = MarkItDown(enable_plugins=enable_plugins)
        result = md.convert_local(tmp_path)
        out_name = Path(secure_filename(f.filename)).stem + ".md"
        return jsonify({
            "markdown": result.markdown,
            "title": result.title,
            "filename": out_name,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@app.route("/api/convert-url", methods=["POST"])
def convert_url():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not url:
        return jsonify({"error": "Geçerli bir URL girin."}), 400

    enable_plugins = bool(data.get("enable_plugins", True))
    try:
        md = MarkItDown(enable_plugins=enable_plugins)
        result = md.convert(url)
        return jsonify({
            "markdown": result.markdown,
            "title": result.title,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("MARKITDOWN_PORT", "8765"))
    app.run(host="127.0.0.1", port=port, debug=False)

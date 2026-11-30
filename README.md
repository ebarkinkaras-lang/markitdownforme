# MarkItDownForMe — Çoklu Dosya Markdown Dönüştürücü & Birleştirici

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)

**MarkItDownForMe**, [Microsoft MarkItDown](https://github.com/microsoft/markitdown) altyapısı üzerine inşa edilmiş, birden fazla belgeyi ve web bağlantısını sürükle-bırak arayüzüyle dönüştürüp **tek bir `.md` dosyasında otomatik birleştiren** yerel web uygulamasıdır (macOS masaüstü `.app` kısayol desteğiyle birlikte gelir).

LLM'lere (ChatGPT, Claude, Gemini vb.) bağlam olarak birden fazla PDF, sunum, tablo, Word belgesi veya web sayfası yüklemek istediğinizde tüm içerikleri düzenli başlıklar ve içindekiler tablosuyla tek bir Markdown belgesine dönüştürür.

---

## ✨ Özellikler

- **Çoklu Dosya Sürükle & Bırak:** Birden fazla dosyayı aynı anda yükleyin; tümü sırayla dönüştürülüp tek bir birleştirilmiş Markdown belgesinde toplanır.
- **Geniş Format Desteği:**
  - PDF (`.pdf`)
  - Word (`.docx`)
  - PowerPoint (`.pptx`)
  - Excel (`.xlsx`, `.xls`)
  - Görsel & Ses dosyaları (EXIF meta verisi, OCR ve ses transkripsiyonu)
  - HTML, CSV, JSON, XML, TXT
  - EPUB ve ZIP arşivleri
- **URL & YouTube Dönüştürme:** Web sayfalarını ve YouTube video bağlantılarını doğrudan Markdown olarak belgeye ekleyin.
- **Otomatik İçindekiler Tablosu:** Birden fazla dosya eklendiğinde belge başına otomatik dosya listesi / içindekiler bölümü ekler.
- **Canlı Önizleme & Düzenleyici:** Ham Markdown kodunu anlık düzenleyin veya işlenmiş canlı önizlemesini görüntüleyin; tek tek dosyalar ile birleştirilmiş çıktı arasında geçiş yapın.
- **İstatistik Çubuğu:** Gerçek zamanlı karakter, kelime ve yaklaşık LLM token (`~token`) sayacı.
- **Eklenti & OCR Desteği:** `markitdown-ocr` ve `markitdown-mcp` paketlerini içerir; arayüzden tek tıkla eklentileri açıp kapatabilirsiniz.
- **macOS Masaüstü Uygulaması (`MarkItDown.app`):** Tek tıkla arka planda yerel sunucuyu başlatıp tarayıcıda açan yerel macOS uygulama kısayolu oluşturucu içerir.

---

## 🚀 Kurulum

> **Gereksinimler:** Python `3.10` – `3.13` (önerilen: `3.12`). Paket kurulumu için [`uv`](https://docs.astral.sh/uv/) veya standart `pip` kullanabilirsiniz.

### 1. Depoyu Klonlayın

```bash
git clone https://github.com/ebarkinkaras-lang/markitdownforme.git
cd markitdownforme
```

### 2. Sanal Ortam Oluşturun ve Bağımlılıkları Yükleyin

**`uv` ile (Önerilen — Hızlı Kurulum):**

```bash
uv venv --python=3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

**Standart `pip` ile:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 🖥️ Kullanım

### Web Arayüzünü Çalıştırma

Doğrudan Python ile başlatmak için:

```bash
source .venv/bin/activate
python webapp.py
```

Veya sunucuyu arka planda başlatıp varsayılan tarayıcıda otomatik açmak için:

```bash
./run.sh
```

Uygulama varsayılan olarak **`http://127.0.0.1:8765/`** adresinde çalışır. Farklı bir port kullanmak isterseniz `MARKITDOWN_PORT` ortam değişkenini verebilirsiniz:

```bash
MARKITDOWN_PORT=9000 python webapp.py
```

### macOS Masaüstü Kısayolu (`MarkItDown.app`) Oluşturma

Masaüstünüze çift tıklamayla çalışan `MarkItDown.app` kısayolunu kurmak için:

```bash
./scripts/create_macos_app.sh
```

*(İsteğe bağlı olarak hedef yolu parametre olarak verebilirsiniz: `./scripts/create_macos_app.sh /Applications/MarkItDown.app`)*

### Komut Satırı (CLI) Kullanımı

Altyapıdaki `markitdown` CLI aracını doğrudan terminalden de kullanabilirsiniz:

```bash
markitdown ornek-belge.pdf -o cikti.md
```

---

## 📁 Proje Yapısı

```text
markitdownforme/
├── webapp.py                     # Flask tabanlı Çoklu Dosya Birleştirici Web Arayüzü
├── requirements.txt              # Web arayüzü ve yerel MarkItDown paket bağımlılıkları
├── run.sh                        # Web sunucusunu başlatıp tarayıcıda açan betik
├── scripts/
│   └── create_macos_app.sh       # macOS masaüstü .app kısayolu oluşturucu
├── assets/
│   └── AppIcon.icns              # macOS uygulama ikonu
└── packages/
    ├── markitdown/               # Çekirdek MarkItDown kütüphanesi
    ├── markitdown-ocr/           # Görsel/belge OCR eklentisi
    ├── markitdown-mcp/           # Model Context Protocol (MCP) sunucu paketi
    └── markitdown-sample-plugin/ # Örnek eklenti şablonu
```

---

## 🔒 Güvenlik Notu

Uygulama varsayılan olarak yalnızca yerel makinenizde (`127.0.0.1`) dinleme yapar ve yüklenen dosyaları dönüştürme işlemi tamamlanır tamamlanmaz geçici dizinden (`tempfile`) siler. `MarkItDown` mevcut kullanıcı sürecinin yetkileriyle dosya/ağ G/Ç işlemleri gerçekleştirdiğinden, güvenilmeyen ortamlarda dış ağa doğrudan açılmamalıdır.

---

## 📄 Lisans ve Teşekkür

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır.

- Çekirdek belge dönüştürme motoru (`packages/`): [Microsoft MarkItDown](https://github.com/microsoft/markitdown) — Copyright (c) Microsoft Corporation (MIT License).
- Çoklu dosya birleştirici web arayüzü (`webapp.py`) ve masaüstü başlatıcı araçları: Copyright (c) 2026 [ebarkinkaras-lang](https://github.com/ebarkinkaras-lang) (MIT License).

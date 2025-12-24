# 🖥️ Era Cloud DMS Monitor (ecm)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Interactive CLI/TUI application for monitoring Paperless-ngx Document Management System.

## ✨ Features

- 🎨 **Interactive TUI** - Modern terminal user interface with Textual
- 📊 **Real-time Dashboard** - Live monitoring of documents, tasks, and system status
- 🔍 **Advanced Search** - Full-text search with filters
- 📁 **Document Management** - Browse, view, and download documents
- 📈 **Statistics & Charts** - Visual trends and analytics
- ⚡ **Task Monitoring** - Real-time task queue status
- 📋 **Log Viewer** - Live log streaming with filters
- 🔔 **Notifications** - Alerts for failures and errors

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/palmiyeglobal/era-cloud-monitor.git
cd era-cloud-monitor

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
# source venv/bin/activate   # Linux/macOS

# Install dependencies
pip install -r requirements.txt

# Install package
pip install -e .
```

### Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit with your Paperless-ngx credentials
# Set PAPERLESS_API_URL and PAPERLESS_API_TOKEN
```

### Usage

```bash
# Start monitoring
ecm

# Or with specific screen
ecm --screen dashboard
ecm --screen tasks
ecm --screen logs

# Debug mode
ecm --debug

# Help
ecm --help
```

## ⌨️ Klavye Kısayolları

| Tuş | İşlev |
|-----|--------|
| `1` | Panel (Dashboard) |
| `2` | Belgeler |
| `3` | İstatistik |
| `4` | Görevler |
| `5` | Loglar |
| `6` | Arama |
| `7` | Etiketler |
| `8` | Ayarlar |
| `0` veya `Q` | Çıkış |
| `R` | Yenile |
| `H` | Yardım |
| `Esc` | Geri / İptal |
| `↑↓` | Listede gezin |
| `←→` | Sayfa değiştir |
| `Enter` | Detay görüntüle |
| `D` | Doküman indir |
| `P` | Önizleme |
| `S` | Kaydet (Ayarlar) |

## 📁 Project Structure

```
era-cloud-monitor/
├── ecm/                  # Main package
│   ├── api/              # API client
│   ├── models/           # Pydantic models
│   ├── ui/               # TUI screens & widgets
│   └── utils/            # Utilities
├── tests/                # Unit tests
├── config.yaml           # Default config
└── .env.example          # Environment template
```

## 🛠️ Development

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
pytest tests/ -v

# Type checking
mypy ecm/

# Linting
ruff check ecm/
```

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 👥 Author

**ERA CLOUD IT Department**  
📧 rifat.duru@smarttek.net

---

*Era Cloud DMS Monitor v1.0.0*

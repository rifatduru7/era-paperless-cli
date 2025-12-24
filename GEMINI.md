# Era Cloud DMS Monitor

Bu proje, Paperless-ngx doküman yönetim sistemini izlemek için geliştirilmiş bir Python CLI/TUI uygulamasıdır.

## Proje Kuralları

### 1. Teknoloji Yığını
- **Dil**: Python 3.10+
- **TUI Framework**: Textual (`textual>=0.83.0`)
- **Terminal Output**: Rich (`rich>=13.9.4`)
- **HTTP Client**: HTTPX (`httpx>=0.27.0`) - Async desteği
- **Data Validation**: Pydantic v2 (`pydantic>=2.10.4`)
- **CLI**: Typer (`typer>=0.15.1`)
- **Charts**: Plotext (`plotext>=5.3.2`)

### 2. Kod Standartları
- **Type Hints**: Tüm fonksiyonlarda zorunlu
- **Docstrings**: Google style docstrings
- **Async/Await**: API çağrıları için asyncio kullanımı
- **Error Handling**: Custom exception sınıfları

### 3. Dizin Yapısı
```
era-paperless-cli/
├── ecm/                    # Ana uygulama paketi
│   ├── api/                # API client modülleri
│   ├── models/             # Pydantic modelleri
│   ├── ui/                 # TUI ekranları ve widget'lar
│   │   ├── screens/        # Ekran sınıfları
│   │   ├── widgets/        # Özel widget'lar
│   │   └── styles/         # Textual CSS dosyaları
│   └── utils/              # Yardımcı fonksiyonlar
├── tests/                  # Test dosyaları
├── .agent/workflows/       # Agent workflow'ları
├── config.yaml             # Varsayılan konfigürasyon
└── .env.example            # Environment değişkenleri şablonu
```

### 4. Naming Conventions
- **Dosya İsimleri**: snake_case (`document_list.py`)
- **Sınıf İsimleri**: PascalCase (`DocumentScreen`)
- **Fonksiyon İsimleri**: snake_case (`get_documents()`)
- **Sabitler**: UPPER_SNAKE_CASE (`DEFAULT_PAGE_SIZE`)

### 5. TUI Tasarım Kuralları
- **Rich Text**: Emoji ve renkli çıktı kullanımı
- **Textual CSS**: Stil dosyaları `ui/styles/` dizininde
- **Responsive**: Terminal boyutuna uyumlu tasarım
- **Keyboard**: Kapsamlı klavye kısayolları

### 6. API Client Kuralları
- **Async**: Tüm API çağrıları asyncio ile
- **Rate Limiting**: API çağrılarında rate limiting
- **Error Handling**: HTTP hataları için custom exception'lar
- **Caching**: Response cache mekanizması

### 7. Konfigürasyon
- **YAML**: `config.yaml` dosyası
- **Environment**: `.env` dosyası (API token)
- **Dotenv**: `python-dotenv` ile yükleme

### 8. Test Kuralları
- **Framework**: pytest
- **Async Tests**: pytest-asyncio
- **Coverage**: pytest-cov ile kapsam raporu
- **Mocking**: API testleri için mock kullanımı

## Komutlar

```bash
# Geliştirme
ecm                     # TUI uygulamasını başlat
ecm --screen dashboard  # Belirli ekrana git
ecm --debug             # Debug modunda çalıştır

# Test
pytest tests/ -v        # Testleri çalıştır
pytest --cov=ecm        # Coverage ile test

# Build
python -m build         # Paket oluştur
```

## API Endpoints

Bu uygulama Paperless-ngx API'sini kullanır:
- `/api/documents/` - Dokümanlar
- `/api/tags/` - Etiketler
- `/api/correspondents/` - Muhabirler
- `/api/document_types/` - Doküman tipleri
- `/api/tasks/` - Görevler
- `/api/logs/` - Loglar

---
*Era Cloud DMS Monitor v1.0.0*

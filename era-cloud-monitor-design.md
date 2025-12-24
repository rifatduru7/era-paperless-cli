# 🖥️ Era Cloud Doküman Yönetim Sistemi Monitoring
## Interactive CLI Application - Tasarım Dokümanı

---

## 📋 Genel Bakış

**Uygulama Adı:** Era Cloud DMS Monitor (ecm)  
**Versiyon:** 1.0.0  
**Platform:** Linux/macOS/Windows  
**Dil:** Python 3.10+  

### Temel Özellikler
- 🎨 Interactive TUI (Text User Interface)
- 📊 Real-time monitoring ve dashboard
- 🔍 Gelişmiş arama ve filtreleme
- 📁 Dokümant yönetimi
- 📈 Detaylı istatistikler ve raporlar
- ⚡ Async task monitoring
- 📋 Log viewer
- 🔔 Bildirim sistemi

---

## 🎯 API Endpoints ve Kullanım Alanları

### 1. Documents API (`/api/documents/`)

**Erişilebilir Veriler:**
```json
{
  "id": 123,
  "title": "Fatura XYZ",
  "content": "Döküman içeriği...",
  "created": "2024-12-01",
  "modified": "2024-12-24T10:30:00Z",
  "added": "2024-12-01T14:20:00Z",
  "correspondent": 5,
  "document_type": 3,
  "storage_path": 2,
  "tags": [1, 4, 7],
  "archive_serial_number": "2024-001",
  "original_file_name": "fatura.pdf",
  "archived_file_name": "2024-12-01-fatura.pdf",
  "custom_fields": [
    {"field": 1, "value": "PRJ-2024-001"}
  ]
}
```

**Monitoring İçin Kullanım:**
- ✅ Toplam doküman sayısı
- ✅ Son eklenen dokümanlar (Last 24h, 7d, 30d)
- ✅ Doküman büyüme trendi
- ✅ Tip bazlı dağılım
- ✅ Correspondent bazlı dağılım
- ✅ Aylık/yıllık istatistikler

**Detaylı Endpoints:**
- `GET /api/documents/` - Liste (pagination, filtering, ordering)
- `GET /api/documents/{id}/` - Detay
- `GET /api/documents/{id}/metadata/` - Metadata (dosya bilgileri, checksum)
- `GET /api/documents/{id}/preview/` - Önizleme
- `GET /api/documents/{id}/download/` - İndir
- `GET /api/documents/{id}/thumb/` - Thumbnail
- `GET /api/documents/?query=search` - Full text arama
- `GET /api/documents/?created__year=2024&created__month=12` - Filtreleme

---

### 2. Statistics API (Calculated from Documents)

**Hesaplanacak Metrikler:**

```python
# Genel İstatistikler
total_documents: int
total_size_mb: float
avg_document_size_mb: float
documents_today: int
documents_this_week: int
documents_this_month: int

# Büyüme Metrikleri
growth_rate_daily: float
growth_rate_weekly: float
growth_rate_monthly: float

# Dağılım İstatistikleri
documents_by_type: Dict[str, int]
documents_by_correspondent: Dict[str, int]
documents_by_storage_path: Dict[str, int]
documents_by_tag: Dict[str, int]

# Zaman Bazlı İstatistikler
documents_per_month: List[Dict]  # Son 12 ay
documents_per_day: List[Dict]    # Son 30 gün
peak_consumption_hours: Dict[int, int]
```

---

### 3. Tags API (`/api/tags/`)

**Erişilebilir Veriler:**
```json
{
  "id": 1,
  "name": "Fatura",
  "color": "#a6cee3",
  "text_color": "#000000",
  "is_inbox_tag": false,
  "match": "regex pattern",
  "matching_algorithm": 1,
  "document_count": 150,
  "owner": 1
}
```

**Monitoring:**
- 📊 Tag kullanım istatistikleri
- 🏷️ En popüler taglar (Top 10)
- 📈 Tag bazlı doküman sayıları
- 🎨 Renkli tag gösterimi

---

### 4. Correspondents API (`/api/correspondents/`)

**Erişilebilir Veriler:**
```json
{
  "id": 5,
  "name": "ABC Tedarikçi A.Ş.",
  "match": "ABC Tedarikçi",
  "matching_algorithm": 1,
  "is_insensitive": true,
  "document_count": 45,
  "last_correspondence": "2024-12-20"
}
```

**Monitoring:**
- 📊 Correspondent bazlı istatistikler
- 🏢 En aktif correspondents (Top 10)
- 📅 Son correspondence tarihleri
- 📈 Trend analizi

---

### 5. Document Types API (`/api/document_types/`)

**Erişilebilir Veriler:**
```json
{
  "id": 3,
  "name": "Fatura",
  "match": "FATURA|INVOICE",
  "matching_algorithm": 2,
  "is_insensitive": true,
  "document_count": 234
}
```

**Monitoring:**
- 📊 Tip bazlı dağılım
- 📈 Tip bazlı büyüme trendi
- 🎯 Matching başarı oranı

---

### 6. Storage Paths API (`/api/storage_paths/`)

**Erişilebilir Veriler:**
```json
{
  "id": 2,
  "name": "Muhasebe Departmanı",
  "path": "Muhasebe/{created_year}/{correspondent}",
  "match": "",
  "matching_algorithm": 0,
  "document_count": 156
}
```

**Monitoring:**
- 📁 Storage path kullanım istatistikleri
- 💾 Path bazlı doküman sayıları
- 📊 Departman bazlı dağılım

---

### 7. Tasks API (`/api/tasks/`)

**Erişilebilir Veriler:**
```json
{
  "id": "abc-123-def",
  "task_id": "consume-document-456",
  "task_file_name": "fatura-2024.pdf",
  "status": "PENDING|SUCCESS|FAILURE",
  "result": "Document added: #456",
  "date_created": "2024-12-24T10:30:00Z",
  "date_done": "2024-12-24T10:31:00Z",
  "type": "document_consumption|ocr|thumbnail"
}
```

**Real-time Monitoring:**
- ⚡ Aktif task'lar (PENDING, STARTED)
- ✅ Başarılı task'lar (SUCCESS)
- ❌ Hatalı task'lar (FAILURE)
- 📊 Task queue durumu
- ⏱️ Ortalama işlem süreleri
- 📈 Task throughput (task/saat)

---

### 8. Logs API (`/api/logs/`)

**Erişilebilir Veriler:**
```json
{
  "id": 789,
  "created": "2024-12-24T10:30:00Z",
  "level": "INFO|WARNING|ERROR",
  "message": "Document consumed successfully",
  "group": "document_consumer|ocr|classifier"
}
```

**Log Monitoring:**
- 📋 Real-time log stream
- ⚠️ Error/Warning filtreleme
- 🔍 Log search
- 📊 Log level dağılımı
- 📈 Error rate trend

---

### 9. Custom Fields API (`/api/custom_fields/`)

**Erişilebilir Veriler:**
```json
{
  "id": 1,
  "name": "Proje Kodu",
  "data_type": "string|integer|float|boolean|date|select|monetary",
  "extra_data": {},
  "document_count": 89
}
```

---

### 10. System Status (Hesaplanan Metrikler)

**Monitoring Metrikleri:**
```python
# Sistem Sağlık Durumu
system_health: str  # "healthy", "degraded", "down"
api_response_time_ms: float
last_update: datetime

# Kullanıcı Aktivitesi
active_users: int
total_users: int

# Consumption Pipeline
pending_documents: int
processing_documents: int
failed_documents: int
consumption_rate_per_hour: float

# Disk Kullanımı (metadata'dan hesaplanan)
total_storage_mb: float
storage_by_type: Dict[str, float]

# OCR İstatistikleri
ocr_success_rate: float
avg_ocr_time_seconds: float

# API Performance
api_calls_today: int
avg_response_time: float
error_rate: float
```

---

## 🎨 UI/UX Tasarımı

### Ana Ekran Yapısı (Layout)

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 📊 Era Cloud DMS Monitor v1.0.0        🟢 HEALTHY    ⏰ 14:30:25  ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                     ┃
┃  [1] 📊 Dashboard     [4] 📋 Tasks        [7] 🏷️  Tags           ┃
┃  [2] 📄 Documents     [5] 📝 Logs         [8] ⚙️  Settings       ┃
┃  [3] 📈 Statistics    [6] 🔍 Search       [0] 🚪 Exit            ┃
┃                                                                     ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                          DASHBOARD                                  ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                     ┃
┃  📊 GENEL İSTATİSTİKLER                                            ┃
┃  ─────────────────────────────────────────────────────────────     ┃
┃  Toplam Doküman: 2,345           Bugün Eklenen: 12                ┃
┃  Toplam Boyut: 15.6 GB           Bu Hafta: 87                     ┃
┃  Ortalama Boyut: 6.8 MB          Bu Ay: 342                       ┃
┃                                                                     ┃
┃  ⚡ TASK DURUMU                                                     ┃
┃  ─────────────────────────────────────────────────────────────     ┃
┃  🔄 İşleniyor: 3                 ✅ Başarılı (24h): 156           ┃
┃  ⏳ Bekliyor: 5                  ❌ Hatalı (24h): 2               ┃
┃                                                                     ┃
┃  📈 BÜYÜME TRENDİ (Son 7 Gün)                                      ┃
┃  ─────────────────────────────────────────────────────────────     ┃
┃  ████████████████████████████████████████████ 42 docs/day         ┃
┃                                                                     ┃
┃  🏷️  EN POPÜLER TAGLAR                                            ┃
┃  ─────────────────────────────────────────────────────────────     ┃
┃  1. 🔵 Fatura (234)              4. 🟡 Onaylandı (89)             ┃
┃  2. 🟢 Sözleşme (156)            5. 🟣 Arşiv (67)                 ┃
┃  3. 🔴 Kalite (123)                                                ┃
┃                                                                     ┃
┃  🏢 EN AKTİF CORRESPONDENTS                                        ┃
┃  ─────────────────────────────────────────────────────────────     ┃
┃  1. ABC Tedarikçi A.Ş. (145)    4. GHI Ltd. (67)                 ┃
┃  2. DEF Müşteri Ltd. (98)       5. JKL A.Ş. (45)                 ┃
┃  3. XYZ Corp. (87)                                                 ┃
┃                                                                     ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

---

### Ekran Detayları

#### 1. 📊 Dashboard (Ana Ekran)
- Genel istatistikler (toplam doküman, boyut, büyüme)
- Task durumu (real-time)
- Büyüme trendi grafiği (ASCII chart)
- Top 5 Tags
- Top 5 Correspondents
- Top 5 Document Types
- Son eklenen dokümanlar (5 adet)
- Sistem sağlık durumu

#### 2. 📄 Documents (Doküman Listesi)
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 📄 DOKÜMANLAR (Toplam: 2,345)                        Sayfa: 1/47  ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                     ┃
┃ Filtre: [Tümü ▼]  Sırala: [Tarih ▼]  🔍 Ara: _______________      ┃
┃                                                                     ┃
┃ ID   │ Başlık                  │ Tip        │ Tarih      │ Boyut  ┃
┃━━━━━━┿━━━━━━━━━━━━━━━━━━━━━━━━━┿━━━━━━━━━━━━┿━━━━━━━━━━━━┿━━━━━━━━┃
┃ 2345 │ Fatura-ABC-2024-12     │ 🔵 Fatura  │ 2024-12-24 │ 2.3 MB ┃
┃ 2344 │ Sözleşme XYZ Ltd       │ 🟢 Sözleşme│ 2024-12-23 │ 5.1 MB ┃
┃ 2343 │ Kalite Raporu Q4       │ 🔴 Rapor   │ 2024-12-23 │ 8.7 MB ┃
┃ 2342 │ İrsaliye-DEF-001       │ 🟡 İrsaliye│ 2024-12-22 │ 1.2 MB ┃
┃ 2341 │ Teklif-GHI-2024        │ 🟣 Teklif  │ 2024-12-22 │ 3.4 MB ┃
┃                                                                     ┃
┃ [Enter] Detay  [D] İndir  [P] Önizleme  [←→] Sayfa  [Q] Geri     ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

**Özellikler:**
- Pagination (50 doküman/sayfa)
- Real-time filtreleme (tip, correspondent, tag, tarih)
- Sıralama (tarih, başlık, boyut)
- Full-text arama
- Detay görüntüleme
- İndirme
- Önizleme (ASCII preview veya URL)

#### 3. 📈 Statistics (İstatistikler)
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 📈 İSTATİSTİKLER & ANALİZ                                          ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                     ┃
┃ 📅 AYLIK BÜYÜME TRENDİ (Son 12 Ay)                                 ┃
┃                                                                     ┃
┃ 300 ┤                                              ▄▄▄             ┃
┃ 250 ┤                                    ▄▄▄     ▄▄███             ┃
┃ 200 ┤                          ▄▄▄     ▄▄███   ▄▄█████             ┃
┃ 150 ┤                ▄▄▄     ▄▄███   ▄▄█████ ▄▄███████             ┃
┃ 100 ┤      ▄▄▄     ▄▄███   ▄▄█████ ▄▄███████████████████           ┃
┃  50 ┤    ▄▄███   ▄▄█████ ▄▄█████████████████████████████           ┃
┃   0 └────┴───────┴───────┴───────┴───────┴───────┴────────         ┃
┃      Jan  Feb  Mar  Apr  May  Jun  Jul  Aug  Sep  Oct  Nov  Dec   ┃
┃                                                                     ┃
┃ 📊 TİP BAZLI DAĞILIM                                               ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ 🔵 Fatura      ████████████████████ 40% (936)                     ┃
┃ 🟢 Sözleşme    ███████████████ 30% (702)                          ┃
┃ 🔴 Rapor       ██████████ 20% (468)                               ┃
┃ 🟡 İrsaliye    █████ 10% (234)                                    ┃
┃                                                                     ┃
┃ 🏢 CORRESPONDENT BAZLI DAĞILIM                                     ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ ABC Tedarikçi  ████████████████ 35% (820)                         ┃
┃ DEF Müşteri    ████████████ 25% (586)                             ┃
┃ XYZ Corp       ██████████ 20% (468)                               ┃
┃ Diğer          ██████ 20% (471)                                    ┃
┃                                                                     ┃
┃ [R] Rapor Oluştur  [E] Export CSV  [Q] Geri                       ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

**Özellikler:**
- ASCII grafikler (plotext library)
- Trend analizi (günlük, haftalık, aylık, yıllık)
- Dağılım grafikleri (tip, correspondent, tag, storage path)
- Export (CSV, JSON)
- Rapor oluşturma

#### 4. 📋 Tasks (Task Monitor)
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ ⚡ TASK MONİTÖR                          🔄 Auto-refresh: 5s       ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                     ┃
┃ 📊 TASK ÖZET                                                       ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ 🔄 İşleniyor: 3        ✅ Başarılı (24h): 156                     ┃
┃ ⏳ Bekliyor: 5         ❌ Hatalı (24h): 2                          ┃
┃ ⏱️  Ort. Süre: 12.3s   📊 Throughput: 6.5 task/dk                 ┃
┃                                                                     ┃
┃ 🔄 AKTİF TASK'LAR                                                  ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ ID        │ Tip              │ Dosya          │ Durum   │ Süre    ┃
┃━━━━━━━━━━━┿━━━━━━━━━━━━━━━━━━┿━━━━━━━━━━━━━━━━┿━━━━━━━━━┿━━━━━━━━━┃
┃ abc-123   │ 📄 Consumption   │ fatura-01.pdf  │ 🔄 RUN  │ 8.2s   ┃
┃ def-456   │ 🔍 OCR           │ sozlesme.pdf   │ 🔄 RUN  │ 15.6s  ┃
┃ ghi-789   │ 🖼️  Thumbnail     │ rapor-q4.pdf   │ 🔄 RUN  │ 3.1s   ┃
┃                                                                     ┃
┃ ⏳ BEKLEYEN TASK'LAR (5)                                           ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ jkl-012   │ 📄 Consumption   │ irsaliye.pdf   │ ⏳ PEND │ -      ┃
┃ mno-345   │ 📄 Consumption   │ teklif-02.pdf  │ ⏳ PEND │ -      ┃
┃ ...       │                  │                │         │        ┃
┃                                                                     ┃
┃ ❌ SON HATALAR (2)                                                 ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ pqr-678   │ 📄 Consumption   │ corrupt.pdf    │ ❌ FAIL │ ERR    ┃
┃           │ Hata: Invalid PDF format                               ┃
┃                                                                     ┃
┃ [A] Auto-refresh On/Off  [C] Clear Completed  [Q] Geri            ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

**Özellikler:**
- Real-time task monitoring (async updates)
- Auto-refresh (1s, 5s, 10s, manual)
- Task filtreleme (status, type, date)
- Detaylı hata mesajları
- Task istatistikleri

#### 5. 📝 Logs (Log Viewer)
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 📝 LOG VIEWER                           🔄 Auto-scroll: ON        ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                     ┃
┃ Filtre: [ALL ▼]  Level: [ALL ▼]  🔍 Ara: _______________          ┃
┃                                                                     ┃
┃ Zaman     │ Level │ Grup                │ Mesaj                    ┃
┃━━━━━━━━━━━┿━━━━━━━┿━━━━━━━━━━━━━━━━━━━━━┿━━━━━━━━━━━━━━━━━━━━━━━━━┃
┃ 14:30:25  │ ✅ INFO│ document_consumer   │ Document #2345 added   ┃
┃ 14:30:18  │ ⚠️  WARN│ ocr                 │ Low quality scan       ┃
┃ 14:30:12  │ ✅ INFO│ classifier          │ Auto-tagged: Fatura    ┃
┃ 14:30:05  │ ❌ ERR │ document_consumer   │ Failed to parse PDF    ┃
┃ 14:29:58  │ ✅ INFO│ mail_fetcher        │ 3 emails retrieved     ┃
┃ 14:29:45  │ ✅ INFO│ thumbnail           │ Thumbnail generated    ┃
┃ ...                                                                 ┃
┃                                                                     ┃
┃ 📊 LOG İSTATİSTİKLER (Son 1 saat)                                  ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ ✅ INFO: 145    ⚠️  WARNING: 12    ❌ ERROR: 3                     ┃
┃                                                                     ┃
┃ [S] Auto-scroll  [F] Filtre  [E] Export  [C] Temizle  [Q] Geri   ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

**Özellikler:**
- Real-time log streaming
- Level filtreleme (INFO, WARNING, ERROR, DEBUG)
- Grup filtreleme
- Full-text search
- Auto-scroll
- Export (txt, json)
- Color-coded levels

#### 6. 🔍 Search (Gelişmiş Arama)
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 🔍 GELİŞMİŞ ARAMA                                                  ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                     ┃
┃ 🔍 Arama Sorgusu: ___________________________________________      ┃
┃                                                                     ┃
┃ 📅 Tarih Aralığı:                                                  ┃
┃    Başlangıç: [2024-01-01 ▼]  Bitiş: [2024-12-31 ▼]              ┃
┃                                                                     ┃
┃ 📋 Filtreler:                                                      ┃
┃    Doküman Tipi: [ Tümü ▼ ]                                       ┃
┃    Correspondent: [ Tümü ▼ ]                                      ┃
┃    Etiketler: [ Tümü ▼ ]                                          ┃
┃    Depolama Yolu: [ Tümü ▼ ]                                      ┃
┃                                                                     ┃
┃ 📏 Boyut:                                                          ┃
┃    Min: [___] MB    Max: [___] MB                                 ┃
┃                                                                     ┃
┃ [Enter] Ara  [R] Reset  [Q] Geri                                  ┃
┃                                                                     ┃
┃━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┃
┃ 📊 SONUÇLAR (23 doküman bulundu)                                   ┃
┃━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┃
┃                                                                     ┃
┃ 2345 │ Fatura-ABC-2024-12      │ 🔵 Fatura  │ 2.3 MB │ %98       ┃
┃ 2312 │ Fatura-ABC-2024-11      │ 🔵 Fatura  │ 1.8 MB │ %95       ┃
┃ 2287 │ ABC Tedarikçi Sözleşme  │ 🟢 Sözleşme│ 4.2 MB │ %87       ┃
┃ ...                                                                 ┃
┃                                                                     ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

**Özellikler:**
- Full-text search
- Advanced filtering
- Date range
- Size range
- Relevance scoring
- Export results

#### 7. 🏷️ Tags (Tag Yönetimi)
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 🏷️  TAG YÖNETİMİ                                                   ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                     ┃
┃ 📊 TAG İSTATİSTİKLERİ                                              ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ Toplam Tag: 24         En Çok Kullanılan: Fatura (234)            ┃
┃ Kullanılan: 20         En Az Kullanılan: Diğer (3)                ┃
┃ Kullanılmayan: 4       Ortalama: 97.7 dok/tag                     ┃
┃                                                                     ┃
┃ 🏷️  TAG LİSTESİ                                                    ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ ID │ Tag           │ Renk  │ Doküman │ Kullanım │ Trend           ┃
┃━━━━┿━━━━━━━━━━━━━━━┿━━━━━━━┿━━━━━━━━━┿━━━━━━━━━━┿━━━━━━━━━━━━━━━━┃
┃ 1  │ 🔵 Fatura     │ #a6ce │ 234     │ ████████ │ ▲ +12%         ┃
┃ 2  │ 🟢 Sözleşme   │ #b2df │ 156     │ █████    │ ▲ +8%          ┃
┃ 3  │ 🔴 Kalite     │ #fb91 │ 123     │ ████     │ ▼ -3%          ┃
┃ 4  │ 🟡 Onaylandı  │ #fdbf │ 89      │ ███      │ → 0%           ┃
┃ 5  │ 🟣 Arşiv      │ #cab2 │ 67      │ ██       │ ▲ +5%          ┃
┃ ...                                                                 ┃
┃                                                                     ┃
┃ [Enter] Detay  [S] Sırala  [Q] Geri                               ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

#### 8. ⚙️ Settings (Ayarlar)
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ ⚙️  AYARLAR                                                        ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                     ┃
┃ 🔗 BAĞLANTI AYARLARI                                               ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ API URL: http://172.50.1.10:8080/api/                             ┃
┃ Token: •••••••••••••••••••••••                                    ┃
┃ Bağlantı Durumu: 🟢 Bağlı (14:30:25)                              ┃
┃                                                                     ┃
┃ 🔄 GÜNCELLEME AYARLARI                                             ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ Dashboard Auto-refresh: [ 5s ▼ ]   (1s, 5s, 10s, 30s, Off)       ┃
┃ Task Monitor Refresh: [ 5s ▼ ]                                    ┃
┃ Log Auto-scroll: [ ON ▼ ]                                         ┃
┃                                                                     ┃
┃ 🎨 GÖRÜNÜM AYARLARI                                                ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ Tema: [ Dark ▼ ]            (Dark, Light, Auto)                   ┃
┃ Renk Şeması: [ Default ▼ ]  (Default, Monokai, Solarized)        ┃
┃ Sayfa Başına Kayıt: [ 50 ▼ ] (25, 50, 100)                       ┃
┃                                                                     ┃
┃ 🔔 BİLDİRİM AYARLARI                                               ┃
┃ ─────────────────────────────────────────────────────────────      ┃
┃ Task Başarısız: [ ON ▼ ]                                          ┃
┃ Error Log: [ ON ▼ ]                                               ┃
┃ Günlük Rapor: [ OFF ▼ ]                                           ┃
┃                                                                     ┃
┃ [S] Kaydet  [T] Test Bağlantısı  [R] Reset  [Q] Geri             ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

---

## 🛠️ Teknik Mimari

### Kullanılacak Teknolojiler

#### Core Framework
```python
# TUI Framework
textual==0.83.0           # Modern TUI framework (Textual CSS desteği)
rich==13.9.4              # Beautiful terminal output

# API Client
httpx==0.27.0             # Async HTTP client
pydantic==2.10.4          # Data validation

# Data Processing
pandas==2.2.3             # Data analysis
plotext==5.3.2            # Terminal plots

# Async
asyncio                   # Built-in async support

# CLI
typer==0.15.1             # CLI framework
click==8.1.8              # CLI utilities

# Config
python-dotenv==1.0.1      # Environment variables
pyyaml==6.0.2             # YAML config

# Utilities
python-dateutil==2.9.0    # Date parsing
humanize==4.11.0          # Human-readable sizes
tabulate==0.9.0           # Table formatting
```

### Proje Yapısı
```
era-cloud-monitor/
├── ecm/
│   ├── __init__.py
│   ├── __main__.py              # Entry point
│   ├── config.py                # Configuration management
│   ├── api/
│   │   ├── __init__.py
│   │   ├── client.py            # API client base
│   │   ├── documents.py         # Documents endpoint
│   │   ├── tasks.py             # Tasks endpoint
│   │   ├── logs.py              # Logs endpoint
│   │   ├── tags.py              # Tags endpoint
│   │   ├── correspondents.py    # Correspondents endpoint
│   │   └── statistics.py        # Statistics (calculated)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── document.py          # Document model
│   │   ├── task.py              # Task model
│   │   ├── log.py               # Log model
│   │   └── statistics.py        # Statistics model
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── app.py               # Main TUI app
│   │   ├── screens/
│   │   │   ├── __init__.py
│   │   │   ├── dashboard.py    # Dashboard screen
│   │   │   ├── documents.py    # Documents screen
│   │   │   ├── statistics.py   # Statistics screen
│   │   │   ├── tasks.py         # Tasks screen
│   │   │   ├── logs.py          # Logs screen
│   │   │   ├── search.py        # Search screen
│   │   │   ├── tags.py          # Tags screen
│   │   │   └── settings.py      # Settings screen
│   │   ├── widgets/
│   │   │   ├── __init__.py
│   │   │   ├── header.py        # Header widget
│   │   │   ├── footer.py        # Footer widget
│   │   │   ├── stats_card.py    # Statistics card
│   │   │   ├── document_list.py # Document list widget
│   │   │   ├── task_list.py     # Task list widget
│   │   │   └── chart.py         # Chart widget
│   │   └── styles/
│   │       └── app.tcss         # Textual CSS
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── cache.py             # Response caching
│   │   ├── formatters.py        # Data formatters
│   │   └── validators.py        # Input validators
│   └── cli.py                   # CLI commands
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_models.py
│   └── test_ui.py
├── config.yaml                  # Default config
├── .env.example                 # Environment template
├── requirements.txt
├── setup.py
├── README.md
└── LICENSE
```

### Config Dosyası (config.yaml)
```yaml
# Era Cloud DMS Monitor Configuration

api:
  url: "http://172.50.1.10:8080/api/"
  token: ""
  timeout: 30
  verify_ssl: true
  version: 5

refresh:
  dashboard: 5        # seconds
  tasks: 5
  logs: 3
  auto_scroll: true

display:
  theme: "dark"       # dark, light, auto
  color_scheme: "default"  # default, monokai, solarized
  items_per_page: 50
  date_format: "%Y-%m-%d %H:%M:%S"
  show_ids: true

notifications:
  task_failed: true
  error_log: true
  daily_report: false
  sound: false

cache:
  enabled: true
  ttl: 300            # seconds
  max_size: 100       # MB

logging:
  level: "INFO"       # DEBUG, INFO, WARNING, ERROR
  file: "ecm.log"
  max_size: 10        # MB
  backup_count: 5
```

---

## 📊 API İstek Örnekleri

### 1. Dashboard İstatistikleri
```python
# Total documents
GET /api/documents/?page_size=1
→ Response: {"count": 2345, "results": [...]}

# Documents added today
GET /api/documents/?added__date__gte=2024-12-24
→ Response: {"count": 12, "results": [...]}

# Documents this month
GET /api/documents/?added__month=12&added__year=2024
→ Response: {"count": 342, "results": [...]}

# Documents by type
GET /api/document_types/
→ Calculate distribution from document_count field

# Top tags
GET /api/tags/?ordering=-document_count&page_size=5
→ Response: [{"id": 1, "name": "Fatura", "document_count": 234}, ...]

# Recent documents
GET /api/documents/?ordering=-added&page_size=5
→ Response: [{"id": 2345, "title": "...", ...}, ...]
```

### 2. Task Monitoring
```python
# Active tasks
GET /api/tasks/?status=PENDING,STARTED
→ Response: {"count": 8, "results": [...]}

# Completed tasks (24h)
GET /api/tasks/?status=SUCCESS&date_done__gte=2024-12-23
→ Response: {"count": 156, "results": [...]}

# Failed tasks (24h)
GET /api/tasks/?status=FAILURE&date_done__gte=2024-12-23
→ Response: {"count": 2, "results": [...]}
```

### 3. Logs
```python
# Recent logs
GET /api/logs/?ordering=-created&page_size=50
→ Response: [{"id": 789, "level": "INFO", ...}, ...]

# Error logs only
GET /api/logs/?level=ERROR&ordering=-created
→ Response: [{"id": 788, "message": "...", ...}, ...]

# Logs by group
GET /api/logs/?group=document_consumer
→ Response: [...]
```

### 4. Search
```python
# Full-text search
GET /api/documents/?query=fatura+ABC
→ Response: {"count": 23, "results": [...]}

# Advanced filters
GET /api/documents/?query=fatura&document_type=3&correspondent=5&created__gte=2024-01-01
→ Response: {"count": 15, "results": [...]}
```

---

## 🎮 Klavye Kısayolları

```
GLOBAL
─────────────────────
[1-8]   → Ekran seçimi
[0]     → Çıkış
[Q]     → Geri / Çıkış
[H]     → Yardım
[R]     → Yenile
[/]     → Arama
[Esc]   → İptal / Geri

NAVIGATION
─────────────────────
[↑↓]    → Liste scroll
[←→]    → Sayfa değiştir
[Home]  → Liste başı
[End]   → Liste sonu
[PgUp]  → Sayfa yukarı
[PgDn]  → Sayfa aşağı

DOCUMENTS
─────────────────────
[Enter] → Detay
[D]     → Download
[P]     → Preview
[F]     → Filtre
[S]     → Sırala

TASKS
─────────────────────
[A]     → Auto-refresh toggle
[C]     → Clear completed
[E]     → View errors only

LOGS
─────────────────────
[S]     → Auto-scroll toggle
[F]     → Filtre
[E]     → Export
[C]     → Temizle

STATISTICS
─────────────────────
[R]     → Rapor oluştur
[E]     → Export CSV
[G]     → Grafik tipi değiştir
```

---

## 🔄 Real-time Update Stratejisi

### Auto-refresh Mekanizması
```python
import asyncio
from textual.app import ComposeResult
from textual.reactive import reactive

class DashboardScreen(Screen):
    refresh_interval: reactive[int] = reactive(5)
    auto_refresh: reactive[bool] = reactive(True)
    
    async def on_mount(self):
        if self.auto_refresh:
            self.set_interval(self.refresh_interval, self.update_data)
    
    async def update_data(self):
        # Fetch fresh data from API
        stats = await self.api.get_statistics()
        self.update_widgets(stats)
```

### WebSocket Support (Future)
```python
# İleride WebSocket desteği eklenebilir
# Paperless-ngx'in WebSocket desteği olmadığı için
# şimdilik polling kullanacağız
```

---

## 📦 Kurulum ve Kullanım

### Kurulum
```bash
# Repository clone
git clone https://github.com/palmiyeglobal/era-cloud-monitor.git
cd era-cloud-monitor

# Virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Dependencies
pip install -r requirements.txt

# Install package
pip install -e .

# Config
cp .env.example .env
nano .env  # API URL ve Token ayarla
```

### Kullanım
```bash
# Start monitoring
ecm

# veya alternatif
python -m ecm

# Specific screen
ecm --screen dashboard
ecm --screen tasks
ecm --screen logs

# Config dosyası belirt
ecm --config /path/to/config.yaml

# Debug mode
ecm --debug

# Version
ecm --version

# Help
ecm --help
```

### .env Dosyası
```bash
# Paperless-ngx API Configuration
PAPERLESS_API_URL=http://172.50.1.10:8080/api/
PAPERLESS_API_TOKEN=your-api-token-here

# Optional Settings
ECM_REFRESH_INTERVAL=5
ECM_THEME=dark
ECM_LOG_LEVEL=INFO
```

---

## 🚀 Geliştirme Roadmap

### Phase 1: MVP (v1.0.0) - 2 Hafta
- [x] Basic TUI framework
- [x] API client
- [x] Dashboard screen
- [x] Documents screen
- [x] Task monitor
- [x] Basic statistics

### Phase 2: Enhanced (v1.1.0) - 1 Hafta
- [ ] Advanced search
- [ ] Log viewer
- [ ] Tag management
- [ ] Export functionality
- [ ] Configuration screen

### Phase 3: Advanced (v1.2.0) - 1 Hafta
- [ ] Charts and graphs
- [ ] Notifications
- [ ] Report generation
- [ ] Caching layer
- [ ] Performance optimization

### Phase 4: Pro (v2.0.0) - Gelecek
- [ ] WebSocket support
- [ ] Multi-instance support
- [ ] Alerting rules
- [ ] Plugin system
- [ ] API for custom integrations

---

## 📈 Performans Hedefleri

- ✅ API response < 1s
- ✅ UI refresh < 500ms
- ✅ Memory usage < 100MB
- ✅ Startup time < 2s
- ✅ Real-time updates < 5s latency

---

## 🎯 Başarı Kriterleri

1. ✅ Kullanıcı dostu ve sezgisel arayüz
2. ✅ Real-time monitoring desteği
3. ✅ Hızlı ve responsive UI
4. ✅ Detaylı istatistikler ve raporlama
5. ✅ Kolay kurulum ve konfigürasyon
6. ✅ Cross-platform desteği
7. ✅ Kapsamlı dokümantasyon

---

**Son Güncelleme:** 24 Aralık 2025  
**Proje Sahibi:** Palmiye Global IT Department  
**İletişim:** rifat.duru@palmiyeglobal.com

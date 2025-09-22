# YouTube Dublaj Sistemi

Profesyonel web tabanlı video dublaj platformu. İngilizce YouTube videolarını Türkçe seslendirmek için yapay zeka destekli çözüm.

## Özellikler

- 🎥 **YouTube Video İndirme**: yt-dlp ile stabil video indirme
- 📝 **Otomatik Altyazı Çıkarma**: İngilizce altyazıları otomatik olarak çıkar
- 🌍 **Google Translate Entegrasyonu**: Kaliteli İngilizce-Türkçe çeviri
- 🗣️ **Yapay Zeka Seslendirme**: Microsoft Edge TTS ile doğal Türkçe ses
- 🎬 **Video-Ses Senkronizasyonu**: Mükemmel ağız hareketi uyumu
- 📱 **Modern Web Arayüzü**: Responsive ve kullanıcı dostu tasarım
- ⚡ **Gerçek Zamanlı İşlem**: Anlık durum takibi
- 🎛️ **Ses Seçenekleri**: Farklı ses tipleri (kadın/erkek)

## Teknoloji Stack

### Backend
- **FastAPI**: Modern, hızlı web framework
- **Python 3.8+**: Programlama dili
- **yt-dlp**: YouTube video indirme
- **googletrans**: Google Translate API
- **edge-tts**: Microsoft Edge TTS
- **ffmpeg-python**: Video işleme
- **Pydantic**: Veri doğrulama

### Frontend
- **HTML5/CSS3**: Modern arayüz
- **JavaScript**: Etkileşimli fonksiyonlar
- **Bootstrap 5**: Responsive tasarım
- **Font Awesome**: İkonlar

### Video İşleme
- **FFmpeg**: Video/Audio kodlama ve işleme
- **AAC Audio**: Yüksek kaliteli ses
- **H.264 Video**: Optimize video formatı

## Kurulum

### Gereksinimler
- Python 3.8+
- FFmpeg (sistemde kurulu olmalı)
- Chrome/Edge (TTS için)

### Adım 1: Depoyu klonlayın
```bash
git clone <repository-url>
cd glm-dublaj
```

### Adım 2: Sanal ortam oluşturun
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

### Adım 3: Bağımlılıkları yükleyin
```bash
pip install -r requirements.txt
```

### Adım 4: FFmpeg kurulumu

#### Ubuntu/Debian:
```bash
sudo apt update
sudo apt install ffmpeg
```

#### macOS:
```bash
brew install ffmpeg
```

#### Windows:
1. [FFmpeg resmi sitesinden](https://ffmpeg.org/download.html) indirin
2. PATH'e ekleyin

### Adım 5: Ortam değişkenlerini ayarlayın
```bash
cp .env.example .env
# .env dosyasını düzenleyin
```

### Adım 6: Uygulamayı çalıştırın
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Kullanım

### Web Arayüzü
1. Tarayıcınızda `http://localhost:8000` açın
2. YouTube URL'sini yapıştırın
3. Ses tipini seçin (kadın/erkek)
4. Kaliteyi seçin
5. "Dublajı Başlat" butonuna tıklayın
6. İşlem tamamlanınca videoyu indirin

### API Kullanımı

#### Dublaj Başlat
```bash
curl -X POST "http://localhost:8000/api/dub" \
     -H "Content-Type: application/json" \
     -d '{
       "youtube_url": "https://www.youtube.com/watch?v=VIDEO_ID",
       "voice_type": "female",
       "quality": "medium"
     }'
```

#### Durum Kontrolü
```bash
curl -X GET "http://localhost:8000/api/status/{task_id}"
```

#### Video İndirme
```bash
curl -X GET "http://localhost:8000/api/download/{task_id}" -o output.mp4
```

## Proje Yapısı

```
glm-dublaj/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI uygulaması
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py          # API rotaları
│   ├── models/
│   │   ├── __init__.py
│   │   └── dubbing_request.py # Veri modelleri
│   └── services/
│       ├── __init__.py
│       ├── dubbing_service.py # Ana dublaj servisi
│       ├── youtube_service.py # YouTube indirme
│       ├── subtitle_service.py # Altyazı işleme
│       ├── translation_service.py # Çeviri servisi
│       ├── tts_service.py     # Seslendirme servisi
│       └── video_service.py   # Video işleme
├── config/
│   ├── __init__.py
│   └── settings.py           # Ayarlar
├── static/
│   ├── css/
│   │   └── style.css          # Ana CSS
│   └── js/
│       └── app.js             # Frontend JavaScript
├── templates/
│   └── index.html            # Ana sayfa
├── uploads/                  # Geçici dosyalar
├── downloads/                # Tamamlanmış videolar
├── requirements.txt          # Python bağımlılıkları
├── .env.example             # Ortam değişkenleri şablonu
└── README.md               # Bu dosya
```

## Yapılandırma

### Ortam Değişkenleri

Aşağıdaki ortam değişkenlerini `.env` dosyasında ayarlayabilirsiniz:

```env
DEBUG=True
HOST=0.0.0.0
PORT=8000

# YouTube Ayarları
YOUTUBE_MAX_DURATION=3600
YOUTUBE_MAX_FILE_SIZE=104857600

# Çeviri Ayarları
TRANSLATION_BATCH_SIZE=5
TRANSLATION_RATE_LIMIT=0.1

# TTS Ayarları
TTS_VOICE_FEMALE=tr-TR-FulyaNeural
TTS_VOICE_MALE=tr-TR-AhmetNeural

# Video Kalitesi
VIDEO_QUALITY_HIGH=2500k
VIDEO_QUALITY_MEDIUM=1500k
VIDEO_QUALITY_LOW=800k
```

## Sorun Giderme

### Yaygın Sorunlar

1. **FFmpeg bulunamadı**:
   - FFmpeg'in doğru yüklendiğinden ve PATH'te olduğundan emin olun

2. **Video indirme başarısız**:
   - YouTube URL'sinin geçerli olduğundan emin olun
   - Video özel veya kısıtlanmış olmamalı

3. **Altyazı bulunamadı**:
   - Videonun İngilizce altyazısı olduğundan emin olun
   - Otomatik altyazılar kapalı olabilir

4. **Çeviri hatası**:
   - İnternet bağlantınızı kontrol edin
   - Google Translate API limitlerine ulaşılmış olabilir

5. **Seslendirme çalışmıyor**:
   - Sistemde Chrome veya Edge kurulu olduğundan emin olun
   - TTS servisinin çalıştığını kontrol edin

### Loglar

Logları `logs/dubbing.log` dosyasında bulabilirsiniz. Detaylı hata ayıklama için:

```bash
export LOG_LEVEL=DEBUG
python -m uvicorn app.main:app --reload
```

## Katkıda Bulunma

1. Depoyu fork edin
2. Feature branch oluşturun (`git checkout -b feature/AmazingFeature`)
3. Değişikliklerinizi commit edin (`git commit -m 'Add some AmazingFeature'`)
4. Branch'e push edin (`git push origin feature/AmazingFeature`)
5. Pull Request açın

## Lisans

Bu proje MIT Lisansı ile lisanslanmıştır. `LICENSE` dosyasına bakın.

## İletişim

Sorularınız ve önerileriniz için:
- Email: info@example.com
- GitHub Issues: [GitHub Issues](https://github.com/your-repo/issues)

## Sürüm Geçmişi

### v1.0.0 (2024-01-01)
- İlk sürüm
- YouTube video indirme
- İngilizce-Türkçe çeviri
- Yapay zeka seslendirme
- Web arayüzü
- API desteği
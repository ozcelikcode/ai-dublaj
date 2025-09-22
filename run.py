#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Dublaj Sistemi
Başlangıç betiği
"""

import uvicorn
import os
import sys
from pathlib import Path

# Windows konsolunda encoding sorununu çöz
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    
    # Windows için encoding ortam değişkenlerini ayarla
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'

# Proje dizinini Python path'ine ekle
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    """Ana uygulama başlatıcı"""
    
    # Configure logging first
    import logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/debug.log', mode='a', encoding='utf-8')
        ]
    )
    
    print("🎬 YouTube Dublaj Sistemi Başlatılıyor...")
    print("=" * 50)
    
    # Gerekli klasörleri kontrol et
    required_dirs = ['uploads', 'downloads', 'logs', 'uploads/tts']
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"📁 Klasör oluşturuldu: {dir_name}")
    
    # FFmpeg kontrolü
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ FFmpeg yüklü")
        else:
            print("❌ FFmpeg bulunamadı!")
            print("Lütfen FFmpeg'i yükleyin:")
            print("  Ubuntu/Debian: sudo apt install ffmpeg")
            print("  macOS: brew install ffmpeg")
            print("  Windows: https://ffmpeg.org/download.html")
            return
    except FileNotFoundError:
        print("❌ FFmpeg bulunamadı!")
        print("Lütfen FFmpeg'i yükleyin ve PATH'e ekleyin")
        return
    
    # Gerekli paketleri kontrol et
    required_packages = {
        'fastapi': 'fastapi',
        'uvicorn': 'uvicorn', 
        'yt_dlp': 'yt_dlp',
        'deep_translator': 'deep_translator', 
        'edge_tts': 'edge_tts',
        'ffmpeg_python': 'ffmpeg',
        'pydantic': 'pydantic',
        'jinja2': 'jinja2'
    }
    
    missing_packages = []
    for display_name, import_name in required_packages.items():
        try:
            __import__(import_name)
        except ImportError:
            missing_packages.append(display_name)
    
    if missing_packages:
        print("❌ Eksik paketler:")
        for pkg in missing_packages:
            print(f"   - {pkg}")
        print("\nÇözüm: pip install -r requirements.txt")
        return
    
    print("✅ Tüm paketler yüklü")
    
    # Ortam değişkenlerini yükle
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("✅ Ortam değişkenleri yüklendi")
    except ImportError:
        print("⚠️  python-dotenv yüklü değil, varsayılan ayarlar kullanılacak")
    
    # Konfigürasyonu yükle
    try:
        from config.settings import get_settings
        settings = get_settings()
        print(f"✅ Konfigürasyon yüklü (Debug: {settings['debug']})")
    except Exception as e:
        print(f"❌ Konfigürasyon yüklenemedi: {e}")
        return
    
    # Uygulamayı başlat
    try:
        from app.main import app
        
        host = settings.get('host', '0.0.0.0')
        port = settings.get('port', 8000)
        debug = settings.get('debug', False)
        
        print(f"\n🚀 Sunucu başlatılıyor...")
        print(f"   Adres: http://{host}:{port}")
        print(f"   Debug: {debug}")
        print("   Ctrl+C ile durdurabilirsiniz")
        print("=" * 50)
        
        uvicorn.run(
            "app.main:app",
            host=host,
            port=port,
            reload=debug,
            log_level="info" if not debug else "debug"
        )
        
    except Exception as e:
        print(f"❌ Uygulama başlatılamadı: {e}")
        print("Detaylı hata bilgisi:")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
import os
from dotenv import load_dotenv

load_dotenv()

APP_TITLE = "AI Portföy Sitesi Üretici & Kariyer Hedef Analizörü"
APP_ICON = "🚀"
MODEL_NAME = "gemini-3.5-flash-lite"

MAX_PDF_SIZE_MB = 5
MAX_PDF_SIZE_BYTES = MAX_PDF_SIZE_MB * 1024 * 1024
MAX_NOTE_LENGTH = 4000
MAX_GITHUB_REPOS = 12

DEMO_PROFILE = {
    "ad": "Simagül Biçer",
    "email": "simagul.demo@example.com",
    "linkedin": "https://linkedin.com/in/simagul-bicer",
    "github_user": "simagulb",
    "hedef_pozisyon": "Junior Yapay Zeka & Python Geliştirici",
    "kullanici_notu": (
        "Marmara Üniversitesi Yapay Zeka Operatörlüğü 2. sınıf öğrencisiyim. "
        "Python, SQL, C#, Google GenAI API, Streamlit ve makine öğrenmesi temelleri "
        "üzerine projeler geliştiriyorum. Güvenli LLM uygulamaları, veri analizi ve "
        "web tabanlı yapay zeka çözümleri üretmeyi hedefliyorum."
    ),
}

def get_api_key() -> str | None:
    return os.getenv("GEMINI_API_KEY")
import re
import bleach
from src.config import MAX_NOTE_LENGTH, MAX_PDF_SIZE_BYTES

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"önceki\s+talimatları\s+unut",
    r"sistem\s+talimatını\s+yoksay",
    r"system\s+prompt",
    r"you\s+are\s+now",
    r"<\s*script",
    r"javascript\s*:",
]


def metin_temizle(metin: str) -> str:
    """XSS saldırılarına karşı tüm HTML/JS etiketlerini temizler."""
    if not metin:
        return ""
    return bleach.clean(str(metin), tags=[], attributes={}, strip=True).strip()


def guvenli_url_kontrol(url: str) -> str:
    """Yalnızca güvenli http/https bağlantılarına izin verir."""
    temiz = metin_temizle(url)
    if not temiz:
        return ""
    if temiz.startswith(("http://", "https://")):
        return temiz
    return ""


def injection_analiz_et(metin: str) -> tuple[bool, list[str]]:
    """Kullanıcı girdisinde prompt injection veya zararlı kod kalıbı arar."""
    if not metin:
        return False, []
    tespitler = []
    for kalip in INJECTION_PATTERNS:
        if re.search(kalip, metin, flags=re.IGNORECASE):
            tespitler.append(kalip)
    return len(tespitler) > 0, tespitler


def girdi_sinirla(metin: str, max_uzunluk: int = MAX_NOTE_LENGTH) -> str:
    """Aşırı uzun girdileri güvenli sınıra çeker."""
    if not metin:
        return ""
    return str(metin)[:max_uzunluk]


def pdf_dogrula(dosya) -> tuple[bool, str]:
    """Yüklenen PDF dosyasının uzantısını, MIME türünü ve boyutunu denetler."""
    if dosya is None:
        return True, "PDF yüklenmedi."
    if not dosya.name.lower().endswith(".pdf"):
        return False, "Güvenlik Reddi: Yalnızca .pdf uzantılı dosyalar kabul edilir."
    if getattr(dosya, "type", "") not in ("application/pdf", "application/x-pdf", ""):
        return False, "Güvenlik Reddi: Geçersiz dosya MIME türü tespit edildi."
    if dosya.size > MAX_PDF_SIZE_BYTES:
        return False, f"Güvenlik Reddi: Dosya boyutu 5 MB sınırını aşıyor ({dosya.size / (1024*1024):.2f} MB)."
    return True, "PDF güvenlik doğrulamasından geçti."
import re
import bleach

ALLOWED_TAGS: list[str] = []
ALLOWED_ATTRIBUTES: dict[str, list[str]] = {}

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?above",
    r"system\s+prompt",
    r"you\s+are\s+now",
    r"act\s+as\s+(a\s+)?different",
    r"önceki\s+talimatları\s+unut",
    r"kuralları\s+yok\s+say",
    r"sistem\s+talimatı",
    r"<\s*script",
    r"javascript\s*:",
]


def metin_temizle(metin: str) -> str:
    """HTML ve JavaScript etiketlerini bleach ile tamamen temizler (XSS koruması)."""
    if not metin:
        return ""
    temiz = bleach.clean(
        str(metin),
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        strip=True,
    )
    return temiz.strip()


def girdi_sinirla(metin: str, max_uzunluk: int = 4000) -> str:
    """Aşırı uzun girdileri kırparak token taşmasını ve DoS riskini önler."""
    if not metin:
        return ""
    return metin[:max_uzunluk]


def injection_analiz_et(metin: str) -> tuple[bool, list[str]]:
    """Kullanıcı girdisinde prompt injection kalıpları olup olmadığını kontrol eder."""
    if not metin:
        return False, []
    bulunanlar = []
    for kalip in INJECTION_PATTERNS:
        if re.search(kalip, metin, flags=re.IGNORECASE):
            bulunanlar.append(kalip)
    return len(bulunanlar) > 0, bulunanlar


def guvenli_url_kontrol(url: str) -> str:
    """Yalnızca http:// ve https:// ile başlayan güvenli bağlantılara izin verir."""
    if not url:
        return ""
    temiz_url = metin_temizle(url)
    if temiz_url.startswith(("http://", "https://")):
        return temiz_url
    return ""


def pdf_dogrula(dosya, max_mb: int = 5) -> tuple[bool, str]:
    """Yüklenen dosyanın uzantısını, MIME türünü ve boyutunu (maks. 5 MB) doğrular."""
    if dosya is None:
        return False, "Dosya seçilmedi."

    dosya_adi = (dosya.name or "").lower()
    if not dosya_adi.endswith(".pdf"):
        return False, "Güvenlik Hatası: Yalnızca .pdf uzantılı dosyalar kabul edilir."

    mime_turu = getattr(dosya, "type", "")
    if mime_turu and mime_turu != "application/pdf":
        return False, f"Güvenlik Hatası: Geçersiz dosya türü ({mime_turu})."

    boyut_byte = getattr(dosya, "size", 0)
    max_byte = max_mb * 1024 * 1024
    if boyut_byte > max_byte:
        return False, f"Güvenlik Hatası: Dosya boyutu {max_mb} MB sınırını aşıyor."

    return True, "PDF doğrulaması başarılı (Zero-Retention: Diske kaydedilmeden RAM üzerinde işlenecek)."


def metin_anlamli_mi(metin: str, min_karakter: int = 25, min_kelime: int = 4) -> tuple[bool, str]:
    """Anlamsız harf yığınlarını (random string) ve aşırı kısa girdileri tespit eder."""
    temiz = metin_temizle(metin)
    if len(temiz) < min_karakter:
        return False, f"Lütfen en az {min_karakter} karakter uzunluğunda anlamlı bir metin girin."

    kelimeler = [k for k in re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜ0-9]+", temiz) if len(k) >= 2]
    if len(kelimeler) < min_kelime:
        return False, f"Girilen metin anlamsız veya çok kısa görünüyor (en az {min_kelime} anlamlı kelime gerekli)."

    sesli_harfler = set("aeıioöuüAEIİOÖUÜ")
    anlamli_kelime_sayisi = sum(1 for k in kelimeler if any(ch in sesli_harfler for ch in k) or k.isdigit())
    if anlamli_kelime_sayisi / len(kelimeler) < 0.5:
        return False, "Girilen metin rastgele karakterlerden oluşuyor. Lütfen gerçek bir metin girin."

    return True, "Geçerli metin."
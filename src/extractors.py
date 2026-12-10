import re
from collections import Counter
import requests
import PyPDF2
from src.config import MAX_GITHUB_REPOS
from src.security import metin_temizle, girdi_sinirla


def github_projeleri_cek(kullanici_adi: str) -> tuple[list[dict], str | None]:
    """GitHub REST API üzerinden kullanıcının herkese açık repolarını ve dil istatistiklerini çeker."""
    temiz_ad = re.sub(r"[^a-zA-Z0-9-]", "", kullanici_adi.strip())
    if not temiz_ad:
        return [], "Geçersiz GitHub kullanıcı adı."

    url = f"https://api.github.com/users/{temiz_ad}/repos?sort=updated&per_page={MAX_GITHUB_REPOS}"
    try:
        yanit = requests.get(url, headers={"Accept": "application/vnd.github.v3+json"}, timeout=10)
        if yanit.status_code == 404:
            return [], f"'{temiz_ad}' adlı GitHub kullanıcısı bulunamadı."
        if yanit.status_code == 403:
            return [], "GitHub API hız sınırına (rate limit) ulaşıldı, biraz sonra tekrar deneyin."
        if yanit.status_code != 200:
            return [], f"GitHub API hatası: HTTP {yanit.status_code}"

        ham_repolar = yanit.json()
        projeler = []
        for repo in ham_repolar:
            if repo.get("fork"):
                continue
            projeler.append({
                "ad": metin_temizle(repo.get("name", "")),
                "aciklama": metin_temizle(repo.get("description") or "Açıklama belirtilmemiş."),
                "dil": metin_temizle(repo.get("language") or "Belirtilmemiş"),
                "yildiz": int(repo.get("stargazers_count", 0)),
                "url": repo.get("html_url", ""),
                "guncelleme": (repo.get("updated_at") or "")[:10],
            })
        return projeler, None
    except requests.RequestException as hata:
        return [], f"GitHub bağlantı hatası: {hata}"


def dil_dagilimi_hesapla(projeler: list[dict]) -> dict[str, int]:
    """Çekilen projelerdeki programlama dillerinin dağılımını hesaplar."""
    diller = [p.get("dil", "Belirtilmemiş") for p in projeler if p.get("dil")]
    return dict(Counter(diller).most_common())


def pdf_cv_oku(dosya) -> tuple[str, str | None]:
    """Yüklenen PDF CV dosyasından yalnızca bellek içi (zero-retention) metin çıkarır."""
    if dosya is None:
        return "", None
    try:
        okuyucu = PyPDF2.PdfReader(dosya)
        parcalar = []
        for sayfa in okuyucu.pages[:10]:
            parcalar.append(sayfa.extract_text() or "")
        ham_metin = "\n".join(parcalar)
        temiz_metin = girdi_sinirla(metin_temizle(ham_metin), 5000)
        return temiz_metin, None
    except Exception as hata:
        return "", f"PDF okuma hatası: {hata}"
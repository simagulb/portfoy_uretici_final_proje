import io
import zipfile
from datetime import datetime
from src.security import metin_temizle, guvenli_url_kontrol

TEMALAR = {
    "Koyu Gece (Modern Slate)": {
        "bg": "#0f172a",
        "card": "#1e293b",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "accent": "#6366f1",
        "border": "#334155",
    },
    "Açık Minimalist (Kurumsal)": {
        "bg": "#f8fafc",
        "card": "#ffffff",
        "text": "#0f172a",
        "muted": "#475569",
        "accent": "#2563eb",
        "border": "#e2e8f0",
    },
    "Zümrüt Terminal (Geliştirici)": {
        "bg": "#090d16",
        "card": "#111827",
        "text": "#ecfdf5",
        "muted": "#6ee7b7",
        "accent": "#10b981",
        "border": "#1f2937",
    },
}


def html_sablon_olustur(
    ad: str,
    ai_veri: dict,
    tema_adi: str,
    email: str = "",
    github_user: str = "",
    linkedin_url: str = "",
) -> str:
    """XSS temizliğinden geçmiş güvenli, tek dosyalık responsive HTML portföy sayfası üretir."""
    t = TEMALAR.get(tema_adi, TEMALAR["Koyu Gece (Modern Slate)"])

    guvenli_ad = metin_temizle(ad) or "Aday Portföyü"
    guvenli_unvan = metin_temizle(ai_veri.get("unvan", "Yazılım & Yapay Zeka Geliştirici"))
    guvenli_hakkimda = metin_temizle(ai_veri.get("hakkimda", ""))
    guvenli_email = metin_temizle(email)
    guvenli_gh = metin_temizle(github_user)
    guvenli_li = guvenli_url_kontrol(linkedin_url)

    yetenekler = [metin_temizle(y) for y in ai_veri.get("one_cikan_yetenekler", []) if metin_temizle(y)]
    yetenek_html = "".join(f'<span class="tag">{y}</span>' for y in yetenekler)

    proje_kartlari = []
    for p in ai_veri.get("projeler", []):
        p_ad = metin_temizle(p.get("ad", "Proje"))
        p_aciklama = metin_temizle(p.get("aciklama", ""))
        p_tek = metin_temizle(p.get("teknolojiler", ""))
        p_url = guvenli_url_kontrol(p.get("url", ""))
        link_html = (
            f'<a href="{p_url}" target="_blank" rel="noopener noreferrer" class="btn-link">Kaynağı İncele &rarr;</a>'
            if p_url
            else ""
        )
        proje_kartlari.append(
            f"""
            <div class="card">
                <h3>{p_ad}</h3>
                <p>{p_aciklama}</p>
                <div class="tech">{p_tek}</div>
                {link_html}
            </div>
            """
        )
    projeler_html = "".join(proje_kartlari) or "<p>Henüz proje eklenmedi.</p>"

    iletisim_linkleri = []
    if guvenli_email:
        iletisim_linkleri.append(f'<a href="mailto:{guvenli_email}">E-posta</a>')
    if guvenli_gh:
        iletisim_linkleri.append(
            f'<a href="https://github.com/{guvenli_gh}" target="_blank" rel="noopener noreferrer">GitHub</a>'
        )
    if guvenli_li:
        iletisim_linkleri.append(
            f'<a href="{guvenli_li}" target="_blank" rel="noopener noreferrer">LinkedIn</a>'
        )
    iletisim_html = " &bull; ".join(iletisim_linkleri)

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{guvenli_ad} | Portföy</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: {t["bg"]};
            color: {t["text"]};
            line-height: 1.6;
            padding: 2.5rem 1.25rem;
        }}
        .container {{ max-width: 960px; margin: 0 auto; }}
        header {{
            background: {t["card"]};
            border: 1px solid {t["border"]};
            border-radius: 16px;
            padding: 2.25rem;
            margin-bottom: 1.75rem;
        }}
        h1 {{ font-size: 2.1rem; margin-bottom: 0.35rem; }}
        .role {{ color: {t["accent"]}; font-weight: 600; font-size: 1.1rem; margin-bottom: 1rem; }}
        .bio {{ color: {t["muted"]}; max-width: 72ch; }}
        .links {{ margin-top: 1.1rem; }}
        .links a {{ color: {t["accent"]}; text-decoration: none; font-weight: 600; }}
        section {{ margin-bottom: 2rem; }}
        h2 {{ font-size: 1.3rem; margin-bottom: 1rem; border-left: 4px solid {t["accent"]}; padding-left: 0.75rem; }}
        .tags {{ display: flex; flex-wrap: wrap; gap: 0.55rem; }}
        .tag {{
            background: {t["card"]};
            border: 1px solid {t["border"]};
            padding: 0.4rem 0.85rem;
            border-radius: 999px;
            font-size: 0.9rem;
        }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
            gap: 1.1rem;
        }}
        .card {{
            background: {t["card"]};
            border: 1px solid {t["border"]};
            border-radius: 14px;
            padding: 1.4rem;
            display: flex;
            flex-direction: column;
            gap: 0.6rem;
        }}
        .card p {{ color: {t["muted"]}; font-size: 0.95rem; }}
        .tech {{ font-size: 0.82rem; color: {t["accent"]}; font-weight: 600; }}
        .btn-link {{ margin-top: auto; color: {t["accent"]}; text-decoration: none; font-weight: 600; font-size: 0.9rem; }}
        footer {{ text-align: center; color: {t["muted"]}; font-size: 0.85rem; margin-top: 2.5rem; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>{guvenli_ad}</h1>
            <div class="role">{guvenli_unvan}</div>
            <p class="bio">{guvenli_hakkimda}</p>
            <div class="links">{iletisim_html}</div>
        </header>

        <section>
            <h2>Öne Çıkan Yetkinlikler</h2>
            <div class="tags">{yetenek_html}</div>
        </section>

        <section>
            <h2>Seçilmiş Projeler</h2>
            <div class="grid">{projeler_html}</div>
        </section>

        <footer>
            AI Portföy Sitesi Üretici ile oluşturulmuştur &bull; {datetime.now().strftime("%Y")}
        </footer>
    </div>
</body>
</html>
"""


def kariyer_raporu_md_olustur(
    ad: str,
    hedef_pozisyon: str,
    ai_veri: dict,
    mulakat_degerlendirme: dict | None = None,
    mulakat_sorusu: str = "",
    ats_sonuc: dict | None = None,
) -> str:
    """'Ne Var / Ne Olmalı?', mülakat ve ATS analiz sonuçlarını indirilebilir Markdown raporu olarak üretir."""
    guvenli_ad = metin_temizle(ad) or "Aday"
    guvenli_hedef = metin_temizle(hedef_pozisyon) or "Hedef Pozisyon"
    skor = ai_veri.get("hazirlik_skoru", 70)

    ne_var = "\n".join(f"- {metin_temizle(m)}" for m in ai_veri.get("ne_var_ozeti", []))
    ne_olmali = "\n".join(f"- {metin_temizle(m)}" for m in ai_veri.get("ne_olmali_onerileri", []))
    yol_haritasi = "\n".join(f"- {metin_temizle(m)}" for m in ai_veri.get("haftalik_yol_haritasi", []))

    rapor = f"""# Kariyer Hedef & Portföy Eksik Analizi Raporu

- **Aday:** {guvenli_ad}
- **Hedef Pozisyon:** {guvenli_hedef}
- **Hazırlık Skoru:** %{skor}
- **Rapor Tarihi:** {datetime.now().strftime("%d.%m.%Y %H:%M")}

---

## 1. Portföyde Ne Var? (Mevcut Güçlü Yönler)
{ne_var}

## 2. Portföyde Ne Olmalı? (Hedef Pozisyon İçin Somut Öneriler)
{ne_olmali}

## 3. 4 Haftalık Gelişim Yol Haritası
{yol_haritasi}
"""

    if mulakat_degerlendirme:
        m_puan = mulakat_degerlendirme.get("puan", 0)
        m_guclu = metin_temizle(mulakat_degerlendirme.get("guclu_yon", ""))
        m_oneri = metin_temizle(mulakat_degerlendirme.get("gelistirme_onerisi", ""))
        soru_satiri = f"- **Soru:** {metin_temizle(mulakat_sorusu)}\n" if mulakat_sorusu else ""
        rapor += f"""
---

## 4. Teknik Mülakat Simülasyonu Değerlendirmesi
{soru_satiri}- **Cevap Skoru:** {m_puan} / 100
- **Güçlü Yön:** {m_guclu}
- **Geliştirme Önerisi:** {m_oneri}
"""

    if ats_sonuc:
        ats_skor = ats_sonuc.get("ats_skoru", 0)
        eslesen = "\n".join(
            f"- {metin_temizle(k)}" for k in ats_sonuc.get("eslesen_anahtar_kelimeler", [])
        ) or "- Eşleşen anahtar kelime bulunamadı."
        eksik = "\n".join(
            f"- {metin_temizle(k)}" for k in ats_sonuc.get("eksik_anahtar_kelimeler", [])
        ) or "- Belirtilen eksik anahtar kelime yok."
        tavsiye = metin_temizle(ats_sonuc.get("basvuru_tavsiyesi", ""))
        rapor += f"""
---

## 5. Gerçek İş İlanı ATS Uyum Analizi
- **ATS Uyum Skoru:** %{ats_skor}

### Eşleşen Anahtar Kelimeler
{eslesen}

### İlanda Geçip Portföyde Eksik Olanlar
{eksik}

### Başvuru Öncesi Kritik Tavsiye
{tavsiye}
"""

    return rapor


def portfoy_zip_paketi_olustur(html_icerik: str, md_icerik: str, ad: str) -> bytes:
    """Portföy HTML dosyası, kariyer raporu ve GitHub Pages yayın rehberini tek ZIP paketinde birleştirir."""
    rehber = f"""AI PORTFÖY SİTESİ YAYINLAMA REHBERİ ({metin_temizle(ad)})
=======================================================

Bu paket içerisinde 3 dosya yer almaktadır:
1. index.html                -> Üretilen kişisel portföy web siteniz
2. kariyer_eksik_analizi.md  -> Ne Var / Ne Olmalı, mülakat ve ATS analiz raporunuz
3. YAYINLAMA_REHBERI.txt     -> Siteyi ücretsiz canlıya alma adımları

GitHub Pages ile 1 Dakikada Ücretsiz Yayınlama:
1. GitHub hesabınızda 'kullaniciadiniz.github.io' adında yeni bir Public depo açın.
2. Bu paketteki 'index.html' dosyasını deponun ana dizinine yükleyin.
3. Depo ayarlarından Settings -> Pages sekmesine girip 'main' dalını seçin ve Save'e basın.
4. Birkaç saniye içinde siteniz https://kullaniciadiniz.github.io adresinde yayına girecektir!
"""
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("index.html", html_icerik)
        zf.writestr("kariyer_eksik_analizi.md", md_icerik)
        zf.writestr("YAYINLAMA_REHBERI.txt", rehber)
    tampon.seek(0)
    return tampon.getvalue()
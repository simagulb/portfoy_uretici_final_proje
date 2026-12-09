import streamlit as st
import streamlit.components.v1 as components

from src.config import APP_TITLE, APP_ICON, DEMO_PROFILE, get_api_key
from src.security import (
    metin_temizle,
    injection_analiz_et,
    pdf_dogrula,
)
from src.extractors import github_projeleri_cek, pdf_cv_oku
from src.ai_engine import ai_portfoy_ve_analiz_uret
from src.generator import TEMALAR, html_sablon_olustur, kariyer_raporu_md_olustur

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")

if "guvenlik_loglari" not in st.session_state:
    st.session_state["guvenlik_loglari"] = []
if "github_repolar" not in st.session_state:
    st.session_state["github_repolar"] = []
if "sonuc_veri" not in st.session_state:
    st.session_state["sonuc_veri"] = None


def log_ekle(mesaj: str):
    st.session_state["guvenlik_loglari"].append(mesaj)


# --- YAN MENÜ (SIDEBAR) ---
with st.sidebar:
    st.header("⚙️ Sistem & Güvenlik Durumu")
    api_hazir = bool(get_api_key())
    if api_hazir:
        st.success("✅ GEMINI_API_KEY (.env) aktif")
    else:
        st.error("❌ GEMINI_API_KEY bulunamadı (.env kontrol edin)")

    st.markdown("---")
    st.subheader("🛡️ 5 Katmanlı Güvenlik Mimarisi")
    st.markdown(
        """
        - **1. Ortam İzolasyonu:** API anahtarı `.env` içinde tutulur.
        - **2. XSS Temizliği:** `bleach` ile HTML/JS etiketleri ayıklanır.
        - **3. Prompt Injection Kalkanı:** `<<< >>>` veri izolasyonu + kalıp taraması.
        - **4. Dosya Doğrulama:** Maksimum 5 MB ve yalnızca `.pdf` MIME kontrolü.
        - **5. Zero-Retention:** Yüklenen CV diske kaydedilmez, RAM'de işlenir.
        """
    )

    st.markdown("---")
    st.subheader("📋 Canlı Güvenlik Denetim Günlüğü")
    if st.session_state["guvenlik_loglari"]:
        for kayit in st.session_state["guvenlik_loglari"][-6:]:
            st.caption(kayit)
    else:
        st.caption("Henüz güvenlik olayı kaydedilmedi.")


# --- ANA BAŞLIK VE DEMO BUTONU ---
col_baslik, col_demo = st.columns([4, 1])
with col_baslik:
    st.title(f"{APP_ICON} {APP_TITLE}")
    st.caption(
        "GitHub projelerinizi ve PDF CV'nizi analiz ederek hedef pozisyonunuza özel portföy sitesi "
        "ve 'Ne Var / Ne Olmalı?' kariyer yol haritası üretir."
    )
with col_demo:
    st.write("")
    if st.button("⚡ Demo Veri Doldur", use_container_width=True):
        st.session_state["ad"] = DEMO_PROFILE["ad"]
        st.session_state["email"] = DEMO_PROFILE["email"]
        st.session_state["linkedin"] = DEMO_PROFILE["linkedin"]
        st.session_state["github_user"] = DEMO_PROFILE["github_user"]
        st.session_state["hedef_pozisyon"] = DEMO_PROFILE["hedef_pozisyon"]
        st.session_state["kullanici_notu"] = DEMO_PROFILE["kullanici_notu"]
        log_ekle("ℹ️ Demo profil verileri yüklendi.")
        st.rerun()

st.markdown("---")

# --- 1. ADAY BİLGİLERİ VE VERİ ÇEKME ---
st.subheader("1️⃣ Aday Bilgileri & Otomatik Veri Çekme")

c1, c2, c3 = st.columns(3)
with c1:
    ad = st.text_input("Ad Soyad *", key="ad", placeholder="Örn: Simagül Biçer")
    email = st.text_input("E-posta", key="email", placeholder="ornek@mail.com")
with c2:
    hedef_pozisyon = st.text_input(
        "Hedef Pozisyon *",
        key="hedef_pozisyon",
        placeholder="Örn: Junior Yapay Zeka Geliştirici",
    )
    linkedin = st.text_input("LinkedIn URL", key="linkedin", placeholder="https://linkedin.com/in/...")
with c3:
    github_user = st.text_input("GitHub Kullanıcı Adı", key="github_user", placeholder="Örn: simagulb")
    tema_adi = st.selectbox("Portföy Teması", list(TEMALAR.keys()))

col_gh, col_pdf = st.columns(2)

with col_gh:
    st.markdown("**🔗 GitHub API Veri Çekici**")
    if st.button("GitHub Repolarını Çek", use_container_width=True):
        if not github_user.strip():
            st.warning("Lütfen önce GitHub kullanıcı adını girin.")
        else:
            with st.spinner("GitHub API üzerinden repolar çekiliyor..."):
                repolar, hata = github_projeleri_cek(github_user)
                if hata:
                    st.error(hata)
                    log_ekle(f"⚠️ GitHub API uyarısı: {hata}")
                else:
                    st.session_state["github_repolar"] = repolar
                    st.success(f"{len(repolar)} adet herkese açık repo başarıyla çekildi!")
                    log_ekle(f"✅ GitHub API: {len(repolar)} repo doğrulandı.")

    secili_repolar = []
    if st.session_state["github_repolar"]:
        repo_adlari = [r["ad"] for r in st.session_state["github_repolar"]]
        secilen_adlar = st.multiselect(
            "Portföye dahil edilecek projeleri seçin:",
            options=repo_adlari,
            default=repo_adlari[:6],
        )
        secili_repolar = [
            r for r in st.session_state["github_repolar"] if r["ad"] in secilen_adlar
        ]

with col_pdf:
    st.markdown("**📄 PDF CV Yükleyici (Maks. 5 MB - Zero Retention)**")
    yuklenen_pdf = st.file_uploader("Özgeçmişinizi yükleyin (.pdf)", type=["pdf"])
    cv_metni = ""
    if yuklenen_pdf is not None:
        gecerli, mesaj = pdf_dogrula(yuklenen_pdf)
        if not gecerli:
            st.error(mesaj)
            log_ekle(f"🚨 {mesaj}")
        else:
            st.success(mesaj)
            log_ekle("✅ PDF güvenlik kontrolünden geçti (RAM üzerinde okundu).")
            cv_metni, pdf_hata = pdf_cv_oku(yuklenen_pdf)
            if pdf_hata:
                st.error(pdf_hata)
            elif cv_metni:
                with st.expander("Çıkarılan CV Metnini Önizle"):
                    st.text(cv_metni[:1200] + ("..." if len(cv_metni) > 1200 else ""))

kullanici_notu = st.text_area(
    "Kendiniz, projeleriniz ve hedefleriniz hakkında ek notlar:",
    key="kullanici_notu",
    height=110,
    placeholder="Bildiğiniz teknolojileri, aldığınız eğitimleri ve hedeflediğiniz alanı kısaca yazın...",
)

# --- 2. AI ANALİZİ VE PORTFÖY ÜRETİMİ ---
st.markdown("---")
if st.button("🚀 Yapay Zeka ile Portföy & Hedef Analizi Üret", type="primary", use_container_width=True):
    if not ad.strip() or not hedef_pozisyon.strip():
        st.warning("Lütfen en azından **Ad Soyad** ve **Hedef Pozisyon** alanlarını doldurun.")
    elif not api_hazir:
        st.error("API anahtarı eksik olduğu için üretim başlatılamadı.")
    else:
        birlesik_girdi = f"{ad}\n{hedef_pozisyon}\n{kullanici_notu}\n{cv_metni}"
        supheli, kaliplar = injection_analiz_et(birlesik_girdi)
        if supheli:
            log_ekle(f"🛡️ Prompt Injection girişimi izole edildi ({len(kaliplar)} kalıp).")
            st.warning(
                "Güvenlik Bildirimi: Girdide şüpheli komut kalıpları algılandı ve <<< >>> veri izolasyonu ile etkisizleştirildi."
            )
        else:
            log_ekle("✅ Girdi güvenlik taraması temiz.")

        with st.spinner("Gemini hedeflerinizi analiz ediyor ve portföyünüzü oluşturuyor..."):
            try:
                ai_sonuc = ai_portfoy_ve_analiz_uret(
                    ad=ad,
                    hedef_pozisyon=hedef_pozisyon,
                    kullanici_notu=kullanici_notu,
                    github_projeleri=secili_repolar,
                    cv_metni=cv_metni,
                )
                st.session_state["sonuc_veri"] = {
                    "ad": metin_temizle(ad),
                    "hedef": metin_temizle(hedef_pozisyon),
                    "email": email,
                    "github_user": github_user,
                    "linkedin": linkedin,
                    "tema": tema_adi,
                    "ai": ai_sonuc,
                }
                log_ekle("✅ Portföy HTML ve kariyer raporu güvenli şekilde üretildi.")
            except Exception as hata:
                st.error(f"AI üretim sırasında hata oluştu: {hata}")

# --- 3. SONUÇLAR, EKSİK ANALİZİ VE İNDİRME ---
if st.session_state["sonuc_veri"]:
    kayit = st.session_state["sonuc_veri"]
    ai_veri = kayit["ai"]

    st.markdown("---")
    st.subheader("2️⃣ Hedef Pozisyon Analizi: Ne Var / Ne Olmalı?")

    skor = ai_veri.get("hazirlik_skoru", 70)
    st.metric(label=f"'{kayit['hedef']}' Hedefi Hazırlık Skoru", value=f"%{skor}")
    st.progress(skor / 100)

    col_var, col_olmali, col_plan = st.columns(3)
    with col_var:
        st.success("✅ Portföyde Ne Var? (Güçlü Yönler)")
        for madde in ai_veri.get("ne_var_ozeti", []):
            st.markdown(f"- {metin_temizle(madde)}")

    with col_olmali:
        st.warning("🎯 Portföyde Ne Olmalı? (Hedef Öneriler)")
        for madde in ai_veri.get("ne_olmali_onerileri", []):
            st.markdown(f"- {metin_temizle(madde)}")

    with col_plan:
        st.info("🗓️ 4 Haftalık Gelişim Yol Haritası")
        for adim in ai_veri.get("haftalik_yol_haritasi", []):
            st.markdown(f"- {metin_temizle(adim)}")

    st.markdown("---")
    st.subheader("3️⃣ Canlı Portföy Sitesi Önizleme & İndirme")

    html_cikti = html_sablon_olustur(
        ad=kayit["ad"],
        ai_veri=ai_veri,
        tema_adi=kayit["tema"],
        email=kayit["email"],
        github_user=kayit["github_user"],
        linkedin_url=kayit["linkedin"],
    )
    md_rapor = kariyer_raporu_md_olustur(
        ad=kayit["ad"],
        hedef_pozisyon=kayit["hedef"],
        ai_veri=ai_veri,
    )

    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            label="⬇️ Portföy Sitesini İndir (index.html)",
            data=html_cikti,
            file_name="index.html",
            mime="text/html",
            use_container_width=True,
        )
    with dl2:
        st.download_button(
            label="⬇️ Kariyer Eksik Analizi Raporunu İndir (.md)",
            data=md_rapor,
            file_name="kariyer_eksik_analizi.md",
            mime="text/markdown",
            use_container_width=True,
        )

    components.html(html_cikti, height=680, scrolling=True)
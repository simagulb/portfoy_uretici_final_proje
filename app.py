import streamlit as st
import streamlit.components.v1 as components

from src.config import APP_TITLE, APP_ICON, DEMO_PROFILE, get_api_key
from src.security import (
    metin_temizle,
    injection_analiz_et,
    pdf_dogrula,
    metin_anlamli_mi,
)
from src.extractors import github_projeleri_cek, dil_dagilimi_hesapla, pdf_cv_oku
from src.ai_engine import (
    ai_portfoy_ve_analiz_uret,
    mulakat_cevabi_degerlendir,
    is_ilani_ats_analizi,
)
from src.generator import (
    TEMALAR,
    html_sablon_olustur,
    kariyer_raporu_md_olustur,
    portfoy_zip_paketi_olustur,
)

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")

if "guvenlik_loglari" not in st.session_state:
    st.session_state["guvenlik_loglari"] = []
if "github_repolar" not in st.session_state:
    st.session_state["github_repolar"] = []
if "sonuc_veri" not in st.session_state:
    st.session_state["sonuc_veri"] = None
if "mulakat_degerlendirme" not in st.session_state:
    st.session_state["mulakat_degerlendirme"] = None
if "son_mulakat_sorusu" not in st.session_state:
    st.session_state["son_mulakat_sorusu"] = ""
if "ats_sonuc" not in st.session_state:
    st.session_state["ats_sonuc"] = None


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
        - **4. Dosya & Girdi Doğrulama:** Maks. 5 MB `.pdf` MIME + anlamsız metin filtresi.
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

        dil_sayilari = dil_dagilimi_hesapla(secili_repolar)
        if dil_sayilari:
            with st.expander("📊 Seçili Projelerin Dil Dağılımı", expanded=True):
                st.bar_chart(dil_sayilari, height=180)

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
                st.session_state["mulakat_degerlendirme"] = None
                st.session_state["son_mulakat_sorusu"] = ""
                st.session_state["ats_sonuc"] = None
                log_ekle("✅ Portföy HTML, kariyer raporu ve mülakat soruları üretildi.")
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

    # --- CANLI PORTFÖY METİN DÜZENLEYİCİ ---
    st.markdown("---")
    st.subheader("3️⃣ Canlı Portföy Sitesi Önizleme & İndirme")

    with st.expander("✏️ Portföy Başlık ve Hakkımda Metnini Canlı Düzenle"):
        duzenli_unvan = st.text_input(
            "Profesyonel Unvan",
            value=ai_veri.get("unvan", ""),
            key="edit_unvan",
        )
        duzenli_hakkimda = st.text_area(
            "Hakkımda Özeti",
            value=ai_veri.get("hakkimda", ""),
            height=90,
            key="edit_hakkimda",
        )
        ai_veri["unvan"] = metin_temizle(duzenli_unvan)
        ai_veri["hakkimda"] = metin_temizle(duzenli_hakkimda)

    html_cikti = html_sablon_olustur(
        ad=kayit["ad"],
        ai_veri=ai_veri,
        tema_adi=tema_adi,
        email=kayit["email"],
        github_user=kayit["github_user"],
        linkedin_url=kayit["linkedin"],
    )
    md_rapor = kariyer_raporu_md_olustur(
        ad=kayit["ad"],
        hedef_pozisyon=kayit["hedef"],
        ai_veri=ai_veri,
        mulakat_degerlendirme=st.session_state["mulakat_degerlendirme"],
        mulakat_sorusu=st.session_state["son_mulakat_sorusu"],
        ats_sonuc=st.session_state["ats_sonuc"],
    )
    zip_paketi = portfoy_zip_paketi_olustur(
        html_icerik=html_cikti,
        md_icerik=md_rapor,
        ad=kayit["ad"],
    )

    dl1, dl2, dl3 = st.columns(3)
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
            label="⬇️ Kariyer Analizi Raporunu İndir (.md)",
            data=md_rapor,
            file_name="kariyer_eksik_analizi.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with dl3:
        st.download_button(
            label="📦 Tüm Yayın Paketini İndir (.zip)",
            data=zip_paketi,
            file_name="portfoy_yayin_paketi.zip",
            mime="application/zip",
            use_container_width=True,
        )

    components.html(html_cikti, height=680, scrolling=True)

    # --- 4. İNTERAKTİF TEKNİK MÜLAKAT SİMÜLATÖRÜ ---
    sorular = ai_veri.get("mulakat_sorulari", [])
    if sorular:
        st.markdown("---")
        st.subheader("4️⃣ Hedef Pozisyona Özel Teknik Mülakat Simülatörü")
        st.caption(
            "Yapay zeka, projelerinize ve hedeflediğiniz pozisyona göre size özel teknik sorular hazırladı. "
            "Bir soru seçip cevabınızı test edin!"
        )

        secilen_soru = st.selectbox("Mülakat Sorusu Seçin:", options=sorular)
        aday_cevabi = st.text_area(
            "Cevabınız:",
            height=100,
            placeholder="Teknik yaklaşımınızı, kullandığınız yöntemleri ve nedenlerini kısaca açıklayın...",
        )

        if st.button("🎯 Cevabımı Yapay Zeka ile Değerlendir"):
            gecerli_c, mesaj_c = metin_anlamli_mi(aday_cevabi, min_karakter=15, min_kelime=3)
            if not gecerli_c:
                st.warning(mesaj_c)
                log_ekle("⚠️ Geçersiz/anlamsız mülakat cevabı engellendi.")
            else:
                supheli_m, _ = injection_analiz_et(aday_cevabi)
                if supheli_m:
                    log_ekle("🛡️ Mülakat cevabında şüpheli kalıp izole edildi.")
                with st.spinner("Cevabınız teknik mülakat kriterlerine göre değerlendiriliyor..."):
                    try:
                        deg = mulakat_cevabi_degerlendir(
                            hedef_pozisyon=kayit["hedef"],
                            soru=secilen_soru,
                            aday_cevabi=aday_cevabi,
                        )
                        st.session_state["mulakat_degerlendirme"] = deg
                        st.session_state["son_mulakat_sorusu"] = secilen_soru
                        log_ekle(f"✅ Mülakat cevabı değerlendirildi (Puan: {deg.get('puan')}/100).")
                    except Exception as hata:
                        st.error(f"Değerlendirme hatası: {hata}")

        if st.session_state["mulakat_degerlendirme"]:
            deg = st.session_state["mulakat_degerlendirme"]
            st.metric("Mülakat Cevap Skoru", f"{deg.get('puan', 70)} / 100")
            st.success(f"**Güçlü Yön:** {metin_temizle(deg.get('guclu_yon', ''))}")
            st.info(f"**Geliştirme Önerisi:** {metin_temizle(deg.get('gelistirme_onerisi', ''))}")

    # --- 5. GERÇEK İŞ İLANI ATS UYUM ANALİZÖRÜ ---
    st.markdown("---")
    st.subheader("5️⃣ Gerçek İş İlanı ATS Uyum Analizörü")
    st.caption(
        "Başvurmayı düşündüğünüz gerçek bir iş ilanının metnini aşağıya yapıştırın; "
        "portföyünüzün o ilana uyum skorunu ve eksik anahtar kelimeleri görelim."
    )

    ilan_metni = st.text_area(
        "İş İlanı Metni:",
        height=120,
        placeholder="LinkedIn veya Kariyer.net'ten kopyaladığınız iş ilanı metnini buraya yapıştırın...",
    )

    if st.button("🔍 İlan Uyumunu & Eksik Anahtar Kelimeleri Analiz Et"):
        gecerli_i, mesaj_i = metin_anlamli_mi(ilan_metni, min_karakter=30, min_kelime=5)
        if not gecerli_i:
            st.warning(mesaj_i)
            log_ekle("⚠️ Geçersiz/anlamsız iş ilanı metni engellendi.")
        else:
            supheli_i, _ = injection_analiz_et(ilan_metni)
            if supheli_i:
                log_ekle("🛡️ İş ilanı metninde şüpheli kalıp izole edildi.")
            with st.spinner("Portföyünüz iş ilanı kriterleriyle karşılaştırılıyor..."):
                try:
                    ats = is_ilani_ats_analizi(ai_veri=ai_veri, ilan_metni=ilan_metni)
                    st.session_state["ats_sonuc"] = ats
                    log_ekle(f"✅ ATS ilan uyumu analiz edildi (Skor: %{ats.get('ats_skoru')}).")
                except Exception as hata:
                    st.error(f"ATS analiz hatası: {hata}")

    if st.session_state["ats_sonuc"]:
        ats = st.session_state["ats_sonuc"]
        ats_skor = ats.get("ats_skoru", 70)
        st.metric("İş İlanı ATS Uyum Skoru", f"%{ats_skor}")
        st.progress(ats_skor / 100)

        col_eslesen, col_eksik = st.columns(2)
        with col_eslesen:
            st.success("✅ Portföyde Eşleşen Anahtar Kelimeler")
            for k in ats.get("eslesen_anahtar_kelimeler", []):
                st.markdown(f"- {metin_temizle(k)}")
        with col_eksik:
            st.warning("⚠️ İlanda Geçip Portföyde Eksik Olanlar")
            for k in ats.get("eksik_anahtar_kelimeler", []):
                st.markdown(f"- {metin_temizle(k)}")

        st.info(f"💡 **Başvuru Öncesi Kritik Tavsiye:** {metin_temizle(ats.get('basvuru_tavsiyesi', ''))}")
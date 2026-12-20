# 🚀 AI Portföy Sitesi Üretici & Kariyer Hedef Analizörü

Kullanıcının mevcut projelerini (**GitHub API**), özgeçmişini (**PDF CV**) ve teknik bilgilerini hedeflediği pozisyona göre analiz ederek kişiselleştirilmiş **HTML/CSS portföy sitesi**, **"Ne Var / Ne Olmalı?" kariyer yol haritası**, **teknik mülakat simülasyonu** ve **gerçek iş ilanı ATS uyum analizi** üreten yapay zeka uygulamasıdır.

---

## 🎯 Somut Özellikler ve Modüller

* **Otomatik Veri Çekme (`src/extractors.py`):** GitHub REST API üzerinden kullanıcının herkese açık repolarını çeker, programlama dili dağılımını grafikleştirir ve yüklenen PDF CV'den bellek içi (*zero-retention*) metin çıkarır.
* **Hedef Odaklı Portföy Üretimi (`src/ai_engine.py`):** Hedef pozisyona uygun profesyonel unvan, hakkımda metni, öne çıkan yetkinlikler ve proje açıklamaları üretir; arayüz üzerinden **canlı metin düzenleme** imkânı sunar.
* **"Ne Var / Ne Olmalı?" Eksik Analizi:** Mevcut güçlü yönleri, hedef pozisyon için eklenmesi gereken somut beceri/proje hedeflerini, yüzdelik hazırlık skorunu ve 4 haftalık çalışma planını çıkarır.
* **Gerçek İş İlanı ATS Uyum Analizörü:** Kullanıcının yapıştırdığı gerçek bir iş ilanı metni ile üretilen portföyü karşılaştırarak ATS uyum skorunu, eşleşen/eksik anahtar kelimeleri ve başvuru tavsiyesini sunar.
* **İnteraktif Teknik Mülakat Simülatörü:** Adayın projelerine ve hedef pozisyonuna özel 3 teknik mülakat sorusu üretir; adayın yazdığı cevabı 100 üzerinden puanlayıp güçlü yön ve geliştirme önerisi verir.
* **Çoklu Çıktı & Tek Tıkla Yayın Paketi (`src/generator.py`):** 3 farklı tema seçenekli responsive `index.html`, `kariyer_eksik_analizi.md` raporu ve GitHub Pages yayınlama rehberi içeren `portfoy_yayin_paketi.zip` dosyasını tek tıkla indirir.

---

## 🏗️ Modüler Klasör Yapısı

* **`.streamlit/config.toml`**: Uygulama koyu tema ayarları ve 5 MB yükleme sınırı
* **`src/config.py`**: Ortam değişkenleri, model yapılandırması ve tek tıkla demo profili
* **`src/security.py`**: XSS temizliği (`bleach`), Prompt Injection kalıp taraması, PDF doğrulama ve anlamsız metin filtresi
* **`src/extractors.py`**: GitHub API veri çekici, dil dağılımı hesaplayıcı ve PDF CV okuyucu
* **`src/ai_engine.py`**: Gemini API entegrasyonu, `<<< >>>` veri izolasyonu, exponential backoff (503/429 koruması), mülakat değerlendirme ve ATS analizi
* **`src/generator.py`**: Responsive HTML/CSS şablon, Markdown rapor ve `.zip` yayın paketi üreticisi
* **`tests/test_security.py`**: XSS, Prompt Injection, URL güvenliği ve anlamsız metin filtresi birim testleri
* **`app.py`**: Streamlit ana kullanıcı arayüzü ve canlı güvenlik denetim günlüğü

---

## 🛡️ 5 Katmanlı Güvenlik Mimarisi

1. **Ortam İzolasyonu:** `GEMINI_API_KEY` yalnızca `.env` dosyasında saklanır ve `.gitignore` ile sürüm kontrolünden hariç tutulur.
2. **XSS Koruması (`bleach`):** Kullanıcı ve model çıktılarındaki zararlı HTML/JavaScript etiketleri ayıklanır; URL alanları yalnızca `http://` ve `https://` protokolleriyle sınırlandırılır.
3. **Prompt Injection Kalkanı:** Kullanıcı girdileri `<<< >>>` ayraçlarıyla sistem talimatlarından izole edilir, bilinen enjeksiyon kalıpları taranır ve yan paneldeki canlı denetim günlüğüne kaydedilir.
4. **Dosya & Girdi Doğrulama:** Yalnızca `.pdf` uzantısı, `application/pdf` MIME türü ve maksimum **5 MB** dosya boyutu kabul edilir; rastgele/anlamsız karakter girdileri API'ye gitmeden `metin_anlamli_mi` filtresiyle engellenir.
5. **Zero-Retention (Sıfır Veri Saklama):** Yüklenen PDF özgeçmişler diske yazılmaz, yalnızca RAM üzerinde işlenip oturum sonunda temizlenir.

---

## ⚙️ Kurulum, Test ve Çalıştırma

1. Bağımlılıkları yükleyin: `pip install -r requirements.txt`
2. `.env` dosyasını oluşturup `GEMINI_API_KEY=your_api_key_here` satırını ekleyin.
3. Güvenlik ve girdi doğrulama testlerini çalıştırın: `python tests/test_security.py`
4. Uygulamayı başlatın: `streamlit run app.py`
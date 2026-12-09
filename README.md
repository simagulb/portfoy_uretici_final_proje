# 🚀 AI Portföy Sitesi Üretici & Kariyer Hedef Analizörü

Kullanıcının mevcut projelerini (**GitHub API**), özgeçmişini (**PDF CV**) ve teknik yetkinliklerini hedeflediği kariyer pozisyonuna göre analiz ederek kişiselleştirilmiş, tek dosyalık responsive **HTML/CSS portföy sitesi** ve somut **"Ne Var / Ne Olmalı?" gelişim yol haritası** üreten yapay zeka uygulamasıdır.

---

## 🎯 Temel Özellikler

* **Otomatik Veri Çekme:** GitHub REST API üzerinden kullanıcının açık repolarını ve dillerini otomatik listeler; yüklenen PDF CV'den bellek içi (*zero-retention*) metin çıkarır.
* **Hedef Pozisyona Göre Özelleştirme:** Seçilen pozisyona uygun profesyonel unvan, biyografi, yetkinlik etiketleri ve proje açıklamaları oluşturur.
* **"Ne Var / Ne Olmalı?" Eksik Analizi:** Mevcut güçlü yönleri özetler, hedef pozisyon için eklenmesi gereken somut beceri/proje hedeflerini belirler ve 4 haftalık çalışma planı sunar.
* **Çift Çıktı İndirme:** Canlı önizlenen **Koyu Gece / Açık Minimalist / Zümrüt Terminal** temalı `index.html` portföy sitesini ve `kariyer_eksik_analizi.md` raporunu tek tıkla indirir.

---

## 🏗️ Proje Mimarisi

* **`.streamlit/config.toml`**: Özel koyu tema ve 5 MB yükleme sınırı
* **`src/__init__.py`**: Paket tanımlayıcı
* **`src/config.py`**: Ortam değişkenleri, sabitler ve demo profili
* **`src/security.py`**: XSS temizliği (`bleach`), Prompt Injection tespiti ve PDF doğrulama
* **`src/extractors.py`**: GitHub API ve PDF CV veri çıkarıcıları
* **`src/ai_engine.py`**: Gemini API entegrasyonu, `<<< >>>` veri izolasyonu ve retry/backoff mekanizması
* **`src/generator.py`**: HTML/CSS portföy sitesi ve Markdown kariyer raporu üreticisi
* **`tests/test_security.py`**: Otomatik güvenlik doğrulama testleri
* **`app.py`**: Streamlit ana kullanıcı arayüzü
* **`.env.example` / `.gitignore` / `requirements.txt`**: Ortam şablonu, güvenlik izolasyonu ve bağımlılıklar

---

## 🛡️ 5 Katmanlı Güvenlik Mimarisi

1. **Ortam Değişkeni İzolasyonu:** `GEMINI_API_KEY` yalnızca `.env` dosyasında saklanır ve `.gitignore` ile sürüm kontrolünden hariç tutulur.
2. **XSS Koruması (`bleach`):** Kullanıcı ve model çıktılarındaki tüm zararlı HTML/JavaScript etiketleri temizlenir; URL alanları yalnızca `http://` ve `https://` protokolleriyle sınırlandırılır.
3. **Prompt Injection Kalkanı:** Kullanıcı verileri `<<<KULLANICI_VERISI>>>` ayraçlarıyla sistem talimatlarından izole edilir ve enjeksiyon kalıpları taranır.
4. **Dosya & Girdi Doğrulama:** Yalnızca `.pdf` uzantısı, geçerli MIME türü ve maksimum **5 MB** dosya boyutu kabul edilir.
5. **Zero-Retention (Sıfır Veri Saklama):** Yüklenen CV dosyaları diske yazılmaz, yalnızca RAM üzerinde işlenip oturum sonunda temizlenir.

---

## ⚙️ Kurulum ve Çalıştırma

1. Bağımlılıkları yükleyin: `pip install -r requirements.txt`
2. `.env` dosyanızı oluşturup içine `GEMINI_API_KEY=your_api_key_here` satırını ekleyin.
3. Güvenlik testlerini çalıştırın: `python tests/test_security.py`
4. Uygulamayı başlatın: `streamlit run app.py`
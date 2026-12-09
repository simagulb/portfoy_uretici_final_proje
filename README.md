# 🚀 AI Portföy Sitesi Üretici & Kariyer Hedef Analizörü

Kullanıcıların mevcut projelerini (GitHub), özgeçmişlerini (PDF CV) ve teknik yetkinliklerini **hedefledikleri kariyer pozisyonuna** göre analiz eden; eksik analizi (*Gap Analysis*) yaparak kişiselleştirilmiş, güvenli ve yayına hazır kişisel portföy web sitesi üreten yapay zeka uygulamasıdır.

## ✨ Öne Çıkan Özellikler

* **Çok Kaynaklı Veri Çekme (Data Extraction):** GitHub REST API üzerinden kullanıcı repolarını ve dillerini otomatik çeker, PDF formatındaki CV'leri bellek içi (in-memory) ayrıştırır.
* **Hedef Odaklı Eksik Analizi (*Ne Var / Ne Olmalı?*):** Seçilen hedef pozisyona (Yapay Zeka Mühendisi, Backend Geliştirici vb.) göre kullanıcının mevcut güçlü yönlerini ve öğrenmesi/eklemesi gereken teknolojileri raporlar.
* **Otomatik HTML5/CSS3 Web Sitesi Üretimi:** Yapılandırılmış JSON çıktısını modern/kurumsal web şablonlarına işleyerek canlı önizleme ve tek tıkla `index.html` indirme imkânı sunar.
* **5 Katmanlı Güvenlik Mimarisi:**
  1. `.env` ile API anahtarı izolasyonu
  2. `<<< >>>` sınırlandırıcı bloklar ile *Prompt Injection* koruması
  3. `bleach` kütüphanesi ile *XSS (Zararlı HTML/JS)* temizliği
  4. PDF yüklemelerinde 5 MB boyut ve format doğrulaması
  5. *Zero-Retention* (Sunucuda kalıcı kişisel veri tutmama) ilkesi

## 🛠️ Kullanılan Teknolojiler

* **Arayüz & Backend:** Python, Streamlit
* **Yapay Zeka Motoru:** Google GenAI SDK (`gemini-2.5-flash`)
* **Veri İşleme & Güvenlik:** Requests, PyPDF2, Bleach, Python-Dotenv

## ⚙️ Kurulum ve Çalıştırma

1. Depoyu bilgisayarınıza klonlayın:
   ```bash
   git clone [https://github.com/KULLANICI_ADIN/portfoy_uretici_final_proje.git](https://github.com/KULLANICI_ADIN/portfoy_uretici_final_proje.git)
   cd portfoy_uretici_final_proje
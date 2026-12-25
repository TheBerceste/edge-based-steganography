# Edge-Based Dynamic Image Steganography

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green?logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Matrix%20Ops-013243?logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-orange)

Görüntülerin düz (homojen) bölgeleri yerine insan gözünün değişikliklere daha az duyarlı olduğu **yüksek dokulu kenar (edge) piksellerine** dinamik olarak veri gizleyen Python tabanlı steganografi projesi.

---

## Proje Yol Haritası

- [x] **H1 – Kenar Maskeleme ve Kapasite Analizi:** Gauss filtreleme, Sobel & Canny kenar tespiti ve 10 farklı test görüntüsü üzerinde dinamik kapasite hesabı.
- [x] **H2 – Dinamik LSB Veri Gizleme ve Çözme:** Sadece Canny kenar piksellerine veri gömen `encode` ve kayıpsız geri okuyan `decode` modülleri.
- [x] **H3 – Bozulma ve Kalite Analizi:** PSNR, SSIM, Histogram karşılaştırmaları ve gürültü (Gauss / Tuz-Biber) dayanıklılık testleri.
- [x] **H4 – Karşılaştırma ve Arayüz:** Klasik LSB ile performans kıyaslaması ve kullanıcı dostu CLI/arayüz entegrasyonu.

---

## Örnek Kenar Tespiti Çıktısı (H1)

![Kenar Tespiti Karşılaştırması](outputs/rapor_karsilastirma.png)

---

## Deneysel Kapasite Sonuçları (10 Test Görüntüsü)

Her kenar pikseline 1 bit veri gizleneceği varsayımıyla (1 karakter = 8 bit) elde edilen sonuçlar, veri gizleme kapasitesinin yalnızca çözünürlüğe değil doğrudan **görüntünün doku yoğunluğuna** bağlı olduğunu göstermektedir:

| Dosya | Çözünürlük | Kenar Pikseli | Kenar Oranı (%) | Tahmini Kapasite (Karakter) |
| :--- | :---: | :---: | :---: | :---: |
| `image1.jpg` | 1280x862 | 151.394 | 13.72% | ~18.924 |
| `image2.jpg` | 612x398 | 20.008 | 8.21% | ~2.501 |
| `image3.jpg` | 612x408 | 19.858 | 7.95% | ~2.482 |
| `image4.jpg` | 800x1200 | 3.709 | 0.39% | ~463 |
| `image5.jpg` | 736x1104 | 16.064 | 1.98% | ~2.008 |
| `image6.jpg` | 736x981 | 15.818 | 2.19% | ~1.977 |
| `image7.jpg` | 1000x667 | 11.371 | 1.70% | ~1.421 |
| `image8.jpg` | 736x1104 | 12.889 | 1.59% | ~1.611 |
| `image9.jpg` | 736x736 | 8.247 | 1.52% | ~1.030 |
| `image10.jpg` | 822x1250 | 19.623 | 1.91% | ~2.452 |

---

## Dinamik LSB Encode / Decode Doğrulaması (H2)

LSB değişikliğinin çözme aşamasında kenar maskesini kaydırmasını önlemek için Canny maskesi **`img & 0xFE`** (en anlamsız bitleri sıfırlanmış görüntü) üzerinden üretilmektedir. Türkçe karakter destekli (UTF-8) 120 baytlık test mesajı (`<<<END>>>` sonlandırma işaretiyle toplam **1032 bit**), 10 test görüntüsünün tamamına kayıpsız PNG formatında gömülmüş ve **10/10 (%100)** doğrulukla geri okunmuştur:

| Dosya | Kenar Pikseli | Gömülen Bit | Kapasite Kullanımı (%) | Decode Doğrulaması |
| :--- | :---: | :---: | :---: | :---: |
| `image1.jpg` | 151.661 | 1032 | 0.68% | BAŞARILI (%100) |
| `image2.jpg` | 19.753 | 1032 | 5.22% | BAŞARILI (%100) |
| `image3.jpg` | 19.650 | 1032 | 5.25% | BAŞARILI (%100) |
| `image4.jpg` | 3.708 | 1032 | 27.83% | BAŞARILI (%100) |
| `image5.jpg` | 15.994 | 1032 | 6.45% | BAŞARILI (%100) |
| `image6.jpg` | 16.056 | 1032 | 6.43% | BAŞARILI (%100) |
| `image7.jpg` | 11.790 | 1032 | 8.75% | BAŞARILI (%100) |
| `image8.jpg` | 13.288 | 1032 | 7.77% | BAŞARILI (%100) |
| `image9.jpg` | 8.289 | 1032 | 12.45% | BAŞARILI (%100) |
| `image10.jpg` | 20.098 | 1032 | 5.13% | BAŞARILI (%100) |

---

## Kalite Analizi (PSNR, SSIM, Histogram) ve Klasik LSB Karşılaştırması (H3 & H4)

![Histogram ve Piksel Fark Haritası](outputs/h3_histogram_ve_fark.png)

10 test görüntüsünde **Kenar Tabanlı Dinamik LSB** ile **Klasik Sıralı LSB** yöntemlerinin karşılaştırma sonuçları:

| Dosya | Kenar PSNR (dB) | Kenar SSIM | Klasik PSNR (dB) | Klasik SSIM |
| :--- | :---: | :---: | :---: | :---: |
| `image1.jpg` | 86.16 | 1.000000 | 86.26 | 1.000000 |
| `image2.jpg` | 79.79 | 1.000000 | 79.64 | 0.999999 |
| `image3.jpg` | 79.87 | 1.000000 | 79.66 | 1.000000 |
| `image4.jpg` | 85.51 | 1.000000 | 85.35 | 1.000000 |
| `image5.jpg` | 84.90 | 1.000000 | 84.92 | 1.000000 |
| `image6.jpg` | 84.28 | 1.000000 | 83.89 | 1.000000 |
| `image7.jpg` | 83.97 | 1.000000 | 83.98 | 1.000000 |
| `image8.jpg` | 84.92 | 1.000000 | 84.92 | 1.000000 |
| `image9.jpg` | 82.98 | 1.000000 | 83.22 | 1.000000 |
| `image10.jpg` | 85.88 | 1.000000 | 85.88 | 1.000000 |

### Gürültü Dayanıklılık Testleri (`image1_stego.png`)
- **Gauss Gürültüsü ($\sigma = 2$):** BOZULDU *(Maske / Delimiter Kaybı)*
- **Tuz-Biber Gürültüsü (%1):** BOZULDU *(Maske / Delimiter Kaybı)*

*Not:* Elde edilen **79.79–86.16 dB PSNR** ve **1.000000 SSIM** değerleri görsel kalitenin neredeyse kayıpsız korunduğunu, fark haritası ise değişikliğin klasik LSB'deki gibi düz bölgelerde toplanmak yerine yüksek dokulu kenarlara dağıldığını göstermektedir. Gürültü testleri ise uzamsal alan (LSB) yöntemlerinin piksel bozulmalarına karşı doğal hassasiyetini doğrulamaktadır.

---

## Kurulum ve Çalıştırma

### 1. Repoyu Klonlayın
```powershell
git clone [https://github.com/TheBerceste/edge-based-steganography.git](https://github.com/TheBerceste/edge-based-steganography.git)
cd edge-based-steganography
```

### 2. Sanal Ortam Oluşturun ve Bağımlılıkları Kurun
```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install opencv-python numpy matplotlib
```

### 3. Kenar Tespiti ve Kapasite Analizini Çalıştırın (H1)
```powershell
python h1.py
```

### 4. Dinamik LSB Encode/Decode ve Kalite Analizlerini Çalıştırın (H2 & H3)
```powershell
python h2.py
python h3.py
```

### 5. Etkileşimli CLI Prototipini Başlatın (H4)
```powershell
python main.py
```

---

## Klasör Yapısı

```text
edge-based-steganography/
├── images/                          # Test görüntüleri
├── outputs/
│   ├── rapor_karsilastirma.png      # H1: Sobel & Canny karşılaştırma grafiği
│   ├── h3_histogram_ve_fark.png     # H3: Histogram ve piksel fark haritası
│   └── stego/                       # H2: Kayıpsız PNG stego-görüntüler
├── h1.py                            # H1: Gauss, Sobel, Canny ve kapasite analizi
├── h2.py                            # H2: img & 0xFE tutarlı dinamik LSB encode/decode
├── h3.py                            # H3-H4: PSNR, SSIM, histogram, klasik LSB ve gürültü testi
├── main.py                          # H4: Etkileşimli CLI prototipi
├── .gitignore
└── README.md
```

---

## Geliştirici

**İlayda Dinçer** – Samsun Üniversitesi, Yazılım Mühendisliği  
Ders: *YZM209 – Sayısal Görüntü İşleme*

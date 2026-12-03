# Edge-Based Dynamic Image Steganography

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green?logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Matrix%20Ops-013243?logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-orange)

Görüntülerin düz (homojen) bölgeleri yerine insan gözünün değişikliklere daha az duyarlı olduğu **yüksek dokulu kenar (edge) piksellerine** dinamik olarak veri gizleyen Python tabanlı steganografi projesi.

---

## Proje Yol Haritası

- [x] **H1 – Kenar Maskeleme ve Kapasite Analizi:** Gauss filtreleme, Sobel & Canny kenar tespiti ve 10 farklı test görüntüsü üzerinde dinamik kapasite hesabı.
- [ ] **H2 – Dinamik LSB Veri Gizleme ve Çözme:** Sadece Canny kenar piksellerine veri gömen `encode` ve kayıpsız geri okuyan `decode` modülleri.
- [ ] **H3 – Bozulma ve Kalite Analizi:** PSNR, SSIM, Histogram karşılaştırmaları ve gürültü (Gauss / Tuz-Biber) dayanıklılık testleri.
- [ ] **H4 – Karşılaştırma ve Arayüz:** Klasik LSB ile performans kıyaslaması ve kullanıcı dostu CLI/arayüz entegrasyonu.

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

### 3. Kenar Tespiti ve Kapasite Analizini Çalıştırın
```powershell
python h1.py
```

---

## Klasör Yapısı

```text
edge-based-steganography/
├── images/                  # Test görüntüleri
├── outputs/                 # Canny kenar maskeleri ve karşılaştırma grafiği
├── h1.py                    # H1: Gauss, Sobel, Canny ve kapasite analizi
├── .gitignore
└── README.md
```

---

## Geliştirici

**İlayda Dinçer** – Samsun Üniversitesi, Yazılım Mühendisliği  
Ders: *YZM209 – Sayısal Görüntü İşleme*

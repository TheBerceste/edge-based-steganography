import os
import cv2
import numpy as np
import matplotlib.pyplot as plt

#klasör oluştur, zaten varsa hata verme devam et

input_dir = "images"
output_dir = "outputs"
os.makedirs(output_dir, exist_ok=True)

# Sadece resim dosyalarını al
gecerli_uzantilar = (".jpg", ".jpeg", ".png", ".bmp")

#klasör içindeki tüm dosyaların adını liste olarak getir
#klasörde yanlışlıkla metin dosyası veya gizli sistem dosyası varsa onları eler
dosyalar = sorted([f for f in os.listdir(input_dir) if f.lower().endswith(gecerli_uzantilar)])

if len(dosyalar) == 0:
    raise FileNotFoundError("images klasöründe hiç görsel bulunamadı!")

#terminaldeki çıktının düzgün durması için şeyler
print(f"{'Dosya':<15} | {'Çözünürlük':<12} | {'Kenar Pikseli':<14} | {'Oran (%)':<9} | {'Kapasite (Karakter)'}")
print("-" * 78)

ornekler = []  # Rapor için ilk 4 görselin karşılaştırmasını saklayacağız

#klasör adı ile dosya adını işletim sistemine uygun şekilde birleştirir,fotoğraf bozuksa veya okunmazsa hata vermek yerine atlar
for dosya in dosyalar:
    yol = os.path.join(input_dir, dosya)
    img = cv2.imread(yol)
    if img is None:
        print(f"Okunamadı: {dosya}")
        continue

#sırayla rgb ve gri ton dönüşümü yapar 5x5 filtre ile görüntüyü yumuşatır, sobel ve canny kenar maskelerini çıkarır.
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Sobel
    sobel_x = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)
    sobel = cv2.convertScaleAbs(cv2.magnitude(sobel_x, sobel_y))

    # Canny
    canny = cv2.Canny(blurred, 50, 150)

    # Kapasite hesaplama
    h, w = canny.shape # yükseklik ve genişlik alır
    toplam = canny.size
    kenar = np.count_nonzero(canny)
    oran = (kenar / toplam) * 100
    kapasite = kenar // 8  # 1 karakter = 8 bit

    print(f"{dosya:<15} | {f'{w}x{h}':<12} | {kenar:<14} | {oran:<9.2f} | ~{kapasite} karakter")

    # Her görselin Canny maskesini kaydet
    isim = os.path.splitext(dosya)[0] #dosya adını uzantıdan ayırır böylece çıktıyı daha temiz kaydederiz
    cv2.imwrite(os.path.join(output_dir, f"{isim}_canny.png"), canny) #üretilen w-b maskeyi outputsa png kaydeder.

    if len(ornekler) < 4:
        ornekler.append((dosya, img_rgb, sobel, canny)) #ilk 4 fotoyu orneklere ekler

# Rapora eklemek için ilk 4 görselin tek sayfada toplu karşılaştırmasını kaydet
#4 satır 3 sütunlu ızgara açar
fig, axes = plt.subplots(len(ornekler), 3, figsize=(12, 3 * len(ornekler)))
if len(ornekler) == 1:
    axes = [axes]

for i, (dosya, rgb, sobel, canny) in enumerate(ornekler): #listeyi gezerken hem sıra numarasını hem de veriyi aynı anda verir
    axes[i][0].imshow(rgb)
    axes[i][0].set_title(f"{dosya} - Orijinal")
    axes[i][1].imshow(sobel, cmap="gray")
    axes[i][1].set_title("Sobel Kenarları")
    axes[i][2].imshow(canny, cmap="gray")
    axes[i][2].set_title("Canny Maskesi")
    for j in range(3):
        axes[i][j].axis("off")

plt.tight_layout()
plt.savefig(os.path.join(output_dir, "rapor_karsilastirma.png"), dpi=150)
print("\nTüm kenar maskeleri ve 'outputs/rapor_karsilastirma.png' başarıyla kaydedildi!")
import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
from h2 import encode_image, decode_image, text_to_bits


def hesapla_ssim(img1, img2):
    """
    OpenCV ve NumPy kullanarak standart SSIM (Yapısal Benzerlik İndeksi) hesaplar.
    1.0 değeri iki görüntünün birebir aynı olduğunu gösterir.
    """
    g1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY).astype(np.float64)
    g2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY).astype(np.float64)

    C1 = (0.01 * 255) ** 2
    C2 = (0.03 * 255) ** 2

    mu1 = cv2.GaussianBlur(g1, (11, 11), 1.5)
    mu2 = cv2.GaussianBlur(g2, (11, 11), 1.5)

    mu1_sq = mu1 ** 2
    mu2_sq = mu2 ** 2
    mu1_mu2 = mu1 * mu2

    sigma1_sq = cv2.GaussianBlur(g1 ** 2, (11, 11), 1.5) - mu1_sq
    sigma2_sq = cv2.GaussianBlur(g2 ** 2, (11, 11), 1.5) - mu2_sq
    sigma12 = cv2.GaussianBlur(g1 * g2, (11, 11), 1.5) - mu1_mu2

    ssim_map = ((2 * mu1_mu2 + C1) * (2 * sigma12 + C2)) / (
        (mu1_sq + mu2_sq + C1) * (sigma1_sq + sigma2_sq + C2)
    )
    return float(ssim_map.mean())


def encode_klasik_lsb(image_path, secret_text, output_path):
    """
    Karşılaştırma için Klasik Sıralı LSB yöntemi:
    Kenar ayrımı yapmadan sol üstten başlayarak sırayla Mavi kanala veri gömer.
    """
    img = cv2.imread(image_path)
    bits = text_to_bits(secret_text)
    stego = img.copy()

    h, w, _ = stego.shape
    bit_idx = 0
    for y in range(h):
        for x in range(w):
            if bit_idx >= len(bits):
                break
            stego[y, x, 0] = (int(stego[y, x, 0]) & 0xFE) | int(bits[bit_idx])
            bit_idx += 1
        if bit_idx >= len(bits):
            break

    cv2.imwrite(output_path, stego)
    return stego


def gurultu_testi(stego_path, orijinal_mesaj):
    """
    H4: Stego görüntüye Gauss ve Tuz-Biber gürültüsü ekleyip
    LSB yönteminin gürültüye dayanıklılığını test eder.
    """
    stego = cv2.imread(stego_path)
    os.makedirs(os.path.join("outputs", "noise"), exist_ok=True)

    # 1. Gauss Gürültüsü (hafif gürültü: standart sapma = 2)
    gauss = np.random.normal(0, 2, stego.shape).astype(np.int16)
    stego_gauss = np.clip(stego.astype(np.int16) + gauss, 0, 255).astype(np.uint8)
    gauss_path = os.path.join("outputs", "noise", "test_gauss.png")
    cv2.imwrite(gauss_path, stego_gauss)

    # 2. Tuz-Biber (Salt & Pepper) Gürültüsü (%1 piksel bozulması)
    stego_sp = stego.copy()
    oran = 0.01
    h, w, _ = stego_sp.shape
    piksel_sayisi = int(h * w * oran)
    for _ in range(piksel_sayisi // 2):
        y, x = np.random.randint(0, h), np.random.randint(0, w)
        stego_sp[y, x] = [255, 255, 255]  # Tuz (beyaz)
        y, x = np.random.randint(0, h), np.random.randint(0, w)
        stego_sp[y, x] = [0, 0, 0]        # Biber (siyah)
    sp_path = os.path.join("outputs", "noise", "test_salt_pepper.png")
    cv2.imwrite(sp_path, stego_sp)

    sonuclar = {}
    for ad, yol in [("Gauss Gürültüsü", gauss_path), ("Tuz-Biber Gürültüsü", sp_path)]:
        try:
            cozulen = decode_image(yol)
            sonuclar[ad] = "BAŞARILI" if cozulen == orijinal_mesaj else "BOZULDU (Metin Hatalı)"
        except Exception:
            sonuclar[ad] = "BOZULDU (Maske/Delimiter Kaybı)"
    return sonuclar


def histogram_ve_fark_grafiği_olustur(orijinal, stego_kenar, stego_klasik, kayit_yolu):
    """
    Orijinal vs. Kenar Tabanlı Stego için Mavi kanal histogramı ve
    değişen piksellerin yerini (fark haritası) görselleştirir.
    """
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    # Mavi kanal histogram karşılaştırması
    hist_orig = cv2.calcHist([orijinal], [0], None, [256], [0, 256])
    hist_stego = cv2.calcHist([stego_kenar], [0], None, [256], [0, 256])

    axes[0, 0].plot(hist_orig, color="blue", label="Orijinal", alpha=0.8)
    axes[0, 0].plot(hist_stego, color="red", linestyle="--", label="Kenar Tabanlı Stego", alpha=0.8)
    axes[0, 0].set_title("Mavi Kanal Histogram Karşılaştırması")
    axes[0, 0].set_xlabel("Piksel Yoğunluğu (0-255)")
    axes[0, 0].set_ylabel("Piksel Sayısı")
    axes[0, 0].legend()

    # Orijinal görüntü
    axes[0, 1].imshow(cv2.cvtColor(orijinal, cv2.COLOR_BGR2RGB))
    axes[0, 1].set_title("Orijinal Görüntü (image1.jpg)")
    axes[0, 1].axis("off")

    # Değişen piksellerin konumu (görünmesi için 255 ile çarpıldı)
    fark_kenar = cv2.absdiff(orijinal[:, :, 0], stego_kenar[:, :, 0]) * 255
    fark_klasik = cv2.absdiff(orijinal[:, :, 0], stego_klasik[:, :, 0]) * 255

    axes[1, 0].imshow(fark_kenar, cmap="hot")
    axes[1, 0].set_title("Kenar Tabanlı LSB: Değişen Pikseller (Kenarlara Dağılmış)")
    axes[1, 0].axis("off")

    axes[1, 1].imshow(fark_klasik, cmap="hot")
    axes[1, 1].set_title("Klasik LSB: Değişen Pikseller (Sol Üstte Yoğunlaşmış)")
    axes[1, 1].axis("off")

    plt.tight_layout()
    plt.savefig(kayit_yolu, dpi=150)
    plt.close()


def tum_analizleri_calistir():
    input_dir = "images"
    stego_dir = os.path.join("outputs", "stego")
    klasik_dir = os.path.join("outputs", "classic_stego")
    os.makedirs(stego_dir, exist_ok=True)
    os.makedirs(klasik_dir, exist_ok=True)

    gizli_mesaj = (
        "YZM209 Sayısal Görüntü İşleme - Kenar Tabanlı Dinamik LSB Steganografi "
        "Test Mesajı (İlayda Dinçer - 251478050)"
    )

    dosyalar = sorted(
        [f for f in os.listdir(input_dir) if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp"))]
    )

    print(
        f"{'Dosya':<13} | {'Kenar PSNR (dB)':<15} | {'Kenar SSIM':<10} | {'Klasik PSNR (dB)':<16} | {'Klasik SSIM'}"
    )
    print("-" * 78)

    ilk_orijinal = None
    ilk_kenar = None
    ilk_klasik = None

    for dosya in dosyalar:
        giris_yolu = os.path.join(input_dir, dosya)
        isim = os.path.splitext(dosya)[0]
        kenar_yolu = os.path.join(stego_dir, f"{isim}_stego.png")
        klasik_yolu = os.path.join(klasik_dir, f"{isim}_classic.png")

        orijinal = cv2.imread(giris_yolu)
        if not os.path.exists(kenar_yolu):
            encode_image(giris_yolu, gizli_mesaj, kenar_yolu)

        stego_kenar = cv2.imread(kenar_yolu)
        stego_klasik = encode_klasik_lsb(giris_yolu, gizli_mesaj, klasik_yolu)

        psnr_kenar = cv2.PSNR(orijinal, stego_kenar)
        ssim_kenar = hesapla_ssim(orijinal, stego_kenar)

        psnr_klasik = cv2.PSNR(orijinal, stego_klasik)
        ssim_klasik = hesapla_ssim(orijinal, stego_klasik)

        print(
            f"{dosya:<13} | {psnr_kenar:<15.2f} | {ssim_kenar:<10.6f} | {psnr_klasik:<16.2f} | {ssim_klasik:.6f}"
        )

        if ilk_orijinal is None:
            ilk_orijinal, ilk_kenar, ilk_klasik = orijinal, stego_kenar, stego_klasik

    # Histogram ve fark haritası grafiğini kaydet
    grafik_yolu = os.path.join("outputs", "h3_histogram_ve_fark.png")
    histogram_ve_fark_grafiği_olustur(ilk_orijinal, ilk_kenar, ilk_klasik, grafik_yolu)
    print(f"\nGrafik kaydedildi: {grafik_yolu}")

    # Gürültü dayanıklılık testleri (image1 üzerinden)
    print("\n--- H4: Gürültü Dayanıklılık Testleri (image1_stego.png) ---")
    ilk_stego_yolu = os.path.join(stego_dir, f"{os.path.splitext(dosyalar[0])[0]}_stego.png")
    gurultu_sonuclari = gurultu_testi(ilk_stego_yolu, gizli_mesaj)
    for test_adi, sonuc in gurultu_sonuclari.items():
        print(f"  * {test_adi}: {sonuc}")


if __name__ == "__main__":
    tum_analizleri_calistir()
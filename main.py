import os
from h2 import encode_image, decode_image
from h3 import tum_analizleri_calistir


def menu():
    while True:
        print("\n" + "=" * 55)
        print("  KENAR TABANLI DİNAMİK LSB STEGANOGRAFİ (YZM209)")
        print("=" * 55)
        print("1. Görüntüye Mesaj Gizle (Encode)")
        print("2. Görüntüden Mesaj Çöz (Decode)")
        print("3. Kalite (PSNR/SSIM/Histogram) ve Gürültü Analizi (H3-H4)")
        print("4. Çıkış")

        secim = input("\nSeçiminiz (1-4): ").strip()

        if secim == "1":
            giris = input("Kaynak görüntü yolu (örn: images/image1.jpg): ").strip()
            mesaj = input("Gizlenecek mesaj: ")
            cikis = input("Çıktı PNG yolu (örn: outputs/demo_stego.png): ").strip()
            try:
                os.makedirs(os.path.dirname(cikis) or ".", exist_ok=True)
                kenar, bit = encode_image(giris, mesaj, cikis)
                print(f"\n[BAŞARILI] {bit} bit veri, {kenar} kenar pikseline gizlendi -> {cikis}")
            except Exception as e:
                print(f"\n[HATA] {e}")

        elif secim == "2":
            stego = input("Stego PNG yolu (örn: outputs/demo_stego.png): ").strip()
            try:
                cozulen = decode_image(stego)
                print(f"\n[ÇÖZÜLEN MESAJ]: {cozulen}")
            except Exception as e:
                print(f"\n[HATA] {e}")

        elif secim == "3":
            tum_analizleri_calistir()

        elif secim == "4":
            print("Çıkış yapılıyor...")
            break
        else:
            print("Geçersiz seçim, lütfen 1-4 arası bir değer girin.")


if __name__ == "__main__":
    menu()
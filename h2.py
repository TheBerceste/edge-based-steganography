import os
import cv2
import numpy as np

DELIMITER = "<<<END>>>"


def get_edge_mask(img):
    """
    LSB bitlerini sıfırlayarak (img & 0xFE) Canny kenar maskesi üretir.
    Bu sayede encode sonrası LSB değişse bile decode aşamasında
    birebir aynı kenar maskesi elde edilir.
    """
    img_msb = np.bitwise_and(img, 0xFE)
    gray = cv2.cvtColor(img_msb, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    canny = cv2.Canny(blurred, 50, 150)
    return canny


def text_to_bits(text, delimiter=DELIMITER):
    full_bytes = (text + delimiter).encode("utf-8")
    return "".join(format(b, "08b") for b in full_bytes)


def encode_image(image_path, secret_text, output_path):
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Görüntü okunamadı: {image_path}")

    mask = get_edge_mask(img)
    edge_coords = np.argwhere(mask > 0)  # (y, x) koordinatları
    bits = text_to_bits(secret_text)

    if len(bits) > len(edge_coords):
        raise ValueError(
            f"Kapasite yetersiz! Gereken: {len(bits)} bit, Mevcut kenar pikseli: {len(edge_coords)}"
        )

    stego = img.copy()
    for i, bit in enumerate(bits):
        y, x = edge_coords[i]
        # Mavi (Blue) kanalın en anlamsız bitine (LSB) veri göm
        stego[y, x, 0] = (int(stego[y, x, 0]) & 0xFE) | int(bit)

    cv2.imwrite(output_path, stego)  # Kayıpsız PNG formatında kaydet
    return len(edge_coords), len(bits)


def decode_image(stego_path, delimiter=DELIMITER):
    stego = cv2.imread(stego_path)
    if stego is None:
        raise FileNotFoundError(f"Stego görüntü okunamadı: {stego_path}")

    mask = get_edge_mask(stego)
    edge_coords = np.argwhere(mask > 0)
    delim_bytes = delimiter.encode("utf-8")

    byte_buffer = bytearray()
    current_byte = 0
    bit_count = 0

    for y, x in edge_coords:
        bit = int(stego[y, x, 0]) & 1
        current_byte = (current_byte << 1) | bit
        bit_count += 1

        if bit_count == 8:
            byte_buffer.append(current_byte)
            current_byte = 0
            bit_count = 0

            if byte_buffer.endswith(delim_bytes):
                secret_bytes = bytes(byte_buffer[:-len(delim_bytes)])
                return secret_bytes.decode("utf-8")

    raise ValueError("Sonlandırma işareti (delimiter) bulunamadı!")


if __name__ == "__main__":
    input_dir = "images"
    stego_dir = os.path.join("outputs", "stego")
    os.makedirs(stego_dir, exist_ok=True)

    gecerli_uzantilar = (".jpg", ".jpeg", ".png", ".bmp")
    dosyalar = sorted(
        [f for f in os.listdir(input_dir) if f.lower().endswith(gecerli_uzantilar)]
    )

    gizli_mesaj = (
        "YZM209 Sayısal Görüntü İşleme - Kenar Tabanlı Dinamik LSB Steganografi "
        "Test Mesajı (İlayda Dinçer - 251478050)"
    )

    print(f"Gizlenecek Mesaj ({len(gizli_mesaj.encode('utf-8'))} bayt): {gizli_mesaj}\n")
    print(
        f"{'Dosya':<14} | {'Kenar Pikseli':<13} | {'Gömülen Bit':<11} | {'Kullanım (%)':<12} | {'Decode Doğrulaması'}"
    )
    print("-" * 78)

    basarili = 0
    for dosya in dosyalar:
        giris_yolu = os.path.join(input_dir, dosya)
        isim = os.path.splitext(dosya)[0]
        cikis_yolu = os.path.join(stego_dir, f"{isim}_stego.png")

        kenar_sayisi, gomulen_bit = encode_image(giris_yolu, gizli_mesaj, cikis_yolu)
        cozulen_mesaj = decode_image(cikis_yolu)

        dogru_mu = cozulen_mesaj == gizli_mesaj
        if dogru_mu:
            basarili += 1

        kullanim = (gomulen_bit / kenar_sayisi) * 100
        durum = "BAŞARILI (%100)" if dogru_mu else "HATALI"
        print(
            f"{dosya:<14} | {kenar_sayisi:<13} | {gomulen_bit:<11} | {kullanim:<12.2f} | {durum}"
        )

    print(
        f"\nToplam: {basarili}/{len(dosyalar)} görüntüde kayıpsız encode/decode doğrulandı!"
    )
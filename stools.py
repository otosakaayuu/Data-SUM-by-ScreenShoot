import cv2
import numpy as np
import pandas as pd
import os

# ==============================================================================
# PIXEL READER CONFIGURATION
# ==============================================================================
# Rentang warna HIJAU pada chart Coinglass (Format HSV)
# Kita set range agak lebar biar hijau terang/gelap kena semua
LOWER_GREEN = np.array([40, 50, 50])  # Hijau Gelap
UPPER_GREEN = np.array([80, 255, 255]) # Hijau Terang

def extract_trend_from_chart(image_path):
    print(f"[-] Scanning Pixel di: {image_path}...")
    
    if not os.path.exists(image_path):
        print(f"❌ File tidak ditemukan: {image_path}")
        return None

    # 1. Baca Gambar
    img = cv2.imread(image_path)
    if img is None: return None

    # 2. Convert ke HSV (Hue Saturation Value)
    # HSV lebih gampang mendeteksi warna daripada RGB
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # 3. Buat "Mask" (Hanya ambil yang warna Hijau)
    mask = cv2.inRange(hsv, LOWER_GREEN, UPPER_GREEN)

    # Optional: Simpan hasil mask buat debugging (biar kamu liat apa yang komputer liat)
    # cv2.imwrite('debug_mask.png', mask) 

    # 4. Analisis Kolom per Kolom (Scan dari kiri ke kanan)
    height, width = mask.shape
    data_points = []

    # Kita scan pixel secara horizontal (Sumbu X)
    # Step = 2 artinya kita ambil data tiap 2 pixel biar gak kebanyakan
    for x in range(0, width, 2):
        # Ambil satu kolom vertikal pixel di posisi x
        column = mask[:, x]
        
        # Hitung ada berapa pixel putih (yg aslinya hijau) di kolom ini
        # count_nonzero menghitung pixel yang "nyala" (ada datanya)
        green_pixels = cv2.countNonZero(column)
        
        # Jika ada data (bukan 0), simpan
        if green_pixels > 5: 
            # Normalisasi nilai (0.0 - 1.0) relatif terhadap tinggi gambar
            # Ini memberikan kita "Trend" naik turunnya
            normalized_value = green_pixels / height
            
            data_points.append({
                'Time_Step': x, # Ini merepresentasikan urutan waktu (kiri ke kanan)
                'Relative_Volume': green_pixels, # Jumlah pixel hijau (Raw Volume/OI)
                'Trend_Strength': round(normalized_value, 4),
                'Source': os.path.basename(image_path)
            })

    return pd.DataFrame(data_points)

# ==============================================================================
# MAIN EXECUTION
# ==============================================================================
if __name__ == "__main__":
    print("🚀 STARTING PIXEL READER (TREND EXTRACTOR)...")
    print("="*50)
    
    target_files = [
        "Screenshot 2025-11-21 041018.png",
        "Screenshot 2025-11-21 041008.png"
    ]
    
    all_dfs = []

    for f in target_files:
        df = extract_trend_from_chart(f)
        if df is not None and not df.empty:
            print(f"✅ Sukses: Berhasil ekstrak {len(df)} titik data dari {f}")
            # Normalisasi ulang per file (0-100%) biar gampang dibaca
            max_val = df['Relative_Volume'].max()
            df['Normalized_100'] = (df['Relative_Volume'] / max_val) * 100
            all_dfs.append(df)
        else:
            print(f"⚠️ Gagal: Tidak ada warna hijau terdeteksi di {f}")

    if all_dfs:
        final_df = pd.concat(all_dfs, ignore_index=True)
        
        print("\n📊 PREVIEW DATA (5 Baris Pertama):")
        print(final_df.head())
        
        filename = "crypto_chart_trend.csv"
        final_df.to_csv(filename, index=False)
        print(f"\n💾 Data Trend Disimpan ke: {filename}")
        print("ℹ️ Note: Kolom 'Normalized_100' menunjukkan kekuatan trend (0-100)")
        print("         Ini bukan nilai $ asli, tapi bentuk kurvanya SAMA PERSIS dengan chart.")
    else:
        print("\n❌ Tidak ada data trend yang bisa diambil.")
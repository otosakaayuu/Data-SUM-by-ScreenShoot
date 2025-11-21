import cv2
import pytesseract
import pandas as pd
import re
import os

# ==============================================================================
# 1. KONFIGURASI SYSTEM
# ==============================================================================
# Path ke "Mata" Tesseract (Sudah sesuai screenshot folder kamu)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_data_from_image(image_path):
    print(f"[-] Memproses: {image_path}...")
    
    # Cek file
    if not os.path.exists(image_path):
        print(f"❌ Error: File '{image_path}' tidak ditemukan!")
        return None

    # Baca gambar
    img = cv2.imread(image_path)
    if img is None:
        print("❌ Error: Gambar rusak/format salah.")
        return None

    # Pre-processing (Hitam Putih & Thresholding)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

    try:
        # OCR Process
        custom_config = r'--oem 3 --psm 6'
        text = pytesseract.image_to_string(thresh, config=custom_config)
    except Exception as e:
        print(f"❌ Error OCR: {e}")
        return None

    return parse_text_to_data(text)

def parse_text_to_data(text):
    data = []
    lines = text.split('\n')
    
    # Regex: Mencari pola angka uang ($50B) atau angka biasa (4,200.00)
    number_pattern = r'([$€£]?\s*\d{1,3}(?:,\d{3})*(?:\.\d+)?\s*[KMBkmb%]?)'
    
    # Filter Sampah: Daftar nama bulan untuk mendeteksi sumbu X (tanggal)
    months = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']

    for line in lines:
        line = line.strip()
        if not line: continue

        # --- SMART FILTER LOGIC ---
        
        # 1. Anti-Date Filter: Jika baris mengandung >1 nama bulan, itu pasti sumbu X chart.
        line_lower = line.lower()
        month_count = sum(1 for m in months if m in line_lower)
        if month_count > 1:
            continue # Skip baris ini (jangan dimasukkan ke data)

        # 2. Anti-Noise Filter: Jika baris terlalu pendek (kurang dari 3 huruf)
        if len(line) < 3:
            continue

        # --- END FILTER ---

        matches = re.findall(number_pattern, line)
        if matches:
            # Logic Prioritas: Jika ada banyak angka, ambil yang ada simbol '$' duluan
            selected_val = matches[0]
            for m in matches:
                if '$' in m:
                    selected_val = m
                    break
            
            raw_value = selected_val
            
            # Bersihkan label dari sisa teks
            clean_line = line.replace(raw_value, '')
            label = re.sub(r'[^\w\s-]', '', clean_line).strip()

            # Filter Label Sampah
            if len(label) > 1:
                clean_val = convert_value(raw_value)
                
                # Filter Glitch: Seringkali garis chart terbaca sebagai angka 1.0 atau 0
                if clean_val == 1.0 or clean_val == 0.0:
                    continue

                data.append({
                    'Label': label,
                    'Raw Text': raw_value,
                    'Numeric Value': clean_val
                })

    return pd.DataFrame(data)

def convert_value(val_str):
    """Mengubah string $1.5M menjadi float 1500000.0"""
    clean = re.sub(r'[$,%]', '', val_str)
    multiplier = 1
    
    if 'K' in clean.upper(): multiplier = 1_000
    elif 'M' in clean.upper(): multiplier = 1_000_000
    elif 'B' in clean.upper(): multiplier = 1_000_000_000
    
    clean = re.sub(r'[KMBkmb]', '', clean)
    try:
        return float(clean) * multiplier
    except:
        return 0.0

# ==============================================================================
# MAIN EXECUTION
# ==============================================================================
if __name__ == "__main__":
    print("🚀 STARTING SMART EXTRACTOR (V2)...")
    print("="*40)
    
    # Target File Screenshots
    target_files = [
        "Screenshot 2025-11-21 041018.png",
        "Screenshot 2025-11-21 041008.png"
    ]
    
    results = []

    for f in target_files:
        df = extract_data_from_image(f)
        if df is not None and not df.empty:
            df['Source'] = f
            results.append(df)
            print(f"✅ Clean Data: Ditemukan {len(df)} baris valid di {f}")
        else:
            print(f"⚠️ Info: Tidak ada data valid di {f}")
        print("-" * 30)

    if results:
        final_df = pd.concat(results, ignore_index=True)
        print("\n📊 HASIL AKHIR (BERSIH):")
        print(final_df)
        
        # Simpan ke CSV
        final_df.to_csv("crypto_data_clean.csv", index=False)
        print("\n💾 Data tersimpan di: crypto_data_clean.csv")
    else:
        print("\n❌ Tidak ada data yang berhasil diekstrak.")
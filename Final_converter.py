import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta

# ==============================================================================
# 1. KONFIGURASI TANGGAL (EDIT DI SINI SESUAI CHART ASLI)
# ==============================================================================
# Masukkan tanggal paling KIRI di chart
START_DATE = "2023-06-01" 
# Masukkan tanggal paling KANAN di chart
END_DATE = "2024-10-18"   

# Nama file input (hasil scan pixel sebelumnya)
INPUT_CSV = 'crypto_chart_trend.csv'

def convert_pixel_to_date():
    # 1. Load Data Pixel
    try:
        df = pd.read_csv(INPUT_CSV)
    except FileNotFoundError:
        print(f"❌ File {INPUT_CSV} tidak ditemukan.")
        return

    print(f"[-] Mengkonversi Pixel ke Tanggal ({START_DATE} s/d {END_DATE})...")

    # 2. Konversi String Tanggal ke Object Datetime
    start_dt = datetime.strptime(START_DATE, "%Y-%m-%d")
    end_dt = datetime.strptime(END_DATE, "%Y-%m-%d")
    total_duration = (end_dt - start_dt).total_seconds()

    # 3. Proses Per File (Karena panjang pixel tiap screenshot mungkin beda)
    processed_dfs = []
    
    for source in df['Source'].unique():
        sub_df = df[df['Source'] == source].copy()
        
        # Cari nilai pixel paling kiri (min) dan paling kanan (max)
        min_pixel = sub_df['Time_Step'].min()
        max_pixel = sub_df['Time_Step'].max()
        pixel_range = max_pixel - min_pixel

        # RUMUS INTERPOLASI LINEAR:
        # Date = Start + (PosisiPixel / TotalLebarPixel) * TotalDurasiWaktu
        
        def get_date(pixel):
            relative_pos = (pixel - min_pixel) / pixel_range
            seconds_add = relative_pos * total_duration
            return start_dt + timedelta(seconds=seconds_add)

        sub_df['Date'] = sub_df['Time_Step'].apply(get_date)
        processed_dfs.append(sub_df)

    # 4. Gabungkan Kembali
    final_df = pd.concat(processed_dfs)

    # 5. Simpan Hasil Akhir (CSV Siap Pakai untuk Analisis)
    output_file = 'crypto_data_with_dates.csv'
    final_df.to_csv(output_file, index=False)
    
    print(f"✅ SUKSES! Data tersimpan di: {output_file}")
    print("   Sekarang kolom 'Date' sudah berisi tanggal asli.")

    # -------------------------------------------------------
    # VISUALISASI HASIL AKHIR (DENGAN TANGGAL)
    # -------------------------------------------------------
    plot_final_result(final_df)

def plot_final_result(df):
    sources = df['Source'].unique()
    fig, axes = plt.subplots(len(sources), 1, figsize=(12, 6 * len(sources)))
    if len(sources) == 1: axes = [axes]

    for i, source in enumerate(sources):
        subset = df[df['Source'] == source]
        ax = axes[i]
        
        ax.plot(subset['Date'], subset['Normalized_100'], color='lime', linewidth=1.5)
        ax.fill_between(subset['Date'], subset['Normalized_100'], color='lime', alpha=0.2)
        
        # Format Tanggal di Sumbu X biar rapi (Bulan-Tahun)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
        
        ax.set_title(f"Final Data: {source}", fontsize=14, fontweight='bold')
        ax.set_ylabel("Relative Strength (0-100)")
        ax.grid(True, alpha=0.3)
        plt.setp(ax.get_xticklabels(), rotation=45)

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    convert_pixel_to_date()
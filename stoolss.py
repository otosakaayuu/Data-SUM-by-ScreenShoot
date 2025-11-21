import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# CONFIG
# ==========================================
csv_file = 'crypto_chart_trend.csv'

def visualize_extracted_data():
    # 1. Load Data
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"❌ File {csv_file} belum ada. Save dulu output terminal tadi ke file CSV ya!")
        return

    # 2. Setup Plot
    files = df['Source'].unique()
    fig, axes = plt.subplots(len(files), 1, figsize=(12, 6 * len(files)), sharex=False)
    
    if len(files) == 1: axes = [axes] # Handle jika cuma 1 file

    sns.set_theme(style="darkgrid")

    # 3. Plotting Loop
    for i, filename in enumerate(files):
        subset = df[df['Source'] == filename]
        
        ax = axes[i]
        # Plot Garis (Trend)
        sns.lineplot(data=subset, x='Time_Step', y='Normalized_100', ax=ax, color='#00ff00', linewidth=1.5)
        # Plot Area (biar mirip chart crypto)
        ax.fill_between(subset['Time_Step'], subset['Normalized_100'], color='#00ff00', alpha=0.3)
        
        ax.set_title(f"Reconstructed Chart: {filename}", fontsize=14, fontweight='bold')
        ax.set_ylabel("Strength (0-100%)")
        ax.set_xlabel("Time Step (Pixel Position)")

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    visualize_extracted_data()
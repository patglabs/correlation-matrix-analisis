import yfinance as yf
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import numpy as np
import warnings

# Suppress annoying seaborn warnings about matrix transformations
warnings.filterwarnings("ignore", category=UserWarning)

# Define 20 interesting stocks for retail day trading
tickers = [
    'TSLA', 'AAPL', 'NVDA', 'AMD', 'MSFT', 
    'META', 'AMZN', 'GOOGL', 'NFLX', 'BA',
    'BABA', 'COIN', 'PLTR', 'ROKU', 'SQ', 
    'SOFI', 'UPST', 'GME', 'AMC', 'HOOD'
]

print("Fetching data using the Ticker API...")

valid_data = {}

# 1. Download each stock individually
for ticker in tickers:
    try:
        # Ticker.history() is vastly more reliable for loops than yf.download()
        stock = yf.Ticker(ticker)
        df = stock.history(period='3mo')
        
        # history() automatically adjusts prices for splits/dividends, so 'Close' is all we need.
        if not df.empty and 'Close' in df.columns:
            # Strip timezone info to prevent pandas alignment panics
            df.index = pd.to_datetime(df.index).tz_localize(None)
            valid_data[ticker] = df['Close']
        else:
            print(f"[-] Skipping {ticker}: No data found or delisted.")
    except Exception as e:
        print(f"[-] Skipping {ticker}: Download failed ({e})")

# 2. Combine only the successful downloads into a single DataFrame
data = pd.DataFrame(valid_data)

# 3. Hard Stop: Ensure we have enough data to actually make a correlation matrix
if data.empty or data.shape[1] < 2:
    print("\n[!] FATAL ERROR: Not enough valid stock data downloaded to compute correlations.")
    exit()

# 4. Clean data, calculate returns, and drop zero-variance stocks
data = data.ffill().bfill()
returns = data.pct_change().dropna(how='all')
returns = returns.loc[:, returns.var() > 0]

# 5. Calculate Pearson correlation matrix
corr_matrix = returns.corr()

print(f"\n--- SUCCESS: Processed {len(corr_matrix.columns)} out of {len(tickers)} stocks ---")
print("Surviving tickers:", corr_matrix.columns.tolist())
print("---------------------------------------------------\n")

# Create output directory
output_dir = 'correlation_images'
os.makedirs(output_dir, exist_ok=True)

# --- Visualization 1: Standard Heatmap ---
plt.figure(figsize=(16, 12))
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', vmin=-1, vmax=1, fmt=".2f", linewidths=.5, cbar_kws={"shrink": .8})
plt.title('Stock Correlation Matrix (Standard Heatmap)', fontsize=16)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'standard_heatmap.png'), dpi=300)
plt.close()
print("Saved standard_heatmap.png")

# --- Visualization 2: Clustered Heatmap (Hierarchical Clustering) ---
try:
    clustermap = sns.clustermap(corr_matrix, annot=True, cmap='coolwarm', vmin=-1, vmax=1, fmt=".2f", figsize=(16, 16), linewidths=.5)
    clustermap.fig.suptitle('Stock Correlation Matrix (Clustered Heatmap)', y=1.02, fontsize=16)
    clustermap.savefig(os.path.join(output_dir, 'clustered_heatmap.png'), dpi=300)
    plt.close()
    print("Saved clustered_heatmap.png")
except Exception as e:
    print(f"Could not generate clustered heatmap: {e}")

# --- Visualization 3: Masked Heatmap (Lower Triangle only) ---
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
plt.figure(figsize=(16, 12))
sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='coolwarm', vmin=-1, vmax=1, fmt=".2f", linewidths=.5, cbar_kws={"shrink": .8})
plt.title('Stock Correlation Matrix (Lower Triangle)', fontsize=16)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'lower_triangle_heatmap.png'), dpi=300)
plt.close()
print("Saved lower_triangle_heatmap.png")

print("\nAll correlation matrices have been generated successfully in the 'correlation_images' directory.")
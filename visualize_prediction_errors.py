import matplotlib
matplotlib.use('Agg') # バックエンドを「非表示」のAggに変更

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# 日本語フォントの設定（macOS向け）
plt.rcParams['font.family'] = 'Hiragino Sans'
plt.rcParams['axes.unicode_minus'] = False

# --- 設定 ---
INPUT_CSV = "prediction_vs_actual_15_adjusted.csv"
OUTPUT_FILENAME = "prediction_analysis_report.png" # 保存ファイル名を定義
# --- 設定ここまで ---

def visualize_errors():
    """
    予測誤差を多角的に可視化する4つのグラフを生成し、ファイルに保存する。
    """
    print(f"--- 可視化を開始します: {INPUT_CSV} ---")
    
    try:
        df = pd.read_csv(INPUT_CSV)
    except FileNotFoundError:
        print(f"エラー: '{INPUT_CSV}' が見つかりません。")
        return

    df_valid = df.dropna(subset=['actual_score', 'error_v5', 'error_v5_adjusted']).copy()
    if df_valid.empty:
        print("分析可能なデータがありません。")
        return

    df_valid['abs_error_v5'] = df_valid['error_v5'].abs()
    df_valid['abs_error_v5_adjusted'] = df_valid['error_v5_adjusted'].abs()

    # --- グラフ描画の準備 ---
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('予測精度 分析レポート', fontsize=20, fontweight='bold')
    
    # --- グラフ1: ジャンル別 平均誤差の比較 ---
    ax1 = axes[0, 0]
    mean_errors = df_valid.groupby('genre')[['error_v5', 'error_v5_adjusted']].mean()
    mean_errors.plot(kind='bar', ax=ax1, color=['#FF6347', '#4682B4'])
    ax1.set_title('① ジャンル別 平均誤差の比較', fontsize=14, fontweight='bold')
    ax1.set_ylabel('平均誤差')
    ax1.set_xlabel('ジャンル')
    ax1.axhline(0, color='grey', linewidth=0.8, linestyle='--')
    ax1.legend(['補正前', '補正後'])
    ax1.tick_params(axis='x', rotation=0)

    # --- グラフ2: ジャンル別 MAEの比較 ---
    ax2 = axes[0, 1]
    mae_errors = df_valid.groupby('genre')[['abs_error_v5', 'abs_error_v5_adjusted']].mean()
    mae_errors.plot(kind='bar', ax=ax2, color=['#FFA07A', '#87CEEB'])
    ax2.set_title('② ジャンル別 平均絶対誤差(MAE)の比較', fontsize=14, fontweight='bold')
    ax2.set_ylabel('平均絶対誤差 (MAE)')
    ax2.set_xlabel('ジャンル')
    ax2.legend(['補正前', '補正後'])
    ax2.tick_params(axis='x', rotation=0)

    # --- グラフ3: 予測 vs 実績 散布図 (外れ値の特定) ---
    ax3 = axes[1, 0]
    sns.scatterplot(data=df_valid, x='predicted_score_v5_adjusted', y='actual_score', ax=ax3, alpha=0.7)
    lims = [
        np.min([df_valid['predicted_score_v5_adjusted'].min(), df_valid['actual_score'].min()]) - 0.2,
        np.max([df_valid['predicted_score_v5_adjusted'].max(), df_valid['actual_score'].max()]) + 0.2,
    ]
    ax3.plot(lims, lims, 'k-', alpha=0.75, zorder=0, linestyle='--')
    ax3.set_title('③ 予測 vs 実績スコアの散布図 (補正後)', fontsize=14, fontweight='bold')
    ax3.set_xlabel('AIによる予測スコア (補正後)')
    ax3.set_ylabel('市場の実績スコア')
    ax3.set_xlim(lims)
    ax3.set_ylim(lims)
    ax3.set_aspect('equal', adjustable='box')
    df_valid['abs_error_for_label'] = df_valid['error_v5_adjusted'].abs()
    for i, row in df_valid.nlargest(5, 'abs_error_for_label').iterrows():
        ax3.text(row['predicted_score_v5_adjusted'] + 0.05, row['actual_score'], row['model_key'], fontsize=9)

    # --- グラフ4: 補正後誤差の分布 (ヒストグラム) ---
    ax4 = axes[1, 1]
    sns.histplot(df_valid['error_v5_adjusted'], kde=True, ax=ax4, bins=15)
    ax4.set_title('④ 補正後誤差の分布', fontsize=14, fontweight='bold')
    ax4.set_xlabel('誤差 (予測 - 実績)')
    ax4.set_ylabel('機種数')
    ax4.axvline(0, color='red', linestyle='--')

    # --- 全体レイアウト調整 & ファイル保存 ---
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(OUTPUT_FILENAME, dpi=300)
    
    print("\n" + "="*50)
    print("✅ グラフのファイル保存が完了しました。")
    print(f"ファイル名: {OUTPUT_FILENAME}")
    print("フォルダ内で画像ファイルを開いて、分析結果を確認してください。")
    print("="*50 + "\n")

if __name__ == '__main__':
    visualize_errors()
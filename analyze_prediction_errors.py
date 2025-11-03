import pandas as pd
import numpy as np

# --- 設定 ---
INPUT_CSV = "prediction_vs_actual_15_adjusted.csv"
# --- 設定ここまで ---

def analyze_errors():
    """
    補正前後の予測誤差を多角的に分析し、結果を表示する。
    """
    print(f"--- 分析を開始します: {INPUT_CSV} ---")
    
    try:
        df = pd.read_csv(INPUT_CSV)
    except FileNotFoundError:
        print(f"エラー: '{INPUT_CSV}' が見つかりません。")
        print("build_prediction_dataset.py を先に実行してください。")
        return

    # --- 評価指標の計算 ---
    # 平均絶対誤差 (MAE)
    df['abs_error_v5'] = df['error_v5'].abs()
    df['abs_error_v5_adjusted'] = df['error_v5_adjusted'].abs()
    
    # 二乗誤差 (SE)
    df['sq_error_v5'] = df['error_v5'] ** 2
    df['sq_error_v5_adjusted'] = df['error_v5_adjusted'] ** 2

    # --- ジャンル別の集計 ---
    # ジャンルが存在するデータのみを対象にする
    df_genre = df.dropna(subset=['genre'])
    grouped = df_genre.groupby("genre")

    summary_list = []
    for genre, group in grouped:
        # 二乗平均平方根誤差 (RMSE) を計算
        rmse_v5 = np.sqrt(group['sq_error_v5'].mean())
        rmse_v5_adjusted = np.sqrt(group['sq_error_v5_adjusted'].mean())

        summary_list.append({
            "ジャンル": genre,
            "件数": len(group),
            "補正前_平均誤差": group['error_v5'].mean(),
            "補正後_平均誤差": group['error_v5_adjusted'].mean(),
            "補正前_MAE": group['abs_error_v5'].mean(),
            "補正後_MAE": group['abs_error_v5_adjusted'].mean(),
            "補正前_RMSE": rmse_v5,
            "補正後_RMSE": rmse_v5_adjusted,
        })

    # --- 結果の表示 ---
    if not summary_list:
        print("ジャンル別の集計データがありません。")
    else:
        summary_df = pd.DataFrame(summary_list)
        # 表示する列の順番を定義
        display_columns = [
            "ジャンル", "件数", 
            "補正前_平均誤差", "補正後_平均誤差", 
            "補正前_MAE", "補正後_MAE", 
            "補正前_RMSE", "補正後_RMSE"
        ]
        # 小数点以下4桁に丸めて表示
        print("\n--- ジャンル別 誤差サマリー ---")
        print(summary_df[display_columns].round(4).to_string(index=False))

    # --- 全体サマリーの計算と表示 ---
    # 実績値があるデータ（=誤差が計算できるデータ）のみを対象
    df_valid = df.dropna(subset=['error_v5', 'error_v5_adjusted'])
    if not df_valid.empty:
        overall_mae_v5 = df_valid['abs_error_v5'].mean()
        overall_mae_v5_adjusted = df_valid['abs_error_v5_adjusted'].mean()
        overall_rmse_v5 = np.sqrt(df_valid['sq_error_v5'].mean())
        overall_rmse_v5_adjusted = np.sqrt(df_valid['sq_error_v5_adjusted'].mean())

        print("\n--- 全体サマリー (49機種) ---")
        print(f"補正前 MAE  : {overall_mae_v5:.4f}")
        print(f"補正後 MAE  : {overall_mae_v5_adjusted:.4f}")
        print("-" * 25)
        print(f"補正前 RMSE : {overall_rmse_v5:.4f}")
        print(f"補正後 RMSE : {overall_rmse_v5_adjusted:.4f}")
        print("-" * 25)
        
        # MAEの改善率を計算
        mae_improvement = ((overall_mae_v5 - overall_mae_v5_adjusted) / overall_mae_v5) * 100
        print(f"MAE改善率   : {mae_improvement:.2f}%")

    print("\n--- 分析完了 ---")


if __name__ == '__main__':
    analyze_errors()
import pandas as pd
import os
import json
import numpy as np
# key_map.pyから「翻訳機」となる対応辞書をインポートします
from key_map import FILENAME_TO_CORRECT_NAME 

# ==============================================================================
# === ステップ1: ペルソナ評価の集計 ===
# ==============================================================================
print("--- ステップ1: ペルソナ評価の集計を開始 ---")

output_dir = "outputs"
aggregated_results = []

V5_COEFFICIENTS = {
    "Q2_coef": 0.151, "Q5_coef": -0.571, "Q6_coef": 0.006, "intercept": 2.500
}

for filename in os.listdir(output_dir):
    if filename.lower().endswith(".jsonl") and filename.startswith("ai_results_"):
        # ここでは、まだ「ファイル名の名前」をキーとして使います
        original_filename_key = filename.replace("ai_results_", "").replace(".jsonl", "")
        print(f"  Processing: {original_filename_key}")
        
        filepath = os.path.join(output_dir, filename)
        persona_evals = []
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    record = json.loads(line)
                    flat_record = {"persona_id": record["persona_id"], **record["evaluation"]}
                    persona_evals.append(flat_record)
                except (json.JSONDecodeError, TypeError):
                    continue
        
        if not persona_evals: continue
        df_persona = pd.DataFrame(persona_evals)

        # データ品質チェック
        total_records = len(df_persona)
        q2_numeric = pd.to_numeric(df_persona['Q2'], errors='coerce')
        invalid_count = q2_numeric.isnull().sum()
        if invalid_count > 0:
            error_percentage = (invalid_count / total_records) * 100
            print(f"    - Warning: Q2データに品質問題を発見。{total_records}件中 {invalid_count}件 ({error_percentage:.1f}%) が数値ではありませんでした。")
        df_persona["Q2"] = q2_numeric
        
        # 予測スコア計算
        avg_q2 = df_persona["Q2"].mean()
        prop_q5 = df_persona["Q5"].str.upper().apply(lambda x: 1 if x == 'Y' else 0).mean()
        prop_q6 = df_persona["Q6"].str.upper().apply(lambda x: 1 if x == 'Y' else 0).mean()
        predicted_score = (V5_COEFFICIENTS["intercept"] + V5_COEFFICIENTS["Q2_coef"] * avg_q2 + V5_COEFFICIENTS["Q5_coef"] * prop_q5 + V5_COEFFICIENTS["Q6_coef"] * prop_q6)

        aggregated_results.append({
            "original_filename_key": original_filename_key, # 元のファイル名を保持
            "predicted_score_v5": predicted_score
        })

print("--- ステップ1: 完了 ---\n")

# ==============================================================================
# === ステップ2: データの後処理（正しい機種名でマージ） ===
# ==============================================================================
print("--- ステップ2: データの後処理を開始 ---")

df = pd.DataFrame(aggregated_results)

if df.empty:
    print("エラー: 集計データがありません。")
else:
    # ★★★【最重要】ここですべての「ファイル名の名前」を「正しい機種名」に翻訳します ★★★
    df['model_key'] = df['original_filename_key'].map(FILENAME_TO_CORRECT_NAME)
    
    # --- 3. 実績値(actual_score)をCSVから自動でマージ ---
    print("--- 実績値データ(dmm_pachinko_data.csv)の読み込みを開始 ---")
    try:
        df_dmm = pd.read_csv('dmm_pachinko_data.csv')
        # 「正しい機種名」をキーにして辞書を作成
        actual_score_map = df_dmm.set_index('機種名')['評価点']
        # 「正しい機種名」を使ってマージ
        df['actual_score'] = df['model_key'].map(actual_score_map)
        
        print(f"実績値のマージ完了。{df['actual_score'].notna().sum()} / {len(df)}件の機種に実績値が設定されました。")

    except FileNotFoundError:
        print("エラー: 'dmm_pachinko_data.csv' が見つかりません。")
        exit()

    # --- 4. 補正前の誤差計算 ---
    df["error_v5"] = df["predicted_score_v5"] - df["actual_score"]

    # --- 5. ジャンル追加（キーはもちろん「正しい機種名」） ---
    genre_map = {
    "P009 RE:CYBORG ACCELERATOR EDITION": "ミドル",
    "PAスーパー海物語 IN 沖縄5 夜桜超旋風 99ver.": "甘デジ",
    "PA海物語3R2スペシャル": "甘デジ",
    "PA真・花の慶次2〜漆黒の衝撃 99ver.": "甘デジ",
    "PA緋弾のアリア～緋弾覚醒編～甘デジver. FRA": "甘デジ",
    "P GO!GO!マリン 3000": "ライトミドル",
    "P Re:ゼロから始める異世界生活 鬼がかりver.": "ミドル",
    "P yes！高須クリニック～超整形BLACK～": "ミドル",
    "Pとある科学の超電磁砲": "ミドル",
    "Pとある魔術の禁書目録 Light PREMIUM ver.": "ライトミドル",
    "Pひぐらしのなく頃に〜彩〜": "ミドル",
    "Pガールズ&パンツァー 劇場版 甘デジ": "甘デジ",
    "Pゴジラ対エヴァンゲリオン〜G細胞覚醒〜 PREMIUM MODEL": "ミドル",
    "Pコードギアス 反逆のルルーシュ Light ver.": "ライトミドル",
    "Pゴジラ対エヴァンゲリオン〜G細胞覚醒〜": "ミドル",
    "Pストライクウィッチーズ2": "ミドル",
    "Pスーパー海物語 IN 沖縄5 夜桜超旋風": "ミドル",
    "Pフィーバー アイドルマスター ミリオンライブ！ 39フェスver.": "ライトミドル",
    "Pフィーバー アイドルマスター ミリオンライブ！ Light ver.": "ライトミドル",
    "PフィーバーからくりサーカスLight ver.": "ライトミドル",
    "Pフィーバーダンジョンに出会いを求めるのは間違っているだろうか": "ミドル",
    "Pフィーバーダンベル何キロ持てる？ Light ver.": "ライトミドル",
    "Pフィーバー戦姫絶唱シンフォギア3黄金絶唱Light ver.": "ライトミドル",
    "Pフィーバー蒼穹のファフナー3 EXODUS 超蒼穹3800ver.": "ミドル",
    "Pフィーバー革命機ヴァルヴレイヴ2 Light Ver.": "ライトミドル",
    "Pルパン三世 2000カラットの涙": "ミドル",
    "P刀使ノ巫女": "ミドル",
    "P北斗の拳8 究極乱世": "ミドル",
    "P北斗の拳9 闘神": "ミドル",
    "P地獄少女 Light": "ライトミドル",
    "P地獄少女覚醒3000Ver.": "ミドル",
    "P大工の源さん 超韋駄天 BLACK": "ミドル",
    "P牙狼 月虹ノ旅人絆 GIGA GHOST Ver.": "ミドル",
    "P真・一騎当千": "ミドル",
    "P真・一騎当千 Light Ver.": "ライトミドル",
    "P真・北斗無双 Re：319ver.": "ミドル",
    "P真・北斗無双 第3章 ジャギの逆襲": "ミドル",
    "P真・北斗無双 第3章 覚醒闘舞": "ミドル",
    "P真・花の慶次2〜漆黒の衝撃〜EXTRA RUSH": "ミドル",
    "P真・花の慶次3": "ミドル",
    "P真・花の慶次3 99ver.": "甘デジ",
    "P真バジリスク～甲賀忍法帖～": "ミドル",
    "P神・天才バカボン〜甘神SPEC〜": "ライトミドル",
    "P緋弾のアリア～緋弾覚醒編～319ver. JMZ": "ミドル",
    "P頭文字D": "ミドル",
    "P頭文字D Non-Stop 3000Edition": "ライトミドル",
    "P麻雀物語4": "ミドル",
    "eルパン三世 銭形からの招待状": "スマパチ",
    "ぱちんこ ウルトラマンティガ ウルトラ超光ライトver.": "ライトミドル",
}
    # 「正しい機種名」を使ってマージ
    df["genre"] = df["model_key"].map(genre_map)
    df["genre"] = df["genre"].replace("スマパチ", "ミドル")
    
    if df['genre'].isnull().any():
        print("\nWarning: 以下の機種のジャンルが genre_map に見つかりませんでした。")
        print(df[df['model_key'].isnull()]['original_filename_key'].to_string(index=False))
        print(df[df['genre'].isnull()]['model_key'].to_string(index=False))
    
    # --- 6. 補正係数の自動計算 ---
    genre_error_means = df.groupby('genre')['error_v5'].mean()
    adjustments = -genre_error_means
    print("--- 補正係数の自動計算を開始 ---")
    print("自動計算された補正係数:")
    print(adjustments)
    print("---------------------------------")
    
    df['predicted_score_v5_adjusted'] = df['predicted_score_v5'] + df['genre'].map(adjustments).fillna(0)
    df['error_v5_adjusted'] = df['predicted_score_v5_adjusted'] - df['actual_score']

    # --- 7. CSVファイルとして保存 ---
    output_filename = "prediction_vs_actual_15_adjusted.csv"
    df.to_csv(output_filename, index=False, encoding='utf-8-sig')
    
    print(f"\n--- ステップ2: 完了 ---")
    print(f"処理結果が {output_filename} に保存されました。")
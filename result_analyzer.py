# result_analyzer.py (最終版)
import json
import os
import re
import pandas as pd

# --- 設定 ---
RESULTS_FILE_PATH = 'outputs/results.txt'
PERSONAS_FILE_PATH = 'outputs/detailed_personas.json'
OUTPUT_FULL_CSV_PATH = 'outputs/full_results.csv'
OUTPUT_SUMMARY_CSV_PATH = 'outputs/analysis_summary.csv'

def parse_results_from_text(file_path):
    """
    テキストファイルから、``` で区切られたブロックを元に、
    JSONオブジェクトを賢く抽出し、辞書のリストとして返す。
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text_data = f.read()
    except FileNotFoundError:
        print(f"エラー: {file_path} が見つかりません。AI Studioの結果を保存してください。")
        return None

    # AI Studioの出力形式である ``` を基準に、テキスト全体を分割する
    potential_blocks = re.split(r'```', text_data)
    
    results = []
    for i, block in enumerate(potential_blocks):
        # 各ブロックから余計な空白や "json" という文字列を削除
        cleaned_block = block.strip().removeprefix('json').strip()

        # ブロックが { で始まり } で終わる、JSONオブジェクトの形式かを確認
        if cleaned_block.startswith('{') and cleaned_block.endswith('}'):
            try:
                data = json.loads(cleaned_block)
                # 必要なキーが含まれているか最終チェック
                if 'persona_id' in data and 'evaluation' in data:
                    results.append(data)
            except json.JSONDecodeError:
                # JSONの形式ではあったが、中身が不正だった場合
                print(f"警告: ブロック {i+1} はJSONのようでしたが、中身の解析に失敗しました。")
    
    if not results:
        print("エラー: ファイル内から有効な評価データを見つけられませんでした。")
        return None
        
    return results

def analyze_data():
    """
    結果を読み込み、集計・分析してCSVファイルに出力する。
    """
    # データの読み込み
    results_data = parse_results_from_text(RESULTS_FILE_PATH)
    if not results_data or len(results_data) == 0:
        print("分析できるデータがありませんでした。処理を終了します。")
        return

    print(f"✓ {len(results_data)}件の評価データを正常に読み込みました。")

    try:
        personas_df = pd.read_json(PERSONAS_FILE_PATH)
        personas_df['archetype'] = personas_df['description'].str.extract(r'【アーキタイプ】: ([A-D])')
        personas_df = personas_df[['persona_id', 'archetype']]
    except Exception as e:
        print(f"エラー: {PERSONAS_FILE_PATH} の読み込みに失敗しました: {e}")
        return

    # 結果データをPandas DataFrameに変換
    flat_data = []
    for item in results_data:
        row = {'persona_id': item['persona_id']}
        row.update(item['evaluation'])
        flat_data.append(row)
    results_df = pd.DataFrame(flat_data)

    # ペルソナ情報と結果を結合
    df = pd.merge(results_df, personas_df, on='persona_id', how='left')
    
    print("\n--- 分析結果 ---")

    # 1. 全体サマリー
    print("\n【1. 全体サマリー】")
    mean_scores = df[['interest_score', 'spec_score', 'visual_score']].mean().round(2)
    print("▼ 平均スコア:")
    print(mean_scores)
    
    intention_order = ['ぜひ打ちたい', '機会があれば打ちたい', 'あまり打ちたくない', '絶対に打たない']
    df['intention'] = pd.Categorical(df['intention'], categories=intention_order, ordered=True)
    intention_counts = df['intention'].value_counts(normalize=True).mul(100).round(2).astype(str) + '%'
    print("\n▼ 遊技意向の割合:")
    print(intention_counts.reindex(intention_order).fillna('0.00%'))

    # 2. アーキタイプ別分析
    print("\n【2. アーキタイプ別分析】")
    archetype_summary = df.groupby('archetype')[['interest_score', 'spec_score', 'visual_score']].mean().round(2)
    print("▼ アーキタイプ別 平均スコア:")
    print(archetype_summary)
    
    intention_by_archetype = df.groupby('archetype')['intention'].value_counts(normalize=True).mul(100).round(2).unstack(fill_value=0)
    intention_by_archetype = intention_by_archetype.reindex(columns=intention_order).fillna(0)
    print("\n▼ アーキタイプ別 遊技意向の割合 (%):")
    print(intention_by_archetype)

    # 3. CSVファイルへの出力
    try:
        df.to_csv(OUTPUT_FULL_CSV_PATH, index=False, encoding='utf-8-sig')
        print(f"\n✓ 全データが '{OUTPUT_FULL_CSV_PATH}' に保存されました。")
        
        with open(OUTPUT_SUMMARY_CSV_PATH, 'w', encoding='utf-8-sig', newline='') as f:
            f.write("--- 分析サマリー ---\n")
            f.write("\n【1. 全体サマリー】\n")
            f.write("▼ 平均スコア\n")
            mean_scores.to_csv(f)
            f.write("\n▼ 遊技意向の割合\n")
            intention_counts.reindex(intention_order).fillna('0.00%').to_csv(f)
            f.write("\n\n【2. アーキタイプ別分析】\n")
            f.write("▼ アーキタイプ別 平均スコア\n")
            archetype_summary.to_csv(f)
            f.write("\n▼ アーキタイプ別 遊技意向の割合 (%)\n")
            intention_by_archetype.to_csv(f)
        print(f"✓ 分析サマリーが '{OUTPUT_SUMMARY_CSV_PATH}' に保存されました。")

    except Exception as e:
        print(f"\nエラー: CSVファイルへの書き込み中に問題が発生しました: {e}")

if __name__ == '__main__':
    analyze_data()

import os

# --- 設定 ---
OUTPUT_DIR = "outputs"
# --- 設定ここまで ---

def create_genre_map_template():
    """
    'outputs' フォルダ内のファイル名を基に、genre_mapの雛形を生成して表示する。
    """
    print("--- 'outputs' フォルダをスキャンして、genre_mapの雛形を生成します ---")
    
    model_keys = []
    # ディレクトリ内のファイルをループ
    for filename in sorted(os.listdir(OUTPUT_DIR)): # sorted()でアルファベット順に
        if filename.lower().endswith(".jsonl") and filename.startswith("ai_results_"):
            # ファイル名から 'ai_results_' と '.jsonl' を除去して機種名を抽出
            model_key = filename.replace("ai_results_", "").replace(".jsonl", "")
            model_keys.append(model_key)
            
    if not model_keys:
        print("エラー: 'outputs' フォルダ内に 'ai_results_*.jsonl' 形式のファイルが見つかりません。")
        return

    # Pythonの辞書形式で文字列を組み立てる
    print("\n▼ 以下のテキストを build_prediction_dataset.py の genre_map に貼り付けてください ▼")
    print("=" * 70)
    
    print("genre_map = {")
    for key in model_keys:
        # " (ダブルクォート) をエスケープして、辞書のキーとして正しくフォーマット
        print(f'    "{key}": "ジャンルを入力",')
    print("}")
    
    print("=" * 70)
    print(f"\n{len(model_keys)}件の機種を検出しました。各行の「ジャンルを入力」を正しいジャンルに書き換えてください。")

if __name__ == '__main__':
    create_genre_map_template()
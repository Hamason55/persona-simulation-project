# prompt_compiler.py
import json
import os

PERSONAS_FILE = 'outputs/detailed_personas.json'
INPUT_TEXT_PATH = 'inputs/machine_info.txt'
OUTPUT_PROMPTS_FILE = 'outputs/all_prompts.txt'

# 画像はWeb版で別途アップロードすることを想定

def compile_prompts():
    """
    ペルソナ情報と機種情報を読み込み、100人分のプロンプトを生成して
    一つのテキストファイルに出力する。
    """
    try:
        with open(PERSONAS_FILE, 'r', encoding='utf-8') as f:
            personas = json.load(f)
    except FileNotFoundError:
        print(f"エラー: {PERSONAS_FILE} が見つかりません。先に persona_generator_v2.py を実行してください。")
        return

    try:
        with open(INPUT_TEXT_PATH, 'r', encoding='utf-8') as f:
            machine_text_info = f.read()
    except FileNotFoundError:
        print(f"エラー: {INPUT_TEXT_PATH} が見つかりません。inputsフォルダにファイルを作成してください。")
        return

    # 100人分のプロンプトを格納するリスト
    all_prompts = []
# 全てのプロンプトに共通する指示部分
    common_instruction = """
【タスク】
あなたのペルソナの価値観に基づき、以下の項目を評価し、JSON形式で回答してください。
コメントは、そのペルソナが実際に話しそうな、自然な口調で記述してください。

- interest_score (総合的な興味・期待度): 1から10の整数で評価。
- spec_score (スペックへの評価): 1から10の整数で評価。
- visual_score (デザインや演出への評価): 1から10の整数で評価。
- intention (遊技意向): 「ぜひ打ちたい」「機会があれば打ちたい」「あまり打ちたくない」「絶対に打たない」の4つの選択肢から必ず一つ選ぶ。
- positive_comment (ポジティブな意見): なぜそう評価したのか、具体的な理由を記述。
- negative_comment (ネガティブな意見): なぜそう評価したのか、具体的な理由を記述。

【出力形式（JSON）】
回答は、前置きや言い訳などを一切含めず、以下のJSON形式のコードブロックのみで出力してください。
```json
{
  "persona_id": "（ペルソナID）",
  "evaluation": {
    "interest_score": 0,
    "spec_score": 0,
    "visual_score": 0,
    "intention": "",
    "positive_comment": "",
    "negative_comment": ""
  }
}
"""
# 各ペルソナに対応するプロンプトを生成
    for persona in personas:
        prompt = (
            "==================================================\n"
            f"PROMPT FOR {persona['persona_id']}\n"
            "==================================================\n"
            "あなたは以下のペルソナになりきって、与えられたパチンコ新機種の情報を評価し、その評価を必ず指定されたJSON形式で出力してください。\n"
            "---【あなたのペルソナ情報】---\n"
            f"{persona['description']}\n"
            "---【評価対象の機種情報】---\n"
            f"{machine_text_info}\n"
            "---------------------------\n"
            f"{common_instruction}\n\n"
        )
        all_prompts.append(prompt)

    # 全てのプロンプトを一つのファイルに書き出す
    with open(OUTPUT_PROMPTS_FILE, 'w', encoding='utf-8') as f:
        f.write("\n".join(all_prompts))
    
    print(f"'{OUTPUT_PROMPTS_FILE}' に、100人分の実行用プロンプトを生成しました。")
    print("このファイルの中身を全てコピーし、Google AI Studioなどに貼り付けて実行してください。")

# このスクリプトが直接実行された場合にのみ以下の処理を行う
if __name__ == '__main__':
    # inputsフォルダがなければ作成する
    if not os.path.exists('inputs'):
        os.makedirs('inputs')
    
    # プロンプト生成関数を呼び出す
    compile_prompts()

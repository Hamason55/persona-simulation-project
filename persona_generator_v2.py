# persona_generator_v2.py
import json
import random
import os

archetypes = {
    'A': {"base_name": "桜井", "gender_dist": [("女性", 0.8), ("男性", 0.2)], "age_range": (25, 38), "budget_range": (15000, 30000), "motivation": "好きなコンテンツの演出を楽しむこと", "style": "コンテンツへの愛情を最優先しつつ、自身の予算で安心して遊べるスペックかを重視する。"},
    'B': {"base_name": "木村", "gender_dist": [("男性", 0.7), ("女性", 0.3)], "age_range": (24, 35), "budget_range": (20000, 40000), "motivation": "週末にスカッとすること", "style": "スペックと演出のバランスを重視。出玉性能と、飽きさせない演出のバランスが良い台を高く評価する。"},
    'C': {"base_name": "佐藤", "gender_dist": [("女性", 0.9), ("男性", 0.1)], "age_range": (18, 26), "budget_range": (10000, 25000), "motivation": "SNSで見た『バズってる』台を体験すること", "style": "インフルエンサーやSNSの評価を信じる。勝つことよりも『映える』体験をしたい。"},
    'D': {"base_name": "田中", "gender_dist": [("男性", 0.95), ("女性", 0.05)], "age_range": (35, 55), "budget_range": (30000, 50000), "motivation": "長年追いかけているシリーズの新作を打つこと", "style": "シリーズの過去作と比較し、進化している点や継承されている点を評価する。"},
}
first_names = ["莉奈", "拓也", "玲奈", "誠", "美咲", "健太", "優子", "翔平", "愛美", "大輔"]
occupations = ["事務職", "営業職", "SE", "保育士", "アパレル販売員", "公務員", "デザイナー"]

def generate_detailed_personas(total_personas=100):
    personas = []
    personas_per_archetype = total_personas // len(archetypes)
    persona_counter = 1
    for code, params in archetypes.items():
        for _ in range(personas_per_archetype):
            gender = random.choices([g[0] for g in params["gender_dist"]], [g[1] for g in params["gender_dist"]], k=1)[0]
            age = random.randint(*params["age_range"])
            budget = random.randint(params["budget_range"][0] // 1000, params["budget_range"][1] // 1000) * 1000
            
            # AIが役割を理解しやすいように、物語形式のテキストを生成
            description = (
                f"【ペルソナID】: P{persona_counter:03d}\n"
                f"【アーキタイプ】: {code}\n"
                f"【基本情報】: {params['base_name']} {random.choice(first_names)}、{age}歳、{gender}、{random.choice(occupations)}。\n"
                f"【遊技スタイル】: 1回の予算は{budget}円前後。{params['style']}\n"
                f"【主な動機】: {params['motivation']}"
            )
            personas.append({"persona_id": f"P{persona_counter:03d}", "description": description})
            persona_counter += 1
    return personas

if __name__ == '__main__':
    if not os.path.exists('outputs'):
        os.makedirs('outputs')
    
    detailed_personas = generate_detailed_personas(100)
    with open('outputs/detailed_personas.json', 'w', encoding='utf-8') as f:
        json.dump(detailed_personas, f, ensure_ascii=False, indent=2)
    
    print("outputs/detailed_personas.json に、100人分の詳細なペルソナ設定を生成しました。")
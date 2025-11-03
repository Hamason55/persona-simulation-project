# ペルソナ評価予測モデル 精度改善プロジェクト

## 1. 概要

このプロジェクトは、既存のペルソナ評価予測モデル（v5）が算出した予測スコアに対し、機種のジャンル（ミドル・ライトミドル・甘デジ）に応じた補正係数を導入し、予測精度を向上させることを目的とした分析ツール群です。

一連のスクリプトを実行することで、シミュレーション結果から自動で補正係数を算出し、その効果を定量的な数値とグラフで多角的に評価することができます。

## 2. プロジェクト構成ファイル

このプロジェクトは、主に以下のファイルで構成されています。

| ファイル名 | 役割 |
| :--- | :--- |
| **`build_prediction_dataset.py`** | **データ統合・補正スクリプト（メイン）**。シミュレーション結果を統合し、実績値・ジャンルを紐付け、補正係数を自動計算して分析用データセットを生成します。 |
| **`analyze_prediction_errors.py`** | **多角的誤差分析スクリプト**。MAEやRMSEといった指標で補正効果を定量的に評価し、コンソールにサマリーを表示します。 |
| **`visualize_prediction_errors.py`** | **可視化レポート生成スクリプト**。4つのグラフから成る分析レポートを `prediction_analysis_report.png` として自動生成します。 |
| `key_map.py` | シミュレーション結果のファイル名と、`dmm_pachinko_data.csv` の正しい機種名を紐付けるための対応辞書です。 |
| `dmm_pachinko_data.csv` | DMMぱちタウンから収集した、機種の評価点（実績値）を含むマスターデータです。 |
| `generate_genre_map_template.py` | `outputs/` フォルダを基に、`genre_map` の雛形を生成するためのヘルパースクリプトです。 |

## 3. 実行手順

以下の順番でスクリプトを実行してください。

### ステップ 1: 依存ライブラリのインストール

初回のみ、分析に必要なライブラリをインストールします。

```bash
pip3 install pandas matplotlib seaborn

ステップ 2: 分析用データセットの生成
build_prediction_dataset.py を実行して、シミュレーション結果とマスターデータを統合し、補正を適用した prediction_vs_actual_15_adjusted.csv を生成します。
python3 build_prediction_dataset.py


ステップ 3: 定量的な効果測定
analyze_prediction_errors.py を実行して、MAE改善率などの定量的な評価指標をコンソールで確認します。
python3 analyze_prediction_errors.py

ステップ 4: 可視化レポートの生成
visualize_prediction_errors.py を実行して、分析結果をまとめたグラフ prediction_analysis_report.png を生成します。
python3 visualize_prediction_errors.py
生成された prediction_analysis_report.png を開くことで、外れ値などを視覚的に確認できます。

4. 分析結果サマリー
（ここに、prediction_analysis_report.png の画像を貼り付けると、さらに良いREADMEになります）
今回の分析の結果、単純なジャンル補正は全体のMAEを約1%改善させるものの、一部のジャンル（甘デジ）では逆効果になる場合があることが判明しました。
また、予測と実績が大きく乖離する「外れ値」機種（例: Pフィーバー革命機ヴァルヴレイヴ2 Light Ver.）が特定され、これらが次の分析ターゲットとなります。
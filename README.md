# Project YKP

YKP は **Yashiro Keirin Predictor** の略称です。

このプロジェクトは、競輪の過去レースデータを使って、予想、結果照合、反省、補正、改善を繰り返すための研究プロジェクトです。単に「当てるAI」を急ぐのではなく、競輪の展開、ライン、主導権、番手差し、荒れやすさを説明し、あとから検証できる形に育てていきます。

## 現在できること

現在の実装では、サンプルCSVを読み込み、検証し、Domain Modelへ変換し、Race Simulatorで展開を見立て、Markdown形式のレポートを出力できます。

- CSV Reader
  - `data/sample/races.csv`
  - `data/sample/entries.csv`
  - `data/sample/results.csv`
- Data Validator
  - 必須値、型、カテゴリ、参照関係を検査
  - `results.csv` は任意入力として扱う
- Domain Converter
  - pandas DataFrame を `Race` / `Player` / `Line` へ変換
  - Race Simulator が DataFrame を直接扱わないようにする
- Race Simulator v1.1
  - B回数とH回数から主導権候補を評価
  - ライン人数から `line_settlement_score` を評価
  - 番手候補と `second_position_win_score` を評価
  - S級 / A級 / チャレンジ / ガールズの最小カテゴリ補正
  - 赤板、打鐘、最終バック、4角、ゴールの簡易コメント
- Simulation Report
  - `SimulationResult` を人間が読めるMarkdown文字列へ変換
- sample CLI flow
  - CSV Reader → Data Validator → Domain Converter → Race Simulator → Simulation Report → `print()`

## セットアップ

```bash
pip install -r requirements.txt
```

## テスト実行

```bash
pytest
```

## サンプル実行

```bash
python -m ykp.cli
```

## サンプルCSV

サンプルCSVは以下にあります。

```text
data/sample/races.csv
data/sample/entries.csv
data/sample/results.csv
```

## サンプル出力例

```text
Validation: 0 error(s), 1 warning(s)
# Race Simulation Report

- race_id: 2026-06-27_yashiro_10
- grade_category: A級

## 主導権候補
- sato_taro_tokyo_19900101

## 理由
- sato_taro_tokyo_19900101: B回数 12、H回数 8 を評価

## ライン決着
0.67

## 番手差し
0.79

## 荒れスコア
0.20

## 展開予想
### 赤板
B/H回数から sato_taro_tokyo_19900101 が早めに動く候補です。
```

## 現在まだできないこと

以下はまだ実装していません。

- 実データ自動取得
- SQLite保存
- Prediction Engine
- 買い目生成
- Evaluation
- Reflection
- 機械学習

## 開発ルール

- No Test, No Commit
- 実装前に関連する設計書を読む
- 予想ロジックと結果情報を混ぜない
- Race Simulator は結果データを参照しない
- Prediction Engine と Race Simulator を分離する
- スクレイピングや公開データ取得は、規約、robots.txt、アクセス間隔、キャッシュ方針を確認してから扱う

# Project YKP

YKP は Yashiro Keirin Predictor の略称です。

このプロジェクトは、競輪の過去レースデータを使って、予想、結果照合、反省、補正、改善を繰り返す研究プロジェクトです。

## Phase 2-1: CSV Reader

最初の Python 実装では、CSV を安全に読み込む土台だけを作ります。

この段階では、以下は実装しません。

- SQLite 保存
- 予想ロジック
- スクレイピング
- 機械学習

## Data Validator v0.2

Data Validator は、CSV Reader が読み込んだ `races` / `entries` / `results` のデータ品質を検査します。

この段階では、以下の方針にします。

- データ補完はしない
- `race_id` / `player_id` の生成はしない
- `results.csv` は任意入力として扱う
- エラーと警告を Python オブジェクトの Validation Report として返す
- JSON保存、SQLite保存、予想ロジック、スクレイピング、機械学習は実装しない

## Setup

```bash
pip install -r requirements.txt
```

## Test

```bash
pytest
```

## Sample CSV

サンプルCSVは以下にあります。

```text
data/sample/races.csv
data/sample/entries.csv
data/sample/results.csv
```

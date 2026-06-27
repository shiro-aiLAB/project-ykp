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


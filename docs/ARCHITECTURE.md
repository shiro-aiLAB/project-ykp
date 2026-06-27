# Architecture

この文書は、YKP の全体アーキテクチャを定義します。

YKP は、競輪データを入力し、カテゴリ別に予想し、結果と照合し、反省を蓄積し、次の補正につなげる研究システムです。

評価指標は `docs/METRICS.md`、初期 CSV 仕様は `docs/CSV_FORMAT.md`、用語定義は `docs/GLOSSARY.md` を参照します。Domain Model の設計は `docs/DOMAIN_MODEL.md`、Race Simulator の設計は `docs/RACE_SIMULATOR.md` を参照します。開発優先順位は `docs/PRIORITY.md`、実装予定機能は `docs/FEATURES.md`、設計判断の履歴は `docs/DECISIONS.md` を参照します。

## 基本構成

YKP は以下の層に分けます。

1. Data Input
2. Data Storage
3. Domain Model
4. Prediction
5. Evaluation
6. Reflection
7. Correction
8. Reporting
9. Race Simulator

各層の責務を分離し、後から CSV、SQLite、公開データ取得、機械学習へ拡張できる構造にします。

## Data Input

外部データを読み込む層です。

初期 Phase:

- 手動 CSV 読み込み
- ローカルファイルからの入力
- CSV 読み込み仕様の確定

後続 Phase:

- 公開データ取得
- キャッシュ済みデータ読み込み
- 取得元メタデータ管理

初期 Phase ではスクレイピングを実装しません。

## Data Storage

データを保存する層です。

初期 Phase:

- CSV 入力
- JSON または CSV での予想ログ出力
- 予想、根拠、結果、反省を同じ ID で追跡できるログ設計

後続 Phase:

- SQLite 保存
- レース、出走表、結果、予想、評価、反省、ルール履歴の保存

重要な分離:

- 予想時点の情報
- 結果確定後の情報
- 評価と反省の情報

## Domain Model

競輪の概念を表現する層です。

主な概念:

- Race
- Player
- Ability
- Condition
- Line
- Prediction
- SimulationResult
- Evaluation
- Reflection
- RuleVersion

カテゴリ:

- S級
- A級
- チャレンジ
- ガールズ

カテゴリごとに、評価ルールや補正係数を分けられるようにします。

Domain Model は CSV、SQLite、pandas DataFrame に依存しません。Input 層が外部データを読み取り、検証し、`Race`、`Player`、`Line` などの意味あるオブジェクトへ変換します。

Race Simulator と Prediction Engine は DataFrame を直接扱わず、Domain Model を入力として扱います。

## Prediction

予想を作る層です。

初期 Phase ではルールベースで実装します。

想定する入力:

- レース情報
- 出走選手情報
- 脚質
- ライン情報
- 直近成績
- カテゴリ

想定する出力:

- 予想順位
- 買い目候補
- 信頼度
- 想定展開
- 予想根拠
- 選手別スコア

カテゴリ別に異なる Predictor を持つ設計にします。

- SClassPredictor
- AClassPredictor
- ChallengePredictor
- GirlsPredictor

## Race Simulator

将来的に、Prediction Engine とは別に Race Simulator を導入します。

Race Simulator は、単一の予想スコアだけでなく、主導権、ライン、先行、捲り、差し、追込などの展開パターンを検討するための層です。

Race Simulator の目的は、順位だけでなく「展開を説明できる」出力を作ることです。v0.3 では既存 CSV カラムだけを使う前提にし、結果情報は参照しません。出力する値は本物の確率ではなく、初期は `rate` または `score` として扱います。

ガールズは通常のライン前提ではなく、個人戦として扱います。`line_group` が欠損している場合は推定せず、情報不足としてコメントします。

初期実装では急がず、CSV読み込み、ログ追跡、評価、反省の基盤が安定した後に扱います。SQLite、スクレイピング、機械学習は Race Simulator v0.3 の対象外です。

## Evaluation

予想と結果を照合する層です。

評価対象:

- 本命選手が上位に来たか
- 予想着順がどの程度合ったか
- 買い目が的中したか
- 想定展開が合ったか
- スコア差が妥当だったか

評価結果は、反省と補正の入力になります。

正式な結果照合と評価指標の集計は Phase 2 以降で扱います。Phase 1 ではログ出力と ID 追跡の設計を優先します。

## Reflection

外れ理由や改善仮説を記録する層です。

反省は自由文だけでなく、分類可能なデータとして扱います。

分類例:

- LINE_EVALUATION_ERROR
- LEG_TYPE_EVALUATION_ERROR
- RECENT_FORM_OVERVALUED
- RECENT_FORM_UNDERVALUED
- DEVELOPMENT_MISMATCH
- CATEGORY_SPECIFIC_BIAS
- DATA_INSUFFICIENT

反省ログは、補正ループと機械学習用特徴量設計に利用します。

## Correction

反省を予想ルールへ反映する層です。

役割:

- ルール重みの調整
- カテゴリ別補正
- 補正履歴の保存
- 補正前後の評価比較

初期 Phase では自動補正よりも、人間が確認できる補正案の生成を優先します。

## Reporting

結果を確認する層です。

想定する出力:

- 予想一覧
- 的中率
- カテゴリ別成績
- ルール別成績
- 外れ理由ランキング
- 補正前後の比較
- 改善仮説一覧

## 将来の機械学習拡張

機械学習は、ルールベースと反省ログが蓄積された後に導入します。

拡張方針:

- ルールベースをベースラインとして残す。
- カテゴリ別モデルを基本とする。
- 特徴量生成を独立させる。
- 学習データと評価データを分ける。
- 予測根拠や特徴量重要度を確認できるようにする。

## 公開データ取得の扱い

公開データ取得は後の Phase で扱います。

実装前に確認すること:

- 利用規約
- robots.txt
- アクセス間隔
- キャッシュ
- 取得元の記録
- 再取得の必要性

取得処理は、予想、評価、反省ロジックから分離します。

## 推奨ディレクトリ構成

将来的な構成例です。初期設計段階では、必要になるまでコードは作成しません。

```text
docs/
  PROJECT.md
  ROADMAP.md
  RULES.md
  CLAUDE.md
  DATA_SCHEMA.md
  ARCHITECTURE.md

data/
  raw/
  processed/
  cache/

src/
  ykp/
    data/
    domain/
    prediction/
    simulation/
    evaluation/
    reflection/
    correction/
    reporting/

tests/
```

## 境界のルール

- Data Input はデータを読むだけにする。
- Data Input は CSV や SQLite の行を Domain Model へ変換する。
- Domain Model は CSV、SQLite、DataFrame に依存しない。
- Prediction は結果データを知らない。
- Race Simulator も結果データを知らない。
- Race Simulator は Domain Model の `Race` を入力として扱う。
- Race Simulator は Prediction Engine と分離し、展開の説明に責務を限定する。
- Evaluation は予想と結果を照合する。
- Reflection は評価結果から改善材料を作る。
- Correction は反省をルール変更候補へ変換する。
- Reporting は保存済みデータを読むだけにする。

この境界を守ることで、YKP は小さく始めても、CSV、SQLite、評価、補正、機械学習へ自然に拡張できます。

初期実装ではスクレイピングを行いません。公開データ取得は後の Phase で、規約、robots.txt、アクセス間隔、キャッシュ方針を確認してから扱います。

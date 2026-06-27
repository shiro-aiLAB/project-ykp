# Domain Model

この文書は、Project YKP v0.4 における Domain Model の設計を定義します。

Domain Model は、CSV、SQLite、pandas DataFrame などの入出力形式に依存しない、競輪そのものの概念を表現する層です。

## 1. Domain Model の目的

Domain Model の目的は、YKP の中心に「競輪の意味」を置くことです。

CSV Reader、Data Validator、SQLite、公開データ取得は、すべて外側の都合です。Race Simulator、Prediction Engine、Evaluation、Reflection は、CSV の列名や DataFrame の形ではなく、`Race`、`Player`、`Line` などの意味あるオブジェクトを扱います。

これにより、入力元が CSV から SQLite や公開データに変わっても、中心のロジックを壊さずに拡張できます。

## 2. なぜ DataFrame を直接扱わないのか

DataFrame はデータの読み込みや検査には便利ですが、競輪のドメインロジックを直接書く場所としては責務が広すぎます。

Race Simulator が DataFrame を直接扱うと、以下が混ざります。

- CSV カラム名への依存
- 型変換
- 欠損処理
- line_group の解釈
- player_id の扱い
- カテゴリ判定
- 展開ロジック

Race Simulator の責務は、データ形式の解釈ではなく展開の説明です。

そのため、DataFrame は Input 層で Domain Model に変換し、Simulator は `Race` オブジェクトだけを扱います。

```text
CSV / SQLite / Public Data
  -> Data Input
  -> Data Validator
  -> Domain Model
  -> Race Simulator / Prediction Engine
```

## 3. Race

### 責務

`Race` は 1つの競輪レースを表現します。

出走選手、ライン、カテゴリ、開催情報をまとめ、Race Simulator、Prediction Engine、Evaluation の起点になります。

### 持つ属性

- `race_id`
- `race_date`
- `venue`
- `race_number`
- `grade_category`
- `race_name`
- `distance_m`
- `weather`
- `track_condition`
- `players`
- `lines`

### 関連

- `Race` は複数の `Player` を持つ。
- `Race` は複数の `Line` を持つ。
- `Prediction`、`SimulationResult`、`Evaluation`、`Reflection` は `race_id` を通じて `Race` に紐づく。

### 将来拡張

- バンク特性
- 開催グレード
- レース種別
- 欠場、失格、中止情報
- オッズ情報
- 実レース結果

## 4. Player

### 責務

`Player` は、レースに出走する 1選手を表現します。

選手の基本情報、脚質、ライン内位置、能力、近況を持ち、Race Simulator と Prediction Engine の評価単位になります。

### 持つ属性

- `player_id`
- `name`
- `prefecture`
- `bike_number`
- `frame_number`
- `age`
- `class_name`
- `leg_type`
- `line_group`
- `line_position`
- `ability`
- `condition`

### 関連

- `Player` は 1つの `Race` に属する。
- `Player` は 0または1つの `Line` に属する。
- `Candidate`、`PredictionDetail`、`Evaluation` の対象になる。

### 将来拡張

- 生年月日
- 期別
- 直近着順
- 決まり手傾向
- 欠場明け
- 怪我情報
- バンク相性

## 5. Ability

### 責務

`Ability` は、選手の比較的安定した能力や脚質傾向を表現します。

直近の調子とは分け、選手がどのような走りをしやすいかを扱います。

### 持つ属性

- `leg_type`
- `win_rate`
- `place_rate`
- `b_count`
- `h_count`
- `s_count`
- `senko_score`
- `makuri_score`
- `sashi_score`
- `oikomi_score`

v0.4 設計時点では、既存 CSV にない値は将来拡張とします。

### 関連

- `Ability` は `Player` に属する。
- Race Simulator は主導権、捲り、差し、追込の見立てに使う。
- Prediction Engine は選手能力スコアに使う。

### 将来拡張

- 先行回数
- 捲り回数
- 差し回数
- 追込回数
- バンク別能力
- 距離別能力
- カテゴリ別補正

## 6. Condition

### 責務

`Condition` は、選手の近況や一時的な状態を表現します。

Ability が比較的安定した力を表すのに対し、Condition は直近の調子、欠場明け、怪我、近況スコアなどを扱います。

### 持つ属性

- `recent_score`
- `recent_finishes`
- `condition_note`
- `return_from_absence`
- `injury_note`

v0.4 設計時点では、既存 CSV にある `recent_score` を中心に扱い、その他は将来拡張とします。

### 関連

- `Condition` は `Player` に属する。
- Race Simulator は展開信頼度や荒れやすさに使う。
- Prediction Engine は近況スコアに使う。

### 将来拡張

- 直近 3走 / 5走の成績
- 欠場明けフラグ
- 落車後フラグ
- 競走得点推移
- コメント由来の状態

## 7. Line

### 責務

`Line` は、競輪のライン構成を表現します。

先頭、番手、三番手、単騎、競りを扱い、Race Simulator の中心情報になります。

### 持つ属性

- `line_id`
- `race_id`
- `players`
- `leader`
- `second`
- `third`
- `is_solo`
- `has_seri`
- `line_size`

### 関連

- `Line` は 1つの `Race` に属する。
- `Line` は複数の `Player` を持つ。
- `SimulationResult` は有利ラインや主導権ラインを参照する。

### 将来拡張

- 競り位置
- ライン強度スコア
- 地区ライン
- 即席ライン
- コメント由来の並び
- ガールズ用の個人戦扱い

## 8. Prediction

### 責務

`Prediction` は、Prediction Engine が出した予想を表現します。

予想順位、買い目、根拠、信頼度を保存し、Evaluation と Reflection の対象になります。

### 持つ属性

- `prediction_id`
- `race_id`
- `model_category`
- `model_version`
- `prediction_type`
- `predicted_order`
- `confidence`
- `expected_development`
- `reasoning`
- `details`

`details` には、選手別の順位、スコア、理由を持たせます。

### 関連

- `Prediction` は 1つの `Race` に紐づく。
- `Prediction` は複数の選手別評価を持つ。
- `Evaluation` が `Prediction` と結果を照合する。
- `Reflection` が `Prediction` の失敗理由を記録する。

### 将来拡張

- 複数買い目
- 券種別予想
- ルールバージョン比較
- SimulationResult との比較
- 期待値
- 仮想購入金額

## 9. SimulationResult

### 責務

`SimulationResult` は、Race Simulator が出した展開見立てを表現します。

主導権、フェーズ別コメント、展開スコア、候補選手を持ちます。Prediction とは別に保存・評価できる形にします。

### 持つ属性

- `race_id`
- `grade_category`
- `dominant_candidates`
- `phase_comments`
- `line_settlement_score`
- `second_position_win_score`
- `makuri_success_score`
- `upset_score`
- `first_candidates`
- `second_candidates`
- `third_candidates`
- `confidence_score`
- `insufficient_data_reasons`

### 関連

- `SimulationResult` は 1つの `Race` に紐づく。
- `Candidate` は `Player` を参照する。
- `Evaluation` で実際の展開と照合できる。
- `Reflection` で展開読みの失敗を分類できる。

### 将来拡張

- フェーズ別スコア
- 複数展開パターン
- 展開シナリオ A/B/C
- 実結果との展開一致判定
- Race Simulator のバージョン管理

## 10. Evaluation

### 責務

`Evaluation` は、予想や展開見立てと実結果を照合します。

的中だけでなく、展開一致、主導権一致、ライン読み一致を見て、Reflection の材料を作ります。

### 持つ属性

- `evaluation_id`
- `race_id`
- `prediction_id`
- `simulation_id`
- `is_hit`
- `hit_type`
- `order_match_level`
- `development_match`
- `initiative_match`
- `line_match`
- `score_gap_note`
- `evaluated_at`

### 関連

- `Evaluation` は `Prediction` を評価する。
- `Evaluation` は `SimulationResult` も評価できる。
- `Evaluation` は `Reflection` の入力になる。
- `Race` と実結果に紐づく。

### 将来拡張

- 回収率
- 信頼度別成績
- カテゴリ別成績
- フェーズ別展開一致
- シミュレーション精度評価
- 補正前後比較

## 11. Reflection

### 責務

`Reflection` は、予想や展開読みの反省を表現します。

外れ理由、改善仮説、補正候補を記録し、YKP の「育つ」部分の中核になります。

### 持つ属性

- `reflection_id`
- `race_id`
- `prediction_id`
- `evaluation_id`
- `grade_category`
- `failure_reason`
- `detail`
- `improvement_hypothesis`
- `suggested_rule_change`
- `created_at`

### 関連

- `Reflection` は `Evaluation` から作られる。
- `Prediction` の反省にも、`SimulationResult` の反省にも使える。
- `Correction` の入力になる。

### 将来拡張

- 自動分類
- 反省分類の階層化
- 補正採用フラグ
- 補正後の改善追跡
- 人間コメントとAIコメントの分離

## 12. 各クラスの関連図

```text
Race
  ├─ players: list[Player]
  │    ├─ ability: Ability
  │    └─ condition: Condition
  └─ lines: list[Line]
       └─ players: list[Player]

Race
  ├─ Prediction
  │    └─ Evaluation
  │         └─ Reflection
  └─ SimulationResult
       └─ Evaluation
            └─ Reflection
```

別表現:

```text
Player -> Ability
Player -> Condition
Line -> Player
Race -> Player
Race -> Line
Prediction -> Race
SimulationResult -> Race
Evaluation -> Prediction / SimulationResult
Reflection -> Evaluation
```

## 13. データの流れ

YKP の基本的なデータの流れは以下です。

```text
CSV
  -> CSV Reader
  -> Data Validator
  -> Domain Model
  -> Race Simulator
  -> Prediction
  -> Evaluation
  -> Reflection
```

より一般化すると以下です。

```text
Input Source
  -> Data Input
  -> Domain Model
  -> Race Simulator / Prediction Engine
  -> Evaluation
  -> Reflection
  -> Correction
```

重要なのは、Race Simulator と Prediction Engine が DataFrame や SQLite のテーブルを直接扱わないことです。

## 14. Domain Model の設計原則

### 不変オブジェクトを基本とする

Domain Model は、原則として不変オブジェクトとして扱います。

レース、選手、ライン、予想、シミュレーション結果、評価、反省は、後から勝手に書き換えず、新しい状態は新しいオブジェクトとして表現します。

これにより、予想時点の情報と結果確定後の情報を混ぜにくくなります。

### データ変換は Input 層で行う

CSV や SQLite から読み込んだデータの型変換、欠損チェック、ID解釈は Input 層で行います。

Domain Model は、変換済みの意味ある値を受け取ります。

### Simulator は Domain Model のみ扱う

Race Simulator は DataFrame や CSV カラム名を直接扱いません。

Simulator は `Race`、`Player`、`Line`、`Ability`、`Condition` を使って展開を説明します。

これにより、入力元が CSV から SQLite や公開データへ変わっても、Simulator の中心ロジックを保ちやすくなります。

### 結果情報を予想側へ混ぜない

Prediction Engine と Race Simulator は、結果情報を参照しません。

結果情報は Evaluation で初めて使います。

### カテゴリ差を表現できる形にする

S級、A級、チャレンジ、ガールズは、同一のデータ構造で扱いつつ、カテゴリごとのルール差を表現できるようにします。

特にガールズは通常のライン前提ではなく、個人戦として扱える設計にします。


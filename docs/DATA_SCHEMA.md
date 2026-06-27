# Data Schema

この文書は、YKP で扱うデータの基本構造を定義します。

初期 Phase では CSV を入力とし、後の Phase で SQLite へ保存します。ここでは、CSV と SQLite の両方へ拡張しやすい論理スキーマを定義します。

初期 CSV の具体的なカラム、サンプル行、欠損時の扱いは `docs/CSV_FORMAT.md` を参照します。評価指標は `docs/METRICS.md`、競輪用語の定義は `docs/GLOSSARY.md` を参照します。

## 設計方針

- 予想時点の情報と結果確定後の情報を分ける。
- レース、出走選手、予想、結果、反省を分離する。
- S級、A級、チャレンジ、ガールズをカテゴリとして明示する。
- ルールベース予想の根拠を保存できるようにする。
- 後から評価、補正、機械学習に使える形にする。

## race

レース単位の基本情報です。

| Column | Type | Description |
| --- | --- | --- |
| race_id | string | レースを一意に識別するID |
| race_date | date | 開催日 |
| venue | string | 競輪場 |
| race_number | integer | レース番号 |
| grade_category | string | S級、A級、チャレンジ、ガールズ |
| race_name | string | レース名 |
| distance_m | integer | 距離 |
| weather | string | 天候 |
| track_condition | string | バンク状態 |
| source | string | データ取得元 |
| created_at | datetime | 登録日時 |

## entry

出走選手単位の情報です。

| Column | Type | Description |
| --- | --- | --- |
| race_id | string | 対象レースID |
| player_id | string | 選手ID |
| frame_number | integer | 枠番 |
| bike_number | integer | 車番 |
| player_name | string | 選手名 |
| prefecture | string | 所属 |
| age | integer | 年齢 |
| class_name | string | 級班 |
| leg_type | string | 脚質 |
| line_group | string | ライン識別子 |
| line_position | string | ライン内の位置 |
| recent_score | real | 直近評価点 |
| win_rate | real | 勝率 |
| place_rate | real | 連対率または複勝率 |
| note | string | 補足 |

## prediction

予想単位の情報です。

| Column | Type | Description |
| --- | --- | --- |
| prediction_id | string | 予想ID |
| race_id | string | 対象レースID |
| model_category | string | S級、A級、チャレンジ、ガールズ |
| model_version | string | 予想ルールまたはモデルのバージョン |
| prediction_type | string | 1着予想、2車単、3連単など |
| predicted_order | string | 予想順位または買い目 |
| confidence | real | 信頼度 |
| expected_development | string | 想定展開 |
| reasoning | string | 予想根拠 |
| created_at | datetime | 予想作成日時 |

## prediction_detail

選手ごとの評価やスコアを保存します。

| Column | Type | Description |
| --- | --- | --- |
| prediction_id | string | 予想ID |
| race_id | string | 対象レースID |
| player_id | string | 選手ID |
| score | real | 総合評価スコア |
| rank | integer | 予想順位 |
| strength_score | real | 実力評価 |
| recent_form_score | real | 近況評価 |
| line_score | real | ライン評価 |
| development_score | real | 展開評価 |
| category_adjustment | real | カテゴリ別補正 |
| reasoning | string | 選手別評価理由 |

## result

レース結果です。

| Column | Type | Description |
| --- | --- | --- |
| race_id | string | 対象レースID |
| first_player_id | string | 1着選手ID |
| second_player_id | string | 2着選手ID |
| third_player_id | string | 3着選手ID |
| result_order | string | 確定着順 |
| winning_line | string | 決まり手や展開メモ |
| dominant_player_id | string | 主導権を取った選手ID |
| dominant_line_group | string | 主導権を取ったライン |
| actual_development | string | 実際の展開 |
| payout_win | integer | 単勝配当 |
| payout_exacta | integer | 2車単配当 |
| payout_trifecta | integer | 3連単配当 |
| finalized_at | datetime | 結果確定日時 |

## evaluation

予想と結果の照合結果です。

| Column | Type | Description |
| --- | --- | --- |
| evaluation_id | string | 評価ID |
| prediction_id | string | 予想ID |
| race_id | string | 対象レースID |
| hit_type | string | 的中、外れ、惜しい外れなど |
| is_hit | boolean | 的中したか |
| expected_top_hit | boolean | 本命評価が妥当だったか |
| order_match_level | string | 着順一致度 |
| development_match | string | 展開予測の一致度 |
| initiative_match | string | 主導権読みの一致度 |
| line_match | string | ライン読みの一致度 |
| score_gap_note | string | スコア差に関するメモ |
| evaluated_at | datetime | 評価日時 |

## reflection

反省ログです。

| Column | Type | Description |
| --- | --- | --- |
| reflection_id | string | 反省ID |
| evaluation_id | string | 評価ID |
| prediction_id | string | 予想ID |
| race_id | string | 対象レースID |
| grade_category | string | S級、A級、チャレンジ、ガールズ |
| failure_reason | string | 外れ理由の分類 |
| detail | string | 詳細な反省 |
| improvement_hypothesis | string | 改善仮説 |
| suggested_rule_change | string | 推奨されるルール変更 |
| created_at | datetime | 作成日時 |

## rule_version

ルールベース予想のバージョン管理です。

| Column | Type | Description |
| --- | --- | --- |
| model_version | string | ルールバージョン |
| model_category | string | S級、A級、チャレンジ、ガールズ |
| description | string | ルール概要 |
| weights_json | string | 重み設定 |
| created_from_reflection_id | string | 反省から作られた場合の反省ID |
| created_at | datetime | 作成日時 |

## source_record

データ取得元を管理します。

| Column | Type | Description |
| --- | --- | --- |
| source_id | string | 取得元ID |
| source_name | string | 取得元名 |
| source_type | string | manual_csv、public_data など |
| terms_checked | boolean | 利用規約確認済みか |
| robots_checked | boolean | robots.txt 確認済みか |
| cache_policy | string | キャッシュ方針 |
| access_interval_seconds | integer | アクセス間隔 |
| checked_at | datetime | 確認日時 |

## CSV 初期入力の想定

初期 Phase では、以下の CSV を想定します。

- `races.csv`
- `entries.csv`
- `results.csv`

Phase 1 では CSV 読み込み仕様と予想ログ出力までを対象にします。SQLite 保存と正式な結果照合は Phase 2 で扱います。予想、評価、反省は、同じ `race_id`、`prediction_id`、`evaluation_id` で追跡できるようにします。

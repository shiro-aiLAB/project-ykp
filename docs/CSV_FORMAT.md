# CSV Format

この文書は、Project YKP の初期実装で読み込む CSV 仕様を定義します。

初期実装では、以下の 3 ファイルを入力対象にします。

- `races.csv`
- `entries.csv`
- `results.csv`

Phase 1 では CSV 読み込み仕様と予想ログ出力までを対象にします。SQLite保存と結果照合は Phase 2 で扱います。

## 共通ルール

- 文字コードは UTF-8 を推奨する。
- 1行目はヘッダー行とする。
- 日付は `YYYY-MM-DD` 形式とする。
- 時刻が必要な場合は `YYYY-MM-DD HH:MM:SS` 形式とする。
- 空欄は欠損として扱う。
- ID は後から SQLite に保存できるよう、安定した値にする。

## race_id の生成方針

外部IDがある場合は、外部IDを `race_id` として使います。

外部IDがない場合は、以下を連結して安定生成します。

```text
開催日 + 場名 + レース番号
```

生成例:

```text
2026-06-27_yashiro_10
```

注意:

- 場名は表記ゆれを正規化する。
- レース番号は整数として扱い、必要に応じてゼロ埋めする。
- 同一日に同一場で同一レース番号が重複しないことを前提にする。

## player_id の生成方針

外部IDがある場合は、外部IDを `player_id` として使います。

外部IDがない場合は、以下を使って安定生成します。

```text
選手名 + 府県 + 生年月日または期別
```

注意:

- 同姓同名対策が必要です。
- 生年月日がない場合は期別を使う。
- 生年月日も期別もない場合は、暫定IDとして扱い、後で照合できるようにする。
- 選手名、府県、期別の表記ゆれを記録する。

## races.csv

レース単位の基本情報を持つ CSV です。

### 必須カラム

| Column | Type | Description |
| --- | --- | --- |
| race_id | string | レースID。外部IDがなければ安定生成する |
| race_date | date | 開催日 |
| venue | string | 競輪場 |
| race_number | integer | レース番号 |
| grade_category | string | S級、A級、チャレンジ、ガールズ |

### 任意カラム

| Column | Type | Description |
| --- | --- | --- |
| race_name | string | レース名 |
| distance_m | integer | 距離 |
| weather | string | 天候 |
| track_condition | string | バンク状態 |
| source | string | データ取得元 |

### サンプル行

```csv
race_id,race_date,venue,race_number,grade_category,race_name,distance_m,weather,track_condition,source
2026-06-27_yashiro_10,2026-06-27,弥代,10,A級,A級決勝,2025,晴,良,manual_csv
```

### 欠損時の扱い

- `race_id` が空欄の場合は、`race_date`、`venue`、`race_number` から生成する。
- `race_date`、`venue`、`race_number`、`grade_category` が欠損している行は読み込み不可とする。
- `distance_m`、`weather`、`track_condition` は欠損可とする。
- `grade_category` は定義済みカテゴリ以外を許可しない。

## entries.csv

出走選手単位の情報を持つ CSV です。

### 必須カラム

| Column | Type | Description |
| --- | --- | --- |
| race_id | string | 対象レースID |
| player_id | string | 選手ID。外部IDがなければ安定生成する |
| bike_number | integer | 車番 |
| player_name | string | 選手名 |
| prefecture | string | 所属府県 |

### 任意カラム

| Column | Type | Description |
| --- | --- | --- |
| frame_number | integer | 枠番 |
| birth_date | date | 生年月日 |
| generation | string | 期別 |
| age | integer | 年齢 |
| class_name | string | 級班 |
| leg_type | string | 脚質 |
| line_group | string | ライン識別子 |
| line_position | string | 先頭、番手、三番手など |
| recent_score | real | 直近評価点 |
| win_rate | real | 勝率 |
| place_rate | real | 連対率または3着内率 |
| b_count | integer | B回数 |
| h_count | integer | H回数 |
| s_count | integer | S回数 |
| note | string | 補足 |

### サンプル行

```csv
race_id,player_id,bike_number,player_name,prefecture,birth_date,generation,class_name,leg_type,line_group,line_position,recent_score,win_rate,place_rate,b_count,h_count,s_count
2026-06-27_yashiro_10,sato_taro_tokyo_19900101,1,佐藤太郎,東京,1990-01-01,99期,A級,逃げ,L1,先頭,88.5,0.22,0.41,12,8,3
```

### 欠損時の扱い

- `race_id` が存在しない場合は読み込み不可とする。
- `player_id` が空欄の場合は、`player_name`、`prefecture`、`birth_date` または `generation` から生成する。
- `player_name`、`prefecture`、`bike_number` が欠損している行は読み込み不可とする。
- `line_group`、`line_position` が欠損している場合は、ライン不明として扱う。
- `recent_score`、`win_rate`、`place_rate` が欠損している場合は、スコア計算時に欠損として明示する。
- `b_count`、`h_count`、`s_count` が欠損している場合は、0 とみなさず不明として扱う。

## results.csv

レース結果を持つ CSV です。

Phase 1 では読み込み仕様の定義までを対象にします。SQLite保存と正式な結果照合は Phase 2 で扱います。

### 必須カラム

| Column | Type | Description |
| --- | --- | --- |
| race_id | string | 対象レースID |
| first_player_id | string | 1着選手ID |
| second_player_id | string | 2着選手ID |
| third_player_id | string | 3着選手ID |
| result_order | string | 確定着順 |

### 任意カラム

| Column | Type | Description |
| --- | --- | --- |
| winning_line | string | 決まり手または展開メモ |
| dominant_player_id | string | 主導権を取った選手ID |
| dominant_line_group | string | 主導権を取ったライン |
| actual_development | string | 実際の展開 |
| payout_win | integer | 単勝配当 |
| payout_exacta | integer | 2車単配当 |
| payout_trifecta | integer | 3連単配当 |
| finalized_at | datetime | 結果確定日時 |

### サンプル行

```csv
race_id,first_player_id,second_player_id,third_player_id,result_order,winning_line,dominant_player_id,dominant_line_group,actual_development,payout_win,payout_exacta,payout_trifecta,finalized_at
2026-06-27_yashiro_10,sato_taro_tokyo_19900101,suzuki_jiro_chiba_19920303,tanaka_saburo_osaka_19880505,1-2-3,逃げ,sato_taro_tokyo_19900101,L1,先行ライン主導,240,860,3250,2026-06-27 16:05:00
```

### 欠損時の扱い

- `race_id` が存在しない場合は読み込み不可とする。
- `first_player_id`、`second_player_id`、`third_player_id`、`result_order` が欠損している場合は、正式な結果照合不可とする。
- 配当情報が欠損している場合は、回収率計算の対象外とする。
- `dominant_player_id`、`dominant_line_group`、`actual_development` が欠損している場合は、展開一致率、主導権読み一致率、ライン読み一致率の判定不能として扱う。

## 初期ログ出力との関係

Phase 1 の初期成功条件は、予想が当たることではありません。

初期成功条件:

- `race_id` でレースを追跡できる。
- `player_id` で選手を追跡できる。
- 予想、根拠、結果、反省が同じ ID で接続できる設計になっている。
- 欠損や不明値を暗黙に 0 として扱わない。


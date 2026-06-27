# Race Simulator

この文書は、Project YKP v0.3 における Race Simulator の設計を定義します。

Race Simulator は、順位だけでなく「なぜその展開になりそうか」を説明するための仕組みです。Prediction Engine とは分離し、競輪の時系列展開、ライン、主導権、捲り、差し、荒れやすさを構造化して扱います。

## 1. Race Simulator の目的

Race Simulator の目的は、競輪のレースを時系列フェーズに分け、展開の見立てを説明可能な形で出力することです。

YKP は単なる競輪予想AIではなく、競輪を理解し続ける研究プロジェクトです。そのため、Race Simulator では「誰が上位に来そうか」だけでなく、「どのラインが主導権を取りそうか」「番手差しが起きそうか」「捲りが届きそうか」「荒れそうか」を記録します。

v0.3 では既存 CSV カラムだけを使う前提にします。結果情報は参照しません。SQLite、スクレイピング、機械学習も扱いません。

## 2. Prediction Engine との違い

Prediction Engine は、選手や買い目の候補を出す層です。

Race Simulator は、レース展開を説明する層です。

| Layer | Main Role | Uses Result Data |
| --- | --- | --- |
| Prediction Engine | 予想順位、買い目候補、選手スコアを作る | No |
| Race Simulator | 主導権、ライン展開、差し、捲り、荒れやすさを説明する | No |
| Evaluation | 予想と結果を照合する | Yes |

Race Simulator の出力は Prediction Engine と比較できますが、Prediction Engine の一部にはしません。展開理解を独立させることで、予想が外れた場合でも「順位評価が悪かったのか」「展開理解が悪かったのか」を分けて反省できます。

## 3. 時系列フェーズ定義

### 周回序盤

初手位置、ライン並び、単騎、S回数、前受け傾向を見るフェーズです。

この時点では、主導権そのものよりも、どの選手やラインが動きやすい位置にいるかを見ます。

### 赤板

別線が押さえるか、先行候補が動き出すかを見るフェーズです。

B回数、H回数、脚質、ライン先頭の強さを使い、早めにレースを動かす候補を見ます。

### 打鐘

主導権争いが本格化するフェーズです。

先行候補、競り、単騎の位置取り、ライン人数、番手が無風かどうかを見ます。

### 最終ホーム

主導権ラインが固まりやすいフェーズです。

先行ラインの残りやすさ、番手差しの可能性、三番手の追走、捲りラインの位置を見ます。

### 最終バック

捲りが決まるか、先行ラインが残るかを見るフェーズです。

先行選手の粘り、捲り成功の可能性、番手の余裕、ライン決着の可能性を評価します。

### 4角

直線へ向けて、差し、追込、番手差し、三番手突っ込みが起きるフェーズです。

ライン先頭が残るのか、番手が差すのか、外を踏む選手が届くのかを見ます。

### ゴール

最終的な 1着候補、2着候補、3着候補を整理するフェーズです。

展開コメント、荒れる可能性、信頼度、情報不足理由をまとめます。

## 4. 各フェーズで見る要素

| Phase | Main Elements |
| --- | --- |
| 周回序盤 | S回数、ライン人数、単騎、初手位置の推定、カテゴリ |
| 赤板 | 先行候補、B回数、H回数、脚質、ライン先頭 |
| 打鐘 | 主導権候補、競り、番手、三番手、単騎、ライン人数 |
| 最終ホーム | 先行ライン、番手差し、三番手追走、捲り位置 |
| 最終バック | 捲り、先行残り、ライン決着、番手の余裕 |
| 4角 | 差し、追込、番手差し、三番手突っ込み、外伸び |
| ゴール | 1着候補、2着候補、3着候補、荒れやすさ、信頼度 |

line_group が欠損している場合、Race Simulator は推定しません。情報不足としてコメントし、line_settlement_score やライン関連コメントの信頼度を下げます。

## 5. 出力する構造

v0.3 では、出力は Python オブジェクトとして扱う想定です。JSON保存はまだ実装しません。

### SimulationResult

```text
SimulationResult
- race_id: str
- grade_category: str
- dominant_candidates: list[Candidate]
- phase_comments: list[PhaseComment]
- line_settlement_score: float
- second_position_win_score: float
- makuri_success_score: float
- upset_score: float
- first_candidates: list[Candidate]
- second_candidates: list[Candidate]
- third_candidates: list[Candidate]
- confidence_score: float
- insufficient_data_reasons: list[str]
```

### Candidate

```text
Candidate
- player_id: str
- score: float
- reason: str
```

### PhaseComment

```text
PhaseComment
- phase: str
- comment: str
- related_player_ids: list[str]
- related_line_groups: list[str]
```

## 6. 出力項目

### 主導権候補

主導権を取る可能性が高い選手またはライン先頭を候補として出します。

主に B回数、H回数、脚質、line_position、line_group、カテゴリを使います。

### フェーズ別コメント

周回序盤からゴールまで、各フェーズで見立てた内容をコメントとして出します。

例:

```text
赤板: L1の先頭がH回数とB回数から早めに動く可能性が高い。
最終バック: L2の捲り候補はあるが、ライン人数が少なく届き切る信頼度は中程度。
```

### line_settlement_score

ライン決着のしやすさを示すスコアです。

本物の確率ではありません。v0.3 では 0.0 から 1.0 の rate / score として扱います。

### second_position_win_score

番手差しの起きやすさを示すスコアです。

番手選手の近況、ライン先頭の先行力、ライン人数を見ます。

### makuri_success_score

捲りが成功しやすいかを示すスコアです。

捲り脚質、先行争いの激しさ、ライン構成、カテゴリを見ます。

### upset_score

荒れる可能性を示すスコアです。

競り、単騎、ライン不明、力差の小ささ、チャレンジ特有の不安定さなどを見ます。

### first_candidates

1着候補です。

主導権候補、番手差し候補、捲り候補を展開理由つきで出します。

### second_candidates

2着候補です。

番手、三番手、先行残り、捲り追走などを見ます。

### third_candidates

3着候補です。

三番手、ライン追走、単騎突っ込み、展開待ちの選手を見ます。

### confidence_score

展開見立て全体の信頼度です。

line_group、line_position、B/H/S回数、recent_score などが欠損している場合は下げます。

### insufficient_data_reasons

情報不足の理由です。

例:

```text
- line_group is missing for 2 entries.
- b_count is missing for leading candidates.
- girls category does not use normal line assumptions.
```

## 7. S級 / A級 / チャレンジ / ガールズの違い

### S級

- ライン戦の完成度を高めに評価する。
- 番手差し、捲り、差しの精度を高めに見る。
- 強い単騎や自力選手の一撃も評価する。

### A級

- ラインと先行力をバランスよく見る。
- 近況スコア、B/H回数、番手の安定度を重視する。
- 先行残りと番手差しの両方を見る。

### チャレンジ

- 不安定性を高めに見る。
- 若手、復帰選手、力差の大きいレースを将来的に別扱いしたい。
- v0.3 では upset_score をやや高めに補正する余地を残す。

### ガールズ

- 通常のライン前提では扱わない。
- 個人戦として扱い、line_group の影響は弱める。
- 個人能力、位置取り、先行力、捲り力、近況を重視する。
- line_settlement_score は低めまたは判定対象外に近い扱いにする。

## 8. 必要入力カラム

v0.3 では既存 CSV カラムだけを使う前提です。

`races.csv`:

- race_id
- grade_category
- race_number
- distance_m
- weather
- track_condition

`entries.csv`:

- race_id
- player_id
- bike_number
- player_name
- class_name
- leg_type
- line_group
- line_position
- recent_score
- win_rate
- place_rate
- b_count
- h_count
- s_count

結果情報は参照しません。`results.csv` は Race Simulator の入力にしません。

## 9. 将来追加したいカラム

Race Simulator の精度を上げるため、将来的には以下を追加したいです。

`entries.csv`:

- start_position_tendency
- senko_count
- makuri_count
- sashi_count
- oikomi_count
- recent_finishes
- is_solo
- is_seri
- seri_position
- line_size
- line_strength_score
- bank_compatibility
- distance_compatibility
- return_from_absence
- injury_note
- comments

`results.csv` 評価用:

- actual_phase_summary
- actual_leader_at_hs
- actual_leader_at_bs
- actual_deciding_move
- actual_line_settlement
- actual_upset_level

これらは v0.3 では実装しません。

## 10. 実装予定ファイル

将来実装する場合の予定ファイルです。v0.3 の設計段階では作成しません。

```text
src/ykp/simulation/
  __init__.py
  models.py
  race_simulator.py
  rules.py

tests/
  test_race_simulator.py
```

役割:

- `models.py`: `SimulationResult`、`Candidate`、`PhaseComment`
- `race_simulator.py`: Race Simulator 本体
- `rules.py`: カテゴリ別・フェーズ別の初期ルール
- `test_race_simulator.py`: 主導権、フェーズコメント、カテゴリ差分のテスト

## 11. テスト方針

実装時には、以下をテストします。

- 正常な A級データで SimulationResult が返る。
- B/H回数が高いライン先頭が主導権候補になる。
- 番手選手が second_position_win_score や 1着/2着候補に反映される。
- line_group 欠損時に推定せず、insufficient_data_reasons に理由が入る。
- ガールズでは通常ライン前提の score が弱くなる。
- チャレンジでは upset_score が高めに出る。
- 結果情報を入力しなくても動く。
- Prediction Engine とは独立して動く。

## 12. v0.3 では実装しないこと

v0.3 では以下を実装しません。

- 本物の確率化
- 結果照合
- SQLite
- Web取得
- スクレイピング
- 機械学習
- JSON保存
- `src/ykp/simulation/` 配下の Python 実装

Race Simulator は、まず設計と責務を固めます。実装は、CSV Reader と Data Validator の土台が安定した後に行います。


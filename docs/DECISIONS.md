# Decisions

この文書は、Project YKP の設計判断とその理由を記録します。

設計判断は後から見直される可能性があります。ただし、見直す場合も理由と影響範囲を記録します。

## D001: 初期実装ではスクレイピングしない

Decision:

初期実装では Web スクレイピングを行いません。

Reason:

- 最初に必要なのは予想の自動化ではなく、データ、予想、根拠、結果、反省を追跡できる設計であるため。
- 公開データ取得には、利用規約、robots.txt、アクセス間隔、キャッシュなどの確認が必要なため。
- 取得処理を急ぐと、予想や評価の設計と混ざりやすいため。

Impact:

- Phase 1 は手動 CSV を前提にする。
- 公開データ取得は後の Phase で扱う。

## D002: 最初はルールベースで作る

Decision:

初期の Prediction Engine はルールベースで作ります。

Reason:

- 判断根拠を人間が読める形で残すため。
- 結果照合と反省ログを作る前に機械学習を入れると、改善理由が追いにくくなるため。
- ルールベースは後の機械学習のベースラインになるため。

Impact:

- 初期モデルは説明可能性を優先する。
- 機械学習は反省ログと評価データが蓄積された後に導入する。

## D003: 予想情報と結果情報を分離する

Decision:

予想時点で使える情報と、結果確定後に得られる情報を分離します。

Reason:

- 結果情報が予想ロジックへ混入すると、正しい評価ができなくなるため。
- 後からルールを変更しても、当時の予想根拠を検証できるようにするため。

Impact:

- Prediction は Result を参照しない。
- Evaluation が Prediction と Result を照合する。
- Reflection は Evaluation の結果から作る。

## D004: S級 / A級 / チャレンジ / ガールズを分ける

Decision:

S級、A級、チャレンジ、ガールズを同一モデルで雑に扱わず、カテゴリ別に管理します。

Reason:

- カテゴリごとに展開、選手層、ライン形成、荒れやすさ、評価指標の意味が異なるため。
- ガールズは通常のライン概念と異なる扱いが必要なため。
- チャレンジは不安定性や力差を別に見る必要があるため。

Impact:

- カテゴリ別 Predictor を持つ。
- 評価指標、反省分類、補正係数もカテゴリ別に集計できるようにする。

## D005: 初期成功条件は的中ではなく追跡可能性にする

Decision:

初期成功条件は「予想が当たること」ではなく、「予想、根拠、結果、反省が同じ ID で追跡できること」とします。

Reason:

- YKP は短期的な的中率ではなく、改善サイクルを育てる研究プロジェクトであるため。
- 追跡できない予想は、当たっても改善材料として使いにくいため。
- 後から評価、補正、機械学習へ進むには、ID でつながる履歴が必要なため。

Impact:

- `race_id`、`player_id`、`prediction_id`、`evaluation_id` の設計を重視する。
- Phase 1 ではログ出力と ID 追跡を優先する。

## D006: Prediction Engine だけでなく Race Simulator を将来導入する

Decision:

将来的に Prediction Engine とは別に Race Simulator を導入します。

Reason:

- 予想スコアだけでは、展開の理解を十分に表現できないため。
- 競輪では主導権、ライン、先行争い、捲り、差し、位置取りが結果に大きく影響するため。
- Race Simulator により、複数の展開パターンを比較できるようにするため。

Impact:

- 初期実装では Race Simulator を急がない。
- 将来的に、展開一致率、主導権読み一致率、ライン読み一致率と接続する。
- Prediction Engine の出力と Race Simulator の出力を比較できる設計にする。

## D007: Phase 1 と Phase 2 の境界を分ける

Decision:

Phase 1 は CSV 読み込み仕様とログ出力までを対象にし、Phase 2 で SQLite 保存と正式な結果照合を対象にします。

Reason:

- 最初から保存基盤と照合を同時に作ると、入力仕様とログ設計が不安定なまま複雑化するため。
- CSV、ID、ログの形を先に固めることで、SQLite スキーマを安定させやすくなるため。

Impact:

- Phase 1 では「読める」「出せる」「追跡できる」を重視する。
- Phase 2 では「保存できる」「照合できる」「集計できる」を重視する。

## D008: Race Simulator は Prediction Engine と分離する

Decision:

Race Simulator は Prediction Engine の一部にせず、独立した層として扱います。

Reason:

- Prediction Engine は順位や買い目候補を作る責務を持つため。
- Race Simulator は主導権、ライン、先行、捲り、差し、荒れやすさなど、展開を説明する責務を持つため。
- 予想が外れたときに、順位評価の失敗と展開理解の失敗を分けて反省できるようにするため。

Impact:

- `src/ykp/simulation/` は将来 `src/ykp/prediction/` とは別に作る。
- Race Simulator も Prediction Engine と同じく結果情報を参照しない。
- Evaluation で、Prediction Engine の予想と Race Simulator の展開見立てを別々に照合できる余地を残す。

## D009: Race Simulator の初期出力は確率ではなく score として扱う

Decision:

Race Simulator v0.3 では、`line_settlement_score`、`second_position_win_score`、`makuri_success_score`、`upset_score` などを本物の確率ではなく、初期の rate / score として扱います。

Reason:

- v0.3 では既存 CSV カラムだけを使うため、統計的な確率として扱うには根拠が不足しているため。
- YKP はまず説明可能なルールベースの見立てを重視するため。
- 将来的に結果照合と反省ログが蓄積された後、score を補正または確率化できるようにするため。

Impact:

- UI やレポートでは、v0.3 の値を「確率」と断定しない。
- スコアの理由と情報不足理由を必ず残す。
- 機械学習や統計的確率化は後の Phase で扱う。

## D010: Domain Model は DataFrame を直接扱わない

Decision:

YKP の中心ロジックは、pandas DataFrame を直接扱わず、Domain Model を扱います。

Reason:

- DataFrame は CSV や表形式データを扱うには便利だが、競輪の意味を表現する中心モデルとしては責務が広すぎるため。
- Race Simulator や Prediction Engine に CSV カラム名、欠損処理、型変換を混ぜると保守しにくくなるため。
- 入力元が CSV から SQLite や公開データへ変わっても、中心ロジックを壊さないため。

Impact:

- Data Input 層が CSV / SQLite / 公開データを Domain Model に変換する。
- Race Simulator は `Race` オブジェクトを受け取る。
- Prediction Engine も Domain Model を入力として扱う。
- DataFrame の検査は Data Validator で行い、展開ロジックには持ち込まない。

## D011: Domain Model は不変オブジェクトを基本とする

Decision:

Domain Model は、原則として不変オブジェクトとして設計します。

Reason:

- 予想時点の情報と結果確定後の情報を混ぜないため。
- Prediction、SimulationResult、Evaluation、Reflection の履歴を後から検証できるようにするため。
- 補正や再評価を行う場合も、元の予想や展開見立てを壊さないため。

Impact:

- 変更が必要な場合は既存オブジェクトを書き換えず、新しいオブジェクトとして表現する。
- `Race`、`Player`、`Line`、`Prediction`、`SimulationResult` は、作成後に意味が変わらない前提で扱う。
- 実装時は frozen dataclass などの利用を検討する。

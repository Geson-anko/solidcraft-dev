# MEMORY

solidcraft-dev のメモリ索引。1 メモリ 1 ファイル、ここには 1 行のリンクだけを置く。詳細は各ファイルへ。
本家の規則（solidcraft の AGENTS.md・CONTRIBUTING.md・skill）に書いてあることは写さない。

エージェントの中間メモは [agents/](agents/) 配下にある。

## user

- [ユーザー像](user_role.md) — 日本語でやり取り。mujou の作者で、fork Geson-anko/solidcraft から SolidCraft にコントリビュートする

## feedback（mujou から引き継いだもの）

- [good taste](feedback_good_taste.md) — 特別扱いの分岐はデータ構造で消す。短い関数・浅いインデント・使用者のいない抽象化を作らない
- [ガードは提供シナリオの中だけ](feedback_guards_within_scenarios.md) — 起こりうる誤りを最も早い 1 か所で知らせ、それ以外は YAGNI
- [質問は最後にまとめる](feedback_questions_at_end.md) — 推奨案で進め、確認事項は報告の最後に一覧で。取り返しのつかない操作と公開操作は先に確認
- [日本語の文体](feedback_japanese_style.md) — 翻訳調にしない。読点を減らす、主語と補足を削る、短い項目は体言止め

## feedback（solidcraft）

- [スクリーンショットは solidcraft-dev に置く](feedback_screenshots_in_dev_repo.md) — `screenshots/pr-<N>/` にコミットし、SHA の raw URL で参照する。fork には置かない
- [ビルド結果は /Volumes/Data に](feedback_build_output_on_data_volume.md) — (macOS。Linux 機は `~/hdd`) `CARGO_TARGET_DIR=/Volumes/Data/solidcraft-target`。メインディスクに target/ を作らない（満杯で全停止した）

## project

- [docs/design/ はメンテナが判断する](project_design_docs_are_maintainer_owned.md) — 設計資料（デザインボードの写し）は機能の PR で書き換えない。ずれは PR 本文で触れる

## reference

- [Linux 開発機の GUI 手順](reference_linux_gui_dev.md) — 出力先は `~/hdd`、control channel と `.claude/scripts/sc-control.py` で操作・撮影

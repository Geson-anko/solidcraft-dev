# #8527: Hole / Revolve ダイアログの To Object で平面・構築点を選ぶ

- 重複確認（2026-12-10）: Hole / Revolve のダイアログを扱う open PR なし。ただし #23655（BT-USA, "Revolve: stop at a plane or flat face"）は Revolve の engine とダイアログ（dialogs.rs）に触れていて、#29352 と重なる
- 送る側（`object_point`）は既に `Sel::Plane` → `{plane}`、`Sel::ConstructionPoint` → `{construct_point}` を返す。Hole / Revolve は `to_object_point` を使うので、足りないのはピック受付と編集時のチップの復元だけ
- ピック: Extrude は `extrude_target` で受ける。Hole / Revolve の To Object 入力の accept は FACES|VERTICES|SNAP_POINTS 固定で、作る経路が複数（mode_drafts.object、set_to_object、preset）あるので mask ではなく `candidate_on` で受ける
- 軸に沿う平面の拒否: Hole の向きも Revolve の軸も `candidate_on`（Session のみ）からは安く取れない（canvas の anchor / revolve_axis は app が要る）。engine のエラーに任せる

## Hole（branch feature/2026-12-10/hole-dialog-reference-picks, worktree .claude/worktrees/hole-dialog-picks）
- テスト: hole_place_ui_tests.rs に 2 本（平面の追従と編集のチップ、構築点）
- 実装: `Dialog::reference_target`（candidate_on の extrude_target の直後）で Hole の To Object が Plane / ConstructionPoint を受ける。編集は `to_ref` を `reference_pick` でチップに戻す（position_in_component の分岐より先）
- red: 2 本ともピックが None で落ちた。green 後に穴の底の確認でドリル先端の円錐を踏んだので、底の下 3 mm で中身を確かめる形にした
- guide（features.md）の「ダイアログはまだ」の段落を書き換えた
- 検査: fmt OK、clippy ui-egui -D warnings OK、ui-egui 全体 10473 pass / 5 fail（既知の egui 系 5 本）、app-geometry 新規なし、lists OK、layers OK、mesh-decisions OK、ui-containers OK
- コミット 70c1703fb1

## Revolve（branch feature/2026-12-10/revolve-dialog-reference-picks、9142209681 から）
- テスト: revolve_manipulator_tests.rs に 2 本（YZ 平面 → 90°、構築点 (0,2,12) → 90°、編集でチップが戻る、構築点の Sweep 表示）
- canvas の revolve_display_extent は点しか読まない。構築点は object_place で点にする。平面は表示なし（None）→ follow-up
- Hole の PR と同じ場所に `reference_target` を足すので、後からマージする側で小さな衝突が出る
- red: 2 本ともピックが None。green 後、編集の apply_commands は `timeline.redefine` の `params` の中に `to` があるのでテストを直した。構築点のチップは名前で保存されるので feature: None で戻る（Extrude と同じ）
- 注意: 2 つの worktree で同じ CARGO_TARGET_DIR を使うと、パス依存の crate の成果物が mtime で使い回される（hole 側の solidcore-record が revolve 側に混ざり clippy が E0063）。revolve 側の .rs を touch して全部ビルドし直し、clippy と revolve テスト 37 本が通ることを確認
- 検査: clippy -D warnings OK、ui-egui 全体 10418 pass / 5 fail（既知、ただしこれは touch 前のビルド）、app-geometry / lists / layers / mesh-decisions OK
- コミット 9cdd3aafc7

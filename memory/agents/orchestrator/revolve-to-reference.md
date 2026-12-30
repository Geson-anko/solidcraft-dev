# #8527 PR 4: Revolve To Object を構築平面・構築点に（engine）

- issue: #8527（PR 1 = #22587 マージ済み、PR 2 = #23120 レビュー中、PR 3 = #28817 Hole の draft）
- ブランチ: `feature/2026-12-08/revolve-to-reference`（upstream/main 61adc92be9 から）。worktree `solidcraft/.claude/worktrees/revolve-to-reference`
- 作業はフォークしたエージェントが担当（2026-12-08〜09）。push・PR はしていない

## 方針（ユーザー了承済み）

- 平面は回転軸を含むものだけ受け付ける。回転方向に最初に当たる半平面で止める。軸を含まない平面は拒否する
- 構築点は、選んだ点と同じ扱い（軸まわりの角度）で、参照として追従する
- Hole（d8570eb3ad / 3e65615ce0）と同じ作り: `to_ref: Option<ObjectRef>`、`to` に `#[walk(pick_if = to_ref.is_none())]`、`object_param`、`keep_object_refs`（edit と redefine）、format pending、順番の拒否の文言

## 実装

- solidcore: `solidcore-sweep` の `prism/extrude.rs` に `half_planes_about(origin, axis, plane)`。軸を含む平面の両側の半平面に 1 点ずつ（軸から 1 離れた `origin ± m̂ × â`）を返す。軸と平面のなす角か原点の距離が `HOLDS_AXIS`（1e-9）を超えたら拒否。`solidcore-ops::prism` → `kernel-solidcore::build` → kernel の順に通す（`level_on_plane` と同じ道）。幾何は solidcore にだけ置き、app-geometry の行は増やしていない
- doc eval: Revolve の前半を `revolve_profile` に切り出した。`to_ref` は `object_at` で探し直す。平面なら `revolve_extent_to_plane` が両側の点それぞれを既存の点の処理（`revolve_extent_with_convention`）に通し、回転の小さいほうを選ぶ（f64 の比較だけ）。プロファイルを含む側は sweep 0 → 360 に繰り上がるので、もう片方が選ばれる
- 保存される点: 平面の原点はよく軸の上にあり、その点を送り返す redefine が「target lies on the axis」で落ちた。そこで `revolve_to_plane_point`（doc の公開関数）で実際に止まる半平面の点を求め、engine の `add_feature_in` で `to` に入れる（Revolve で `to_ref` がある時だけ）
- 曲面の To の検索（`curved_face`/`object_face`）は参照がある時は使わない
- パターン: replay に Revolve の特別扱いはなく、ツールを動かしてコピーする作りなので手を入れていない（テストもない）
- Surface Revolve には To Object がないので変更なし
- Hole の PR（#28817）と同じ 3 か所（walk.rs の `Option` 実装、construct.rs の文言、edit.rs の `keep_object_refs` の形）を変えている。後からマージするほうで小さな衝突が出る

## テスト（engine tests.rs、`revolve_two_sides_symmetric_and_to_object` の後ろ）

- 輪の断面（XZ、x 10〜15、z 0〜5）を Z まわり。全周 625π mm³。パラメータ `A` = 60°、構築平面 `Wall` は XZ から `A` 回した Z を含む平面。回る向きは 90° の revolve の bbox で判定し、期待値は `A`（逆向きなら 180° − `A`）
- 4 本: 平面に追従（保存・読み直し、XZ は 180°）、構築点（90° か 270°）と軸を含まない平面の拒否（XY、YZ から 20 mm 離した平面）、名前の変更とタイムラインの順番、redefine で参照が残る
- red: 4 本とも「`to` must be a point [x, y, z] to turn to」で落ちることを確認
- solidcore: `a_plane_holding_a_turns_axis_gives_a_point_on_each_half`

## 検査

- 結果は報告にまとめる（このメモには書き足していない）
- `cargo xtask fmt` は worktree だと vendor/occt-capi の `cargo metadata` が「workspace の外」で落ちる（worktree が本体の checkout の中にあるため）。変更したファイルを rustfmt で直接確認した
- solidcore の crate は別 workspace。テストは `solidcore/` で走らせる

## 段階 4

- フォークはサブエージェントを起動できないので、レビューエージェントは回していない。自己レビューだけ。親がレビューエージェントを回す必要がある

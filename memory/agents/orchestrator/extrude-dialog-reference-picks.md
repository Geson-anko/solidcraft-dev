# #8527 PR 2: Extrude ダイアログで平面・構築点を To / From Object に選ぶ

- issue: #8527（PR 1 = #22587、マージ済み）、#5995（斜めの平面が選べない bug）
- ブランチ: `feature/2026-11-27/extrude-dialog-reference-picks`（upstream/main a6a8b4874e から）
- 重複: #8527 / #5995 を扱う open PR なし。#21596・#22927 は To Object の別の話題（同じダイアログ周りで衝突の可能性あり）

## 段階 1: 計画（2026-11-27）

今の挙動（crates/ui-egui/src/dialogs.rs）
- `extrude_target`: To / From の入力は平行な平面だけ受け付け、`Sel::Vertex`（平面の原点の固定座標）に変える。斜めの平面・垂直な平面は弾く（法線の内積）
- `object_point`: Face / Vertex / Edge の点だけをコマンドに渡す。`Sel::Plane` なら None になり「select the object to extrude to」が出る
- 編集（9695 行あたり）: `extent.to` / `from` / `to2` の点を `Sel::Vertex` で戻す。`to_ref` は読まない

変更
1. `extrude_target`: `Hit::Plane` は `Sel::Plane { name }` のまま返す。斜めの平面も受け付け、押し出し方向に沿う平面だけ弾く。`Hit::ConstructionPoint` も To / From のとき受け付ける
2. `object_target`: `Sel::Plane` と `Sel::ConstructionPoint` を扱う（スケッチと同じ平面にある点・平面は To にならない）
3. `object_point`: `Sel::Plane` を `{plane}`、`Sel::ConstructionPoint` を `{construct_point}` にする。To Object 2 と Revolve には `Sel::Plane` が入らないので影響しない
4. `sync_reach`: 平行な平面・構築点の高さを Distance に表示する
5. 編集: `to_ref` / `from_ref` から `Sel::Plane` / `Sel::ConstructionPoint` のチップを戻す

判断
- 垂直な平面は、選べなくする（既存の内積の判定を流用し、新しい幾何計算は足さない）。app-geometry の検査があるので、新しい関数で内積を計算しない
- `Changes a default:` は推奨 `no`。平行な平面は今も選べるが、固定座標になっていた。平面に追従するのは To Object が言っていることを実際にやる修正、という立場。ユーザーに最後に確認する
- 既存テスト（extrude_auto_to_object_tests.rs）の期待値を `Sel::Vertex` / 点から `Sel::Plane` / `{plane}` に変える（意図した挙動の変更）

## 段階 2〜3（2026-11-27）

- テスト: extrude_auto_to_object_tests.rs で既存の平面テスト 7 本の期待値を `Sel::Plane` / `{plane}` に変え、新規 3 本を足した（斜めの平面 2250 mm³、構築点 1800 mm³、平面の追従 2500→4000 mm³）。extrude_edit_tests.rs に編集時のチップのテストを足した。red は 11 本
- `Top` は原点平面の別名として予約されているので、構築平面の名前には使えない（`Ceiling` にした）
- コミット f7d71321c1（実装とテスト）
- ui-egui 全体で 5 本が失敗するが、main でも同じく失敗する（egui の textures panic など。macOS 環境の問題）
- app-geometry は viewport.rs の turn_axis だけを NEW と報告する（main と同じ。この PR とは関係ない）

## 段階 4: レビューエージェント（ユーザーの指示で回した）

- 1, 2 矢印（canvas.rs の reference_height / from_slope_height が点の配列しか読まない）: 本物。`dialogs::object_place` を足して直した（16d919a94c）。テスト `the_arrow_runs_between_from_and_to_references`。修正を外すと red になる（z 0）
- 3 自動切り替えで斜めの平面も対象になる: 斜めの面と同じ扱いなので、このまま
- 4 sync_reach が平面のレベルをスケッチ原点で測る（engine はプロファイルの内点で測る）: Distance 欄にしか使わないので、このまま
- 5 component の原点 `o:2/origin/O` は object_target を通らずに `{construct_point}` になる: engine が拒否するかエラーを出す。follow-up
- 6 Datum や Offset の参照は、編集すると点として戻る: 参照そのものは engine の keep_object_refs で残る。影響は小さい
- ドキュメント: guide の段落、Preferences のツールチップ（en.json）、docs/design/preferences/pages/tools.md を直した（bb2c42fb27）

## 段階 5: PR（2026-11-27）

- ユーザーの承認のうえで push し、draft PR #23120 を作った（タイトル末尾の `(#8527)` が claim）。`Changes a default: no` はユーザーが了承
- スクリーンショット 7 枚（Lid の選択、OK 後、H を 40 にしたあと、編集時のチップ、Slope、正面から見た斜めの端、構築点 Tip）。release ビルドのアプリを control channel（`--control 27931`、token は scratchpad）で操作して撮った
  - アプリの言語は撮影の間だけ `en` にして、`system` に戻した（ui.prefs は設定を保存する）
  - スタートページの最近使ったファイルに会社の OneDrive のパスが出るので、映さない
  - 画像は fork のブランチ `pr-assets/23120`（コミット 1daf349）に上げ、raw URL を SHA で参照した
- 操作のこつ: ui.click は ui.move の直後だと 1 回目が入らないことがある。選択の欄を確かめてから、もう一度クリックする。OK ボタンにはハンドルの名前がないので、座標でクリックする
- 次: ready にする前にユーザーの承認をもらい、タイトルの `(#8527)` を外す

## レビューと保留（2026-11-28〜12-04）

- CodeRabbit の 3 件はすべて理由を返信して resolve した。To Object 2 の件は CodeRabbit が取り下げた。CI は重いテストを含めてすべて成功した
- bherbruck が `status:decision` を付けて保留にした。理由は `docs/design/preferences/pages/tools.md` を変えたこと。「設計資料の変更は自分で判断する。それまであなたがすることはない」とのこと
- 教訓: `docs/design/preferences/` は非公開のデザインボードの写しで、文言とホバーテキストを verbatim で記録している。コードとのずれは mismatch として書く作りで、直すなら docs だけの別 PR にする（README）。コードの文言を変えても、資料の引用はコードに合わせて書き換えない。PR 本文で「資料の引用と違う文言になった」と触れて、メンテナに任せる

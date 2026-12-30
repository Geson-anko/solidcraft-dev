# #29818 CodeRabbit 2 件の検証

- A（origin plane を component の frame に写せ）: 指摘は誤り。素の `XY` は component 自身の XY（#6000、`refill_plane_input` の "Saved names are local"、mirror の `active component's frame`）。`resolve_plane_in` の Origin は局所の `Plane::named`、穴の始点も局所なので一致している
  - probe（コミットせず削除）: Part を z -5 に動かし、上面から `to: {plane: "XY"}` の穴 → 4π×10（component の XY = world z -5 で止まる）。Extrude cut to XY も 9π×10。world XY なら 5 になるはず
  - 残る UX: component がアクティブなとき、view に world 原点で描かれた design Origin の XY をクリックすると、名前 `XY` が送られ component の XY と読まれる。Create Sketch・Mirror も同じで、全体の慣習。別 issue 候補
- B（Datum の edit 表示）: 本物。picker は `o:<occ>/origin/XY` を出し、`to` は `{plane: key}`、エンジンは Datum で保存。編集時は Face に落ちていた（red: left Face{z 8} / right Plane{o:4/origin/XY}）
  - 修正: `reference_pick` に Datum の arm。Extrude の To/From の編集も同じ関数なので一緒に直る

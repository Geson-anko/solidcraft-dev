# same_extrude_from_face と from_ref

- 呼び出し元: engine cmd/edit.rs の keep_from_level_on_the_same_face / keep_from_curved_level_on_the_same_face（timeline.edit と timeline.redefine）。旧設計の from_level / from_curved_level を「同じ From 面」の編集で保つかの判定のみ。
- build は from_ref があると from_level / from_curved_level を読まない（from_face が None）。なので ref 側での誤判定は、その後 From を面に戻したときだけ表に出る。
- バグ: 旧設計(from_level)で From を斜面上の構築点に変える → 点の格納座標が同じ斜面に乗るので plane 比較が true → フラグ残存 → 再び斜面を pick すると新規 pick なのに level 開始のまま。
- redefine は keep_from_level が keep_object_refs より前に走る点に注意（new はまだ ref 復元前）。
- 修正案: from_ref を持つ側は pick 無し扱い（false）。
- 別件メモ: canvas.rs from_slope_height は From 構築点が斜面上にあると slope 高さを出すが build は Level。範囲外。

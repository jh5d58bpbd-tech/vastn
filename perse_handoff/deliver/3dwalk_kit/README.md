# 3Dウォーク 一式（和食店モデル入り）

内装の3Dモデルに Blender Cycles の照明を焼き付けて、ブラウザ（スマホ・PC）で
ジョイスティックで自由に歩けるようにする仕組みです。新しいリポジトリへ、このフォルダの中身をそのまま入れてください。

## フォルダ構成
```
viewer/                 … そのまま公開できる完成品（静的ファイルだけ）
  index.html            … 3Dウォークのページ（three.js r149 を cdnjs から読み込み）
  model.json            … 形・UV・歩ける範囲（5cmグリッド）
  night_0/1.jpg day_0/1.jpg … 焼き付けた照明（4096×4096 ×2枚 ×昼夜）
pipeline/
  render/dshop.py       … 店の形（図面から起こした寸法。ここを直せば図面変更に追従）
  render/dshop_color.py … 素材・色・照明
  render/dshop_tour.py  … 昼／夜の照明の切り替え
  render/post2.py       … 色の仕上げ（ACES）
  blender/kyuke_cycles.py … シーンを Blender に組む共通部分
  blender/dshop_bake.py   … 照明をテクスチャへ焼き付け（atlas 作成・Cycles bake・ノイズ除去）
  blender/rt_export.py    … ブラウザ用に書き出し（model.json と jpg）
requirements.txt
```

## 見るだけ
```bash
cd viewer && python3 -m http.server 8000   # → http://localhost:8000
```
index.html をダブルクリックしただけでは読み込めません（ブラウザの制限）。
GitHub Pages・Netlify などの静的ホスティングにも `viewer/` をそのまま置けます（使う前に費用・規約を確認）。

## 作り直す（図面・色を変えたとき）
```bash
pip install -r requirements.txt            # Python 3.13（bpy 5.3 が対応する版。このプロジェクトは 3.13 で確認）
cd pipeline/blender
SCENE=dshop_tour TOUR_MODE=night python3 dshop_bake.py 4096 40 out/rt   # 夜（4コアで約30分）
SCENE=dshop_tour TOUR_MODE=day   python3 dshop_bake.py 4096 40 out/rt   # 昼（同じ割り付けを再利用）
python3 rt_export.py out/rt ../../viewer
```
- 試し焼き：`dshop_bake.py 512 4 out/test`（十数秒）で形と歩ける範囲を確認してから本番。
- 形を変えたら `out/rt` を消してから焼く（mesh.npz に前の割り付けが残るため）。
- 広い建物：`PAGES=4` などで焼き付け画像を増やす。

## 座標
単位 m、x=東、y=上、z=南、原点=北西の室内角。three.js でもそのまま同じ座標。
viewer の yaw 0 = 北（−z）、プラス=東回り。部屋ボタンの位置は index.html の `ROOMS`。

## 既知の課題
- 光沢（床やカウンターの映り込み）は焼いていない。黒い床は少し沈んで見える。
- 厨房内・トイレ内は歩行範囲外。
- 図面・参考写真（元資料）は同梱していない。必要なら別途。

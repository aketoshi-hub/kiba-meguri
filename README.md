# 気場めぐり（仮称）

仙道気功家・宗像朱利が選ぶ、全国の気場（パワースポット）案内。ミエナイ健康アーカイブの姉妹サイト。

- データ：`data/spots.json`（1か所1件）
- ページを作る：`python3 scripts/build.py` → `public/`
- 占い（九星気学の吉方位・暦の吉日）：`site/kyusei.js`。見る人の端末の中だけで計算する
- 地図：Leaflet（`site/static/leaflet`、BSD-2）＋国土地理院の地理院タイル
- 公開：Cloudflare Pages（ビルド `python3 scripts/build.py`、出力 `public`）

試作中は `robots.txt` と `noindex` で検索に載せない。公開時に外す。

表現のルール：効果を言い切らない（「治る」「運気が上がる」と書かない）。ご利益は「伝わるご利益」として伝承の紹介にとどめる。健康に触れるページには、人によって感じ方が違うことを毎回言い方を変えて添える。

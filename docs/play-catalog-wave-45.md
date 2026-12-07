# 親子の遊び図鑑 35 → 45
Draft PR #87。5つの月齢区分に各2案。既出35案のIDとリンクを保持し、案ごとに元の版と同じ形式のオリジナルSVGを収録。市販品のイラストや生成画像は使用しない。日替わり推薦、商品比較、本番配信は変更しない。

| 時期 | 追加した遊び | 編集の要点 |
|---|---|---|
| 0〜2か月 | まるとしましま／おくちの無音ショー | 明暗と口の動きに注目。見たりまねたりすることを求めない |
| 3〜5か月 | 床でこんにちは／足が動いたら、お返事 | 覚醒中のうつぶせ、赤ちゃんの自発的な動きに応答 |
| 6〜8か月 | 右から左へ、お引っ越し／ゆっくり動く車 | 持ち替えは任意。大きな対象月齢向け玩具、床の上 |
| 9〜11か月 | めくると、どうなる？／カップをねかせて、おこして | 出現を予想し、物の向きを観察。仕掛けを大人が支える |
| 1〜2歳 | くまさんの、おやつごっこ／まるのおうち、しかくのおうち | 空の手だけで食べるまね。安全な大きさの玩具で向きを探る |

## 編集時に照合した原典
2026-12-06確認。既存の共通注意事項に加え、各案で使う姿勢・道具・終了サインを明記。CDCの月齢チェックは遊べるかどうかの判定や発達効果の根拠ではなく、年齢に伴う観察の背景資料として使用した。

- CDC [2か月](https://www.cdc.gov/act-early/milestones/2-months.html)・[4か月](https://www.cdc.gov/act-early/milestones/4-months.html)・[6か月](https://www.cdc.gov/act-early/milestones/6-months.html)・[9か月](https://www.cdc.gov/act-early/milestones/9-months.html)・[15か月](https://www.cdc.gov/act-early/milestones/15-months.html)。
- 米国小児科学会 [うつぶせ遊びと睡眠の区別](https://www.healthychildren.org/English/ages-stages/baby/sleep/Pages/Back-to-Sleep-Tummy-to-Play.aspx)・[誤飲と窒息の予防](https://www.healthychildren.org/English/health-issues/injuries-emergencies/Pages/Choking-Prevention.aspx)。
- 消費者庁 [おもちゃなど小さなものの誤飲事故の注意喚起](https://www.caa.go.jp/policies/policy/consumer_safety/child/project_001/mail/20210225/)。

## 検証
- fixtureでのサイト生成、Python回帰207件、JavaScript回帰50件。
- Chromium / WebKit × 320・390・1440px の36画面（一覧＋5月齢ページ）。45件の表示、全詳細への導線、各月齢9件、新規10件の手順と安全欄、SVGの読込、横スクロール、絞り込み、空状態、保存と解除を検証。
- ローカルの生成物での検証。iOS実機・実際の親子による遊びやすさの検証は未実施。新しい日替わり機能は追加していない。

"""Editorial content: independent from product data and affiliate ranking."""
from .config import SITE_URL
from .render import shell, esc, static_version

ARTICLES = (
    {
        "slug": "why-babies-grasp",
        "kind": "赤ちゃんの科学",
        "number": "01",
        "title": "赤ちゃんはなぜ指をぎゅっと握るの？",
        "lead": "小さな手に隠れた、神経と体の不思議。",
        "intro": "赤ちゃんの手に指が触れると、きゅっと握られることがあります。自分からつかもうとしているように見えますが、新生児期には、生まれつき備わっている反射が関係することがあります。",
        "sections": (
            ("手のひらに触れると起きる反応", "手掌把握反射（しゅしょうはあくはんしゃ）と呼ばれる反射です。手のひらへの刺激に応じて指が曲がります。反射とは、意識的に動こうと決めなくても刺激に反応して起きる動きのことです。"),
            ("成長とともに変わる動き", "乳児の神経系は成長とともに発達し、原始反射の現れ方も変わります。初めから備わる反射と、自分の意思で物に手を伸ばす動きは区別して考えます。日々の手の動きに目を向けると、成長を感じるきっかけになります。"),
            ("知識として楽しむ", "反射を家庭で検査したり、握った手で赤ちゃんの体を支えたりしないでください。反応だけで発達の正常・異常は判断できません。心配なことは乳幼児健診や小児科で相談してください。"),
        ),
        "source": ("日本小児神経学会「小児神経学的検査チャート作成の手引き」14. 原始反射（手掌把握反射）", "https://www.childneuro.jp/about/6438/"),
        "note": "一般的な科学の読み物です。診断・医療監修を受けた記事ではありません。",
    },
    {
        "slug": "diaper-changing-station",
        "kind": "お世話ガイド",
        "number": "02",
        "title": "おむつ替えの準備を、家族で迷わない仕組みに",
        "lead": "買い足す前に、置き場所と在庫を整える。",
        "intro": "おむつ替えの途中で必要なものを探すのは避けたいもの。家族が同じ場所から必要なものを見つけられるように、手持ちの用品を整理しておく方法を紹介します。",
        "sections": (
            ("使うものを一か所に", "今使っているサイズのおむつ、おしりふき、使い終わったおむつを片づける袋など、家庭で必要なものを書き出します。赤ちゃんの手が届かない収納場所を決め、袋などは安全に管理してください。お世話を始める前に必要なものを用意します。"),
            ("開封中と未開封を分ける", "買い足すときには未開封のパックだけでなく、開封中の残り枚数も確認します。現在使える同じサイズの在庫を数えておくと、重複購入を防ぐ助けになります。"),
            ("必要な分だけ計画する", "たとえば1日5枚、14日使う予定なら70枚。すでに50枚あるなら不足は20枚です。これは計算例で、赤ちゃんごとに使用枚数やサイズ変更の時期は異なります。余裕分は家庭の状況に合わせて考えましょう。"),
        ),
        "source": None,
        "note": "編集部の整理・家事の工夫です。医療やおむつ替えの手技を説明する記事ではありません。",
    },
    {
        "slug": "where-is-the-wipe",
        "kind": "育児あるある",
        "number": "03",
        "title": "おしりふき、ここにもあった。",
        "lead": "探し物の多い一日を、短い創作で。",
        "intro": "買い物前の家族会議。今日こそ、おしりふきを切らさない。",
        "sections": (
            ("朝：在庫ゼロのつもり", "「おしりふき、もうないよね？」冷蔵庫の買い物メモに、大きな文字で書き足した。"),
            ("昼：発見その一", "いつもの棚の奥に、未開封の一袋。メモからおしりふきを消そうとした、そのとき。"),
            ("夕方：発見その二", "外出用バッグにも、もう一袋。「あれ、今日のお買い物は……？」メモには、きれいに消した跡だけが残った。"),
        ),
        "source": None,
        "note": "これは日常を題材にしたオリジナルの創作です。実際の利用者の投稿・体験談ではありません。",
    },
    {
        "slug": "baby-color-perception",
        "kind": "赤ちゃんの科学",
        "number": "04",
        "title": "赤ちゃんは青と緑を見分けられる？",
        "lead": "色の名前を覚える前の、色の世界。",
        "intro": "色の名前をまだ話せない赤ちゃんは、青と緑の違いをどう捉えているのでしょうか。",
        "sections": (
            ("言葉を覚える前にも", "中央大学、日本女子大学、東北大学の共同研究では、乳児の脳が青と緑の違いに反応することが示されました。色を区別することと、色の名前を言えることは同じではありません。"),
            ("色には境目がある？", "青から緑へ少しずつ変化する色の帯を思い浮かべてください。色そのものは連続的に変わっても、私たちは青や緑というまとまりで扱います。こうした分類がどのように生まれるかは、色知覚の興味深い問いです。"),
            ("研究の範囲", "この結果はすべての乳児が大人と同じ色の世界を経験していることや、特定の色のおもちゃが発達に優れていることを示すものではありません。家庭で色を見せて発達を判定することもできません。"),
        ),
        "source": ("中央大学・乳児のカテゴリカル色知覚の脳内処理（2016年2月9日）", "https://www.chuo-u.ac.jp/academics/faculties/letters/news/2016/02/15791/"),
        "note": "大学の研究発表を基にした一般的な科学の読み物です。医療監修・発達判定ではありません。",
    },
    {
        "slug": "baby-visual-illusion",
        "kind": "赤ちゃんの科学",
        "number": "05",
        "title": "赤ちゃんと大人では世界の見え方が違う？",
        "lead": "色と動きの組み合わせから、脳の働きを知る。",
        "intro": "見ている世界は、目に入った情報を脳が処理した結果です。その処理はどのように発達するのでしょうか。",
        "sections": (
            ("色と動きの組み合わせ", "物を見るとき、脳は色や動きなどの情報をまとめます。特定の映像では、周辺にある点の色と動きの組み合わせを実際と異なるように感じる錯視が起きます。"),
            ("乳児の視線から調べる", "北海道大学、日本女子大学、中央大学の共同研究では、4〜8か月の乳児に実験映像を提示しました。半年未満と半年以降のグループでは、映像を見る時間の傾向が異なり、特定の錯視に関する反応の違いが示されました。"),
            ("見えることの奥深さ", "研究は、複数の視覚情報をまとめる働きの発達を考える手がかりです。赤ちゃんにはあらゆる錯視が起きない、あるいは大人より視力がよいという意味ではありません。家庭で発達を判定するための検査ではありません。"),
        ),
        "source": ("中央大学・生後半年未満の乳児における特徴統合能力（2023年12月6日、DOI: 10.1098/rspb.2023.2134）", "https://www.chuo-u.ac.jp/aboutus/communication/press/2023/12/68957/"),
        "note": "大学の研究発表を基にした一般的な科学の読み物です。医療監修・発達判定ではありません。",
    },
    {
        "slug": "outing-slippers",
        "kind": "育児あるある",
        "number": "06",
        "title": "おでかけ前、最後のひとつ。",
        "lead": "赤ちゃんの持ち物は、全部そろったはず。",
        "intro": "今日は家族でおでかけ。忘れ物がないように、二人で持ち物を確認した。",
        "sections": (
            ("準備完了", "おむつ、おしりふき、着替え。よし、全部入れた！"),
            ("いざ玄関へ", "「忘れ物なし！ 行こう！」二人で顔を見合わせ、玄関へ。"),
            ("忘れていたもの", "……あれ？ 自分の足元、まだスリッパだった。赤ちゃんの準備は完璧。大人の準備は、あと一つ。"),
        ),
        "source": None,
        "note": "これは日常を題材にしたオリジナルの創作です。実際の利用者の投稿・体験談ではありません。",
        "date": "2026-12-03",
    },
    {
        "slug": "winter-outing-preparation",
        "kind": "お世話ガイド",
        "number": "07",
        "title": "冬のおでかけ、玄関で迷わない支度",
        "lead": "前日のひと工夫で、朝の持ち物確認を短く。",
        "intro": "寒い季節は、いつもの荷物に上着や季節の持ち物が加わります。家族で同じ準備の流れを共有して、出発直前の探し物を減らしてみませんか。",
        "sections": (
            ("前日：行き先と予定を確認", "移動時間、屋内で過ごす時間、立ち寄る場所を確認します。天気予報も見て、必要な着替えや雨具などを考えます。予定が変わったら持ち物リストも見直しましょう。"),
            ("玄関：いつもの荷物と当日の荷物を分ける", "おむつやおしりふきなど、いつも持っていくものは外出用バッグへ。洗濯中の着替えや、その日に追加するものは別のメモにします。準備したバッグは赤ちゃんの手の届かない場所で管理します。"),
            ("出発前：赤ちゃんと大人の持ち物を確認", "赤ちゃんの荷物だけでなく、鍵、財布、スマートフォン、交通系ICカードなども確認。家族で一緒にチェックしてから出発します。すべて買い足す必要はなく、まず家にあるものを使います。"),
            ("帰宅後：次の外出のために", "使ったおむつや着替えを補充し、濡れたり汚れたりした物を取り出します。次に出かけるときのため、バッグに何が残っているか確認しておきます。"),
        ),
        "source": None,
        "note": "編集部の持ち物整理・家事の工夫です。衣服の適正な枚数や温度、医療・健康上の判断を示す記事ではありません。",
        "date": "2026-12-03",
    },
    {
        "slug": "baby-hears-vowel-sounds",
        "kind": "赤ちゃんの科学",
        "number": "08",
        "title": "赤ちゃんは、ことばの音をどう聞き分ける？",
        "lead": "聞き慣れた言語では、似た母音はどう聞こえるのでしょう。",
        "intro": "同じ「い」でも、人や話す場面によって響きは少しずつ違います。まだおしゃべりをしない赤ちゃんは、その小さな音の違いをどう聞き取っているのでしょう。",
        "sections": (
            ("同じ「い」でも、響きは少しずつ違う", "声の高さや口の形が少し違っても、大人は「同じ母音だ」と聞くことがあります。反対に、ある言語では少しの響きの違いで別の母音になることも。音が聞こえることと、二つの音を別の音として聞き分けることは、同じではありません。"),
            ("研究では、音が変わったときの反応を見た", "米国とスウェーデンで、生後6か月の乳児を各32人、計64人調べた研究があります。合成した母音を繰り返し、似た音に変わる試行と変わらない試行を用意しました。研究者は、音が変わったことを振り向きで知らせる手続きを使い、両方の試行の反応を比べました。"),
            ("よく耳にする言語の母音は、似た音がまとまりやすい", "この実験では、日ごろ聞いている言語の代表的な母音に近い音どうしを、別の音として区別した反応が少なくなる傾向がありました。扱ったのは米国英語とスウェーデン語の特定の母音です。すべての音の聞こえ方や、この変化が始まる月齢、ことばを話し始める時期までを測った研究ではありません。"),
            ("家庭で聞こえを調べる必要はありません", "声に反応しないことが一度あっても、この研究のように判断することはできません。反応を試すために大きな音を出す必要もありません。聞こえやことばの発達で気になることは、乳幼児健診や小児科で相談してください。"),
        ),
        "source": ("Kuhl ほか『Science』255巻、606–608頁（1992年、DOI: 10.1126/science.1736364）", "https://people.uleth.ca/~fangfang.li/Psychology3850/readings/Kuhl1992_speechPerception.pdf"),
        "additional_sources": (
            ("米国国立難聴・コミュニケーション障害研究所（NIDCD）｜聞こえとことばの発達", "https://www.nidcd.nih.gov/health/speech-and-language"),
            ("こども家庭庁｜乳幼児健診に関する取組み", "https://www.cfa.go.jp/policies/boshihoken/nyuyojikenshin/"),
        ),
        "note": "発達には個人差があります。一般向けの研究紹介であり、診断・家庭での検査・訓練を勧めるものではありません。",
        "date": "2026-12-08",
        "checked": "2026-12-08",
        "daily": False,
    },
    {
        "slug": "baby-searches-hidden-toys",
        "kind": "赤ちゃんの科学",
        "number": "09",
        "title": "見えなくなったおもちゃを、赤ちゃんはどう探す？",
        "lead": "目で追うことと、手を伸ばして探すこと。見えない物への反応は、一つではありません。",
        "intro": "床に転がったおもちゃが箱の陰に隠れたとき、赤ちゃんがしばらくその場所を見つめることがあります。見えなくなっても物はそこにある、と捉えることを「物の永続性」と呼びます。研究では、何を見たかと、どんな動きをしたかを分けて調べてきました。",
        "sections": (
            ("「長く見る」を手がかりにした研究", "1987年の実験では、箱を隠した板がそこで止まる場面と、箱があった場所を通り抜けるように見える場面を見せました。生後4か月半の群と、3か月半のうち板の動きに早く慣れた一部では、通り抜けて見える場面を長く見ました。研究者は、箱が見えなくなってもその場所にあると予想した可能性を考えました。"),
            ("長く見た理由は、一つとは限らない", "長く見ること自体は、物の存在を理解した直接の証明ではありません。別の研究では、生後5か月半の乳児が板の動きをどれくらい見慣れていたかによって、注目する場面が変わりました。見慣れなさも反応に影響します。これらの結果を、全員に当てはまる開始月齢として読むことはできません。"),
            ("目を向けることと、取り出すことは別", "隠れた側を見るだけの場合と、自分で手を伸ばして取り出す場合では、必要な動きが違います。米国CDCの目安では、生後9か月ごろに落ちて見えなくなった物を探す様子、1歳ごろに大人が隠すところを見た物を探す様子が挙げられています。異なる行動の目安で、できる日を決めるものではありません。"),
            ("遊びは採点しなくて大丈夫", "大人が自分の顔を両手で隠す「いないいないばあ」なら、道具がなくても楽しめます。赤ちゃんの顔には何もかけません。目をそらしたり飽きたりしたら切り上げて、反応を何度も試さなくて大丈夫です。発達には個人差があります。心配なことは乳幼児健診や小児科で相談してください。"),
        ),
        "source": ("Baillargeon『Developmental Psychology』23巻655–664頁（1987年、DOI: 10.1037/0012-1649.23.5.655）", "https://labs.psychology.illinois.edu/ICL/articles.old/baillargeon1987.pdf.pdf"),
        "additional_sources": (
            ("Bogartz、Shinskey、Schilling『Infancy』原著（2000年、PMID: 32680304）", "https://pubmed.ncbi.nlm.nih.gov/32680304/"),
            ("米国CDC｜9か月ごろの発達の目安", "https://www.cdc.gov/act-early/milestones/9-months.html"),
            ("米国CDC｜1歳ごろの発達の目安", "https://www.cdc.gov/act-early/milestones/1-year.html"),
        ),
        "note": "一般向けの研究紹介です。注視時間と手を使った探索を区別し、家庭での発達検査・訓練を勧めるものではありません。",
        "date": "2026-12-08",
        "checked": "2026-12-08",
        "daily": False,
    },
    {
        "slug": "baby-crawling-to-walking",
        "kind": "赤ちゃんの科学",
        "number": "10",
        "title": "ハイハイから歩き始めると、何が変わる？",
        "lead": "進む場所が同じでも、姿勢が変わると見える高さと体の支え方が変わります。",
        "intro": "ハイハイでよく通る場所でも、立って進むと見えるものや、床に触れるところが違います。歩き始めは、前に進むだけでなく「この姿勢でここを通れるかな」と、体の使い方を探っていく時期でもあります。",
        "sections": (
            ("床を支える手が、空く", "手と膝で進むハイハイと、足で体を支える歩行では、床に触れるところが違います。立つと目の位置が高くなり、地面との距離の感じ方も変わります。同じ場所でも、どこに手や足を置けるかは姿勢によって違います。"),
            ("坂道の研究で見えた、姿勢ごとの学び", "1997年の研究では、同じ乳児をハイハイの初期から歩き始めた後まで追い、傾きの異なる坂での反応を比べました。ハイハイに慣れるにつれ、その姿勢で進めそうな坂を見分ける反応が増えました。一方、歩き始めには、ハイハイで身につけた坂での判断がそのまま移る様子は見られませんでした。これは坂を使った研究の結果で、ハイハイの経験が歩行に役立たないという意味ではありません。"),
            ("ハイハイは、全員が同じ順に通るものではない", "WHOの5か国816人の調査では、35人（4.3%）に手と膝をつくハイハイが観察されませんでした。この割合は調査集団での結果で、発達を家庭で判定する数字ではありません。赤ちゃんによって動き方や順序は異なります。発達について気がかりなことは、乳幼児健診や小児科で相談してください。"),
            ("家庭では、実験ではなく安全な場所を", "坂や段差で試したり、立つ・歩くように促したりする必要はありません。平らな床で、大人がそばにいるときの自発的な動きを見守りましょう。階段には近づけないようにし、設置したベビーゲートは取扱説明書に従って閉めてロックします。昨日通れた場所でも、赤ちゃん自身の判断に安全を任せません。"),
        ),
        "source": ("Adolph『Learning in the Development of Infant Locomotion』原著（1997年、DOI: 10.2307/1166199）", "https://www.jstor.org/stable/1166199"),
        "additional_sources": (
            ("WHO｜運動発達の6項目を追った調査（2006年、本文・図1）", "https://www.who.int/docs/default-source/child-growth/child-growth-standards/indicators/motor-development-milestones/who-motor-development-study-windows-of-achievement-for-six-gross-motor-development-milestones.pdf"),
            ("消費者庁｜子どもの転落事故に注意（階段等からの転落）", "https://www.caa.go.jp/policies/policy/consumer_safety/caution/caution_061/"),
            ("こども家庭庁｜乳幼児健診に関する取組み", "https://www.cfa.go.jp/policies/boshihoken/nyuyojikenshin/"),
        ),
        "note": "一般向けの研究紹介です。個人の発達を判定したり、家庭で坂や段差を使う検査・練習を勧めたりするものではありません。",
        "date": "2026-12-08",
        "checked": "2026-12-08",
        "daily": False,
    },
    {
        "slug": "baby-taking-turns-with-voices",
        "kind": "赤ちゃんの科学",
        "number": "11",
        "title": "「あー」のあとに、もうひと声。赤ちゃんとの声のやりとり",
        "lead": "言葉になる前から続く、声と声のあいだの小さなやりとり。",
        "intro": "赤ちゃんが「あー」と声を出し、大人が「あー」と返す。少し静かになってから、赤ちゃんがまた声を出す。言葉の意味を伝える前にも、声が重なったり、間があいたりしながら、二人のやりとりが続きます。",
        "sections": (
            ("声が重なるときも、間があくときも", "12組の母子が遊ぶ様子を、生後3〜18か月の6時点で追った研究があります。声が重なる場面と、一方の声が終わってから相手が声を出すまでの間を分けて調べました。この研究では、生後9・12か月の赤ちゃんの間は生後5か月のときより長めでした。月齢が上がるほどすぐ返すようになる、という単純な変化ではなかったのです。家庭で測る目安ではありません。"),
            ("声に続けて返すと、声の形が変わることも", "別の実験では、生後9か月半ごろの乳児60人を対象に、母親が赤ちゃんの声の直後に返す条件と、別の親子のやりとりで記録されたタイミングに沿って返す条件を比べました。直後に返した条件では、聞いた声と似た音の組み立て方が、その場の喃語（「ばば」など、言葉になる前の声）に現れました。同じ声をそのまままねたという結果ではなく、長期的に言葉の発達が早まるかを調べた実験でもありません。"),
            ("返事がなくても、やりとりは続く", "顔が合ったときに短く声を返す。静かになったら少し待ってみる。それだけでも普段のやりとりになります。赤ちゃんが声を返すとは限らず、表情が変わることも、視線をそらすこともあります。毎回返事をする必要も、間の長さを測ったり、声を出すよう促し続けたりする必要もありません。発達や聞こえ方が気になるときは、家で確かめようとせず、乳幼児健診や小児科で相談してください。"),
        ),
        "source": ("Hilbrink・Gattis・Levinson｜母子の声の交代を追った縦断研究（2015年、本文・図4）", "https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2015.01492/full"),
        "additional_sources": (
            ("Goldstein・Schwade｜返すタイミングと喃語の変化（2008年、著者所属大学掲載の原著PDF）", "https://bpb-us-e1.wpmucdn.com/blogs.cornell.edu/dist/0/5427/files/2022/01/2008-Goldstein-Schwade-Psych_Sci.pdf"),
            ("米国国立聴覚・伝達障害研究所（NIDCD）｜ことばの発達と個人差", "https://www.nidcd.nih.gov/health/speech-and-language"),
        ),
        "note": "一般向けの研究紹介です。返事の回数や速さを試験・訓練・発達判定に使うものではありません。",
        "date": "2026-12-09",
        "checked": "2026-12-09",
        "daily": False,
    },
    {
        "slug": "baby-looks-to-caregiver",
        "kind": "赤ちゃんの科学",
        "number": "12",
        "title": "初めてのおもちゃ。赤ちゃんが大人の顔を見るのはなぜ？",
        "lead": "見慣れないものを前に、そばにいる人の表情や声が手がかりになることがあります。",
        "intro": "初めて見るおもちゃに手が伸びかけて、赤ちゃんがふっと大人の方を見る。そのまま手を伸ばすこともあれば、少し離れて見ているだけのことも。どう関わろうか迷う場面で、周りの人の表情や声を手がかりにすることを、研究では「社会的参照」と呼びます。ただ、一度顔を見た理由までは、そのしぐさだけでは分かりません。",
        "sections": (
            ("声だけでも手がかりになった実験", "生後12か月の赤ちゃん90人を対象に、初めて見るおもちゃのそばで、母親の表情だけ、または声だけから反応が伝わる条件を比べた研究があります。声だけの条件では、怖がるような声を聞いた赤ちゃんは、平静な声を聞いた赤ちゃんより母親を長く見て、おもちゃにはあまり近づきませんでした。一方、喜んだ声と平静な声で、反応に明確な差は見つかりませんでした。どんな場面でも声の方が大事、という結果ではありません。"),
            ("何に向けた反応かも、手がかりになる", "別の実験では、二つの見慣れないもののうち一つに向けて、映像の中の人物が反応しました。生後12か月のグループでは、否定的な反応を向けられた方のおもちゃを避ける傾向がありました。生後10か月のグループでは、おもちゃへの関わり方に一貫した変化は見られませんでした。二つの月齢を比べた実験で、できるようになる時期を決めるものではありません。映像を見せて練習する必要もありません。"),
            ("迷う時間も、そばで一緒に", "日常で赤ちゃんが見返してきたら、普段どおりの声で「初めて見たね」と返すくらいで十分です。近づいても、しばらく見ているだけでも、その子のペースで。怖がらせたり、顔を見るかを試したりする必要はありません。人とのやりとりや発達が気になるときは、日ごろの様子を乳幼児健診や小児科で伝えてください。"),
        ),
        "source": ("Mumme・Fernald・Herrera｜表情と声を分けて調べた実験（1996年、著者所属大学掲載の原著抄録）", "https://profiles.stanford.edu/anne-fernald"),
        "additional_sources": (
            ("Mumme・Fernald｜映像で見た反応と、その後のおもちゃへの行動（2003年、原著抄録）", "https://pubmed.ncbi.nlm.nih.gov/12625447/"),
            ("米国小児科学会（AAP）｜赤ちゃんの社会性と感情の発達", "https://www.healthychildren.org/English/ages-stages/baby/Pages/Emotional-and-Social-Development-8-12-Months.aspx"),
        ),
        "note": "一般向けの研究紹介です。顔を見た回数や月齢だけで、発達や親子の関係を判定することはできません。",
        "date": "2026-12-09",
        "checked": "2026-12-09",
        "daily": False,
    },
)
CHECKED = "2026-12-02"

def article_url(item):
    return SITE_URL+"parenting/"+item["slug"]+"/"

def editorial_entry():
    return f'<section class="editorial-entry" aria-labelledby="editorial-entry-title"><div><div class="section-kicker">LITTLE BABY JOURNAL</div><h2 id="editorial-entry-title">赤ちゃんと、育つ毎日。</h2><p>育児のヒント、体の不思議、ちょっと笑える日常。買い物の予定がなくても楽しめる読み物です。</p></div><a href="{SITE_URL}parenting/" data-nav-source="home_parenting_journal">子育て読みものへ →</a></section>'

def daily_discovery():
    """Only rotate already published, reviewed science stories."""
    from .render import static_version
    items=[item for item in ARTICLES if item["kind"]=="赤ちゃんの科学" and item["source"] and item.get("daily", True)]
    if len(items)<2:
        return ""
    cards="".join(
        f'<article class="journal-daily-card" data-daily-card{"" if i==0 else " hidden"}><small>赤ちゃんの科学</small><h3>{esc(item["title"])}</h3><p>{esc(item["lead"])}</p><a href="{article_url(item)}" data-nav-source="journal_daily_discovery">今日の読みものを読む →</a></article>'
        for i,item in enumerate(items)
    )
    return f'''<section class="journal-daily" data-journal-daily aria-labelledby="journal-daily-title"><div class="section-kicker">DAILY DISCOVERY</div><h2 id="journal-daily-title">今日の赤ちゃん豆知識</h2><p data-daily-date>おすすめの読みもの</p>{cards}<p class="small">確認済みの科学記事から、日本時間の日付に合わせて紹介します。</p></section><script defer src="{SITE_URL}static/journal-daily.js?v={static_version('journal-daily.js')}"></script>'''

def render_parenting_index():
    from .parenting_tools import outing_entry, age_entry
    from .age_navigation import entry
    from .play_catalog import entry as play_entry
    from .render import static_version

    def story_link(item):
        thumbnail=""
        assets={
            "why-babies-grasp":("journal-science-grasp.svg",960,420),
            "baby-color-perception":("journal-science-color.svg",960,420),
            "baby-visual-illusion":("journal-science-binding.svg",960,420),
            "baby-hears-vowel-sounds":("journal-science-listening.svg",960,420),
            "baby-searches-hidden-toys":("journal-science-hidden.svg",960,420),
            "baby-crawling-to-walking":("journal-science-movement.svg",960,420),
            "baby-taking-turns-with-voices":("journal-science-turntaking.svg",960,420),
            "baby-looks-to-caregiver":("journal-science-social-cue.svg",960,420),
            "diaper-changing-station":("journal-care-station.svg",640,380),
            "where-is-the-wipe":("journal-comic-wipes-evening.svg",640,380),
            "outing-slippers":("journal-comic-outing-ready.svg",640,380),
            "winter-outing-preparation":("journal-winter-outing.svg",640,380),
        }
        if item["slug"] in assets:
            filename,width,height=assets[item["slug"]]
            image_class="journal-comic-thumb" if item["slug"]=="where-is-the-wipe" else "journal-story-thumb"
            thumbnail=f'<img class="{image_class}" src="{SITE_URL}static/{filename}?v={static_version(filename)}" width="{width}" height="{height}" loading="lazy" decoding="async" alt="">'
        return f'<a class="journal-story" href="{article_url(item)}" data-nav-source="parenting_index"><span class="journal-number">{item["number"]}</span><span><small>{esc(item["kind"])}</small><strong>{esc(item["title"])}</strong><span>{esc(item["lead"])}</span></span>{thumbnail}<span aria-hidden="true">→</span></a>'

    def department(section_id, number, title, subtitle, kind):
        entries="".join(story_link(item) for item in ARTICLES if item["kind"]==kind)
        return f'<section id="{section_id}" class="journal-contents journal-department" aria-labelledby="{section_id}-title"><header class="journal-department-head"><span class="journal-department-number">{number}</span><div><h2 id="{section_id}-title">{esc(title)}</h2><p>{esc(subtitle)}</p></div></header>{entries}</section>'

    body=f'''<div class="journal-magazine">
    <header class="journal-hero journal-cover"><div class="journal-cover-edition"><span>LITTLE BABY JOURNAL</span><span>暮らしの読みもの</span></div><div class="journal-cover-spread"><div class="journal-cover-copy"><p class="journal-cover-eyebrow">知ること、笑うこと、暮らすこと。</p><h1>赤ちゃんと、<span>育つ毎日。</span></h1><p class="journal-cover-lead">小さな手の不思議から、家族の何気ない一日まで。<br>親子の日々に、小さな発見を。</p></div><img class="journal-cover-art" src="{SITE_URL}static/journal-cover-morning.svg?v={static_version('journal-cover-morning.svg')}" width="640" height="520" alt="" fetchpriority="high" decoding="async"></div><div class="journal-cover-footer">科学 ／ 育児あるある ／ お世話 ／ 便利ツール</div></header>
    <nav class="journal-magazine-nav" aria-label="読みものの目次"><a href="#journal-science">科学の不思議</a><a href="#journal-comics">育児あるある</a><a href="#journal-care">お世話の工夫</a><a href="#journal-tools">便利ツール</a></nav>
    {entry()}
    {play_entry()}
    <div class="journal-magazine-daily" id="journal-daily">{daily_discovery()}</div>
    <aside class="journal-seasonal" aria-labelledby="journal-seasonal-title"><img class="journal-seasonal-thumb" src="{SITE_URL}static/journal-winter-outing.svg?v={static_version('journal-winter-outing.svg')}" width="640" height="380" loading="lazy" decoding="async" alt=""><div class="journal-seasonal-copy"><div class="section-kicker">SEASONAL NOTE / WINTER</div><h2 id="journal-seasonal-title">冬のおでかけ支度</h2><p>いつものバッグに、冬のひと工夫。前日の準備から帰宅後の補充まで。</p><a href="{SITE_URL}parenting/winter-outing-preparation/" data-nav-source="journal_seasonal">冬の暮らしを読む →</a></div></aside>
    {department("journal-science","01","赤ちゃんの科学","小さな体と、見ている世界の不思議。","赤ちゃんの科学")}
    {department("journal-comics","02","育児あるある","家族の日常を、ちょっと笑える読みものに。","育児あるある")}
    {department("journal-care","03","お世話の工夫","家族で使える、毎日の暮らしのヒント。","お世話ガイド")}
    <section id="journal-tools" class="journal-contents journal-department journal-tool-department" aria-labelledby="journal-tools-title"><header class="journal-department-head"><span class="journal-department-number">04</span><div><h2 id="journal-tools-title">便利ツール</h2><p>おでかけの準備も、成長の記録も。</p></div></header><div class="journal-tool-grid">{outing_entry()}{age_entry()}</div></section>
    <aside class="journal-policy"><h2>読みものについて</h2><p>科学の記事は根拠を確認し、創作は創作と明記します。医療監修を装わず、健康・発達の診断は行いません。商品比較は別の売り場から利用できます。</p><a href="{SITE_URL}diapers/" data-nav-source="journal_diaper_index" data-category-id="diapers">必要な用品を探す →</a></aside></div>'''
    return shell("赤ちゃんと、育つ毎日。｜育児の読みもの・赤ちゃんの科学","赤ちゃんの科学、育児の準備、日常の創作あるある。買い物以外でも楽しめる子育て読みもの。",body,SITE_URL+"parenting/")

COMIC_WIPES_PANELS = (
    ("morning", "朝、買い物メモ", "緑の服の母親が冷蔵庫の買い物メモに書き込む。"),
    ("noon", "昼、棚の奥で発見", "母親が棚の奥に残っていたおしりふきに気づく。"),
    ("evening", "夕方、バッグにも発見", "家族が外出用バッグにもう一袋のおしりふきを見つけ、買い物メモの項目を消す。"),
)

COMIC_OUTING_PANELS = (
    ("ready", "準備完了", "緑の服と黄土色の服の親がバッグとチェックリストを確認する。"),
    ("door", "いざ玄関へ", "二人がバッグを用意して玄関に向かう。"),
    ("slippers", "忘れていたもの", "足元には室内用スリッパ。横には外出用の靴が置いてある。"),
)

def comic_wipes(item):
    from .render import static_version
    outing=item["slug"]=="outing-slippers"
    spec=COMIC_OUTING_PANELS if outing else COMIC_WIPES_PANELS
    series="outing" if outing else "wipes"
    episode="02" if outing else "01"
    intro="完璧な準備、のはずが。" if outing else "今日も、家のどこかに一袋。"
    panels=[]
    for i,((key,title,alt),(_,caption)) in enumerate(zip(spec,item["sections"],strict=True),1):
        filename=f"journal-comic-{series}-{key}.svg"
        panels.append(f'<figure class="journal-comic-panel" data-comic-panel="{key}"><div class="journal-comic-chapter"><span>0{i}</span><h3>{esc(title)}</h3></div><img src="{SITE_URL}static/{filename}?v={static_version(filename)}" width="640" height="380" alt="{esc(alt)}" {"fetchpriority=high" if i==1 else "loading=lazy"} decoding="async"><figcaption>{esc(caption)}</figcaption></figure>')
    return f'<section class="journal-comic" aria-labelledby="comic-title"><div class="section-kicker">LITTLE BABY COMICS / {episode}</div><h2 id="comic-title">3コマで読む、育児あるある</h2><p class="journal-comic-intro">{intro}</p>{"".join(panels)}<p class="journal-comic-end">おしまい。</p><p class="journal-comic-credit">オリジナル創作・イラスト｜Little Baby Journal</p></section>'

def grasp_illustration():
    from .render import static_version
    filename="journal-science-grasp.svg"
    return f'''<figure class="journal-science-figure"><div class="section-kicker">SCIENCE NOTE / 01</div><h2>反射って、どんな仕組み？</h2><img src="{SITE_URL}static/{filename}?v={static_version(filename)}" width="960" height="420" alt="手のひらへの刺激、神経系の働き、指が曲がる反応を表す3つの概念図。" decoding="async"><ol class="journal-science-steps"><li><strong>刺激</strong><span>手のひらに刺激が加わる。</span></li><li><strong>神経系</strong><span>刺激に対する反応が生じる。</span></li><li><strong>反応</strong><span>指が曲がる。</span></li></ol><figcaption>手掌把握反射を理解するための編集部の模式図。神経経路や手の形を厳密に再現したものではありません。家庭で反射を誘発して調べるための手順ではありません。</figcaption></figure>'''

def science_illustration(slug):
    from .render import static_version
    figures={
        "baby-color-perception": (
            "color", "02", "色の変化を比べてみる",
            "連続的な緑から青の色帯と、緑から別の緑への変化、緑から青への変化の2条件を示す。",
            (("同じ色のまとまり","緑から別の緑への変化。"),("異なる色のまとまり","緑から青への変化。")),
            "研究では2条件の色変化を見た乳児の脳血流反応を比較しました。図の色は説明用の例で、実験刺激・色差・測定値を再現していません。画面の色で発達を判定することはできません。",
        ),
        "baby-visual-illusion": (
            "binding", "03", "色と動きが一つの知覚になるまで",
            "赤と青の丸、左右方向の矢印、それらを対応づけた例を示す。",
            (("色","色の情報を捉える。"),("動き","動く方向の情報を捉える。"),("組み合わせ","色と動きが一つの知覚にまとまる。")),
            "特徴統合の意味を伝える編集部の概念図です。実験映像や錯視の再現ではありません。研究では色と運動方向の誤った組み合わせに関する反応が調べられました。個人の見え方や発達を判定する図ではありません。",
        ),
        "baby-hears-vowel-sounds": (
            "listening", "04", "似ている二つの声は、別の音に聞こえる？",
            "話しかける大人と耳を傾ける赤ちゃん。少し形の違う波線で、似た母音の響きの違いを表したイラスト。",
            (("少し違う響き", "同じ母音でも話し手などで響きが変わる。"), ("まとまりで聞く", "響きが少し違っても、同じ母音に聞こえることがある。")),
            "編集部の概念イラストです。波線は違いを表す記号で、実験の音声や測定結果を再現したものではありません。",
        ),
        "baby-searches-hidden-toys": (
            "hidden", "05", "視線で探す、手を伸ばして探す",
            "左は木の箱の陰に移ったおもちゃがあった場所を見る赤ちゃん。右は座ったまま同じ箱の脇に手を伸ばす赤ちゃん。",
            (("視線", "おもちゃが見えなくなった場所を見る。"), ("手の動き", "見えないおもちゃの方に手を伸ばす。")),
            "日常の二つの反応を区別する編集部のイラストです。研究の装置・刺激や測定値を再現したものではありません。",
        ),
        "baby-crawling-to-walking": (
            "movement", "06", "目の高さと、床に触れるところの違い",
            "左は手と膝をついて平らな床を進む赤ちゃん。右は足で体を支えて立つ子ども。横線で目の高さ、床の丸印で体を支える場所を表しています。どちらも大人がすぐそばにいます。",
            (("手と膝で支える", "目が床に近く、手と膝が床に触れる。"), ("足で支える", "目の位置が高くなり、体を支えるのは足。")),
            "二つの姿勢を比べた編集部の概念図です。試験の坂や測定値、生後の順番を表した図ではありません。",
        ),
        "baby-taking-turns-with-voices": (
            "turntaking", "07", "声が行き来する",
            "向き合う赤ちゃんと大人。下には、赤ちゃんの声、大人の声、また赤ちゃんの声が間を挟んで続く一例が、二段の帯で描かれています。",
            (("交代する声", "赤ちゃん、大人、また赤ちゃんと、声が続く。"), ("声のあいだ", "静かになることも、声が重なることも。")),
            "あるやりとりを模式化した編集部のイラストです。帯の長さは録音、測定値、返事を待つ秒数の目安ではありません。",
        ),
        "baby-looks-to-caregiver": (
            "social-cue", "08", "おもちゃと、大人の顔",
            "同じ部屋に大人と赤ちゃんが座り、少し離れた床に青い布製のくまがいます。赤ちゃんから大人とおもちゃに向かう点線で、視線を移す一例を表しています。",
            (("見慣れないもの", "目の前に初めてのおもちゃがある。"), ("そばの人の反応", "顔や声が、どう関わるかの手がかりになることも。")),
            "家庭の一場面を描いた編集部のイラストです。点線は視線を測った記録や、決まった行動の順序ではありません。",
        ),
    }
    key,number,title,alt,steps,note=figures[slug]
    filename=f"journal-science-{key}.svg"
    items="".join(f'<li><strong>{esc(label)}</strong><span>{esc(detail)}</span></li>' for label,detail in steps)
    return f'<figure class="journal-science-figure"><div class="section-kicker">SCIENCE NOTE / {number}</div><h2>{esc(title)}</h2><img src="{SITE_URL}static/{filename}?v={static_version(filename)}" width="960" height="420" alt="{esc(alt)}" decoding="async"><ol class="journal-science-steps{" journal-science-steps-two" if len(steps)==2 else ""}">{items}</ol><figcaption>{esc(note)}</figcaption></figure>'

def render_parenting_article(item):
    sections=''.join(f'<section><h2>{esc(title)}</h2><p>{esc(text)}</p></section>' for title,text in item["sections"])
    opening = ""
    if item["slug"] in ("where-is-the-wipe","outing-slippers"):
        sections=comic_wipes(item)
    if item["slug"]=="why-babies-grasp":
        opening=grasp_illustration()
    if item["slug"] in ("baby-color-perception","baby-visual-illusion","baby-hears-vowel-sounds","baby-searches-hidden-toys","baby-crawling-to-walking","baby-taking-turns-with-voices","baby-looks-to-caregiver"):
        opening=science_illustration(item["slug"])
    if item["slug"]=="diaper-changing-station":
        name="journal-care-station.svg"
        opening=f'<figure class="journal-seasonal-art"><img src="{SITE_URL}static/{name}?v={static_version(name)}" width="640" height="380" alt="おむつとおしりふきを一か所にまとめた、お世話の準備のイラスト。" decoding="async"></figure>'
    if item["slug"]=="winter-outing-preparation":
        name="journal-winter-outing.svg"
        opening=f'<figure class="journal-seasonal-art"><img src="{SITE_URL}static/{name}?v={static_version(name)}" width="640" height="380" alt="玄関の棚に外出用バッグ、マフラー、手袋、持ち物メモが並ぶ。" decoding="async"><figcaption>家族で確認しやすい置き場所を決めておく、冬の支度のイメージ。</figcaption></figure>'
    source=item["source"]
    extra_references="".join(f'<p><a href="{esc(url)}" rel="noopener noreferrer">{esc(label)}</a></p>' for label,url in item.get("additional_sources", ()))
    checked=esc(item.get("checked", CHECKED))
    references=f'<aside class="journal-source"><h2>参考資料</h2><p><a href="{esc(source[1])}" rel="noopener noreferrer">{esc(source[0])}</a></p>{extra_references}<small>資料確認日：{checked}</small></aside>' if source else ""
    related_pair={"outing-slippers":"winter-outing-preparation","winter-outing-preparation":"outing-slippers"}
    preferred=related_pair.get(item["slug"])
    related_items=sorted((other for other in ARTICLES if other["slug"]!=item["slug"]),key=lambda other:(other["kind"]!=item["kind"],other["slug"]!=preferred))[:3]
    related=''.join(f'<li><a href="{article_url(other)}" data-nav-source="journal_related"><small>{esc(other["kind"])}</small><strong>{esc(other["title"])}</strong><span>{esc(other["lead"])}</span></a></li>' for other in related_items)
    optional_tools=f'<aside class="journal-policy"><h2>必要な枚数を計算する</h2><p>手持ちと使用予定期間から、買い足す量を確認できます。</p><a href="{SITE_URL}diapers/" data-nav-source="journal_care_tools" data-category-id="diapers">おむつの条件別比較・計算へ →</a><a href="{SITE_URL}wipes/#wipes-plan" data-nav-source="journal_care_tools" data-category-id="wipes">おしりふきの買い足し枚数を計算 →</a></aside>' if item["slug"]=="diaper-changing-station" else ""
    if item["slug"]=="winter-outing-preparation":
        from .parenting_tools import outing_entry
        optional_tools=outing_entry()
    from .play_catalog import entry as play_entry
    if item["kind"] in ("赤ちゃんの科学", "育児あるある"):
        optional_tools += play_entry()
    body=f'''<article class="journal-article"><header class="story-heading"><a class="journal-back" href="{SITE_URL}parenting/">子育て読みもの</a><span class="story-kind">{esc(item["kind"])}</span><h1>{esc(item["title"])}</h1><p class="journal-lead">{esc(item["lead"])}</p><p class="journal-byline">ベビー用品比較 編集部 ｜ {item.get("date",CHECKED)}</p></header>{opening}<p>{esc(item["intro"])}</p>{sections}<p class="journal-disclosure">{esc(item["note"])}</p>{references}</article>{optional_tools}<nav class="journal-related" aria-label="関連記事"><h2>ほかの読みもの</h2><ul>{related}</ul></nav>'''
    return shell(item["title"]+"｜赤ちゃんと、育つ毎日。",item["lead"]+" "+item["intro"],body,article_url(item))

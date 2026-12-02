"""Local-only outing preparation checklist. No health or safety assessment."""
from .config import SITE_URL
from .render import esc, shell, static_version

OUTING_URL = SITE_URL + "parenting/outing-checklist/"
GROUPS = (
    ("おむつ替え", (("diapers","今使っているおむつ"),("wipes","おしりふき"),("bags","使用済み用品を持ち帰る袋"),("change-mat","おむつ替え用の敷物"))),
    ("着替え・普段のお世話", (("clothes","着替え"),("cloth","ガーゼ・タオル"),("feeding","普段のお世話に必要な授乳・食事用品"),("season","天候に合わせた服装・持ち物"))),
    ("家族の外出準備", (("wallet","財布・交通手段"),("phone","スマートフォン・連絡手段"),("destination","行き先・移動経路"),("documents","行き先で必要な書類・予約情報"))),
)

def outing_entry():
    return f'<aside class="journal-policy journal-tool-entry"><div class="section-kicker">READY TO GO</div><h2>おでかけ持ち物チェック</h2><p>準備済み・今回は不要を選び、出発前の確認に使えます。</p><a href="{OUTING_URL}" data-nav-source="journal_outing_tool">持ち物をチェックする →</a></aside>'

def render_outing_checklist():
    groups=[]
    for title,items in GROUPS:
        rows=[]
        for key,label in items:
            rows.append(f'<label class="outing-row" for="outing-{key}"><span>{esc(label)}</span><select id="outing-{key}" data-outing-item="{key}" aria-label="{esc(label)}"><option value="todo">未確認</option><option value="ready">準備済み</option><option value="skip">今回は不要</option></select></label>')
        groups.append(f'<fieldset class="outing-group"><legend>{esc(title)}</legend>{"".join(rows)}</fieldset>')
    body=f'''<section class="journal-hero"><a class="journal-back" href="{SITE_URL}parenting/">← 子育て読みもの</a><div class="section-kicker">READY TO GO</div><h1>赤ちゃんとのおでかけ持ち物チェック</h1><p>ご家庭の予定に合わせて、必要なものだけ準備しましょう。</p></section><section class="outing-checklist" data-outing-checklist aria-labelledby="outing-title"><h2 id="outing-title">出発前の持ち物</h2><p>項目は一例です。必要なものを「準備済み」、持参しないものを「今回は不要」に変えてください。行き先・天候・お子さんの状況に合わせて、リストにないものも確認してください。</p><div class="outing-progress"><progress data-outing-progress value="0" max="12" aria-label="確認済み項目"></progress><p data-outing-summary role="status" aria-live="polite">未確認 12項目</p></div>{"".join(groups)}<button type="button" data-outing-reset>すべて未確認に戻す</button><p class="journal-disclosure" data-outing-storage>チェック状態はこのブラウザ内だけに保存します。氏名・月齢・行き先は入力しません。準備の十分性や安全性を保証するリストではありません。</p><noscript><p>JavaScriptが無効の場合は、項目一覧を目視で確認してください。進捗集計・保存は利用できません。</p></noscript></section><script defer src="{SITE_URL}static/outing-checklist.js?v={static_version('outing-checklist.js')}"></script>'''
    return shell("赤ちゃんとのおでかけ持ち物チェック｜育児便利ツール","赤ちゃんとの外出前に、おむつ替え・着替え・普段のお世話・家族の準備をチェック。不要な項目を外し、ブラウザ内に保存できます。",body,OUTING_URL)

AGE_URL = SITE_URL + "parenting/baby-age/"

def age_entry():
    return f'<aside class="journal-policy journal-age-entry"><div class="section-kicker">GROWING DAYS</div><h2>生まれてから、何日？</h2><p>誕生日から日齢・月齢を暦で計算します。入力した日付は保存しません。</p><a href="{AGE_URL}" data-nav-source="journal_age_tool">日齢・月齢を計算する →</a></aside>'

def render_baby_age():
    body=f'''<section class="journal-hero"><a class="journal-back" href="{SITE_URL}parenting/">← 子育て読みもの</a><div class="section-kicker">GROWING DAYS</div><h1>赤ちゃんの日齢・月齢カレンダー</h1><p>生まれた日から、今日までの小さな積み重ね。</p></section><section class="baby-age-tool" data-baby-age aria-labelledby="age-title"><h2 id="age-title">誕生日から計算</h2><div class="age-fields"><label for="age-birth">誕生日<input id="age-birth" data-age-birth type="date" min="1900-01-01" max="9999-12-31" autocomplete="off"></label><label for="age-date">計算する日<input id="age-date" data-age-date type="date" min="1900-01-01" max="9999-12-31" autocomplete="off"></label></div><div class="age-actions"><button type="button" data-age-today>今日に戻す</button><button type="button" data-age-clear>入力を消す</button></div><p data-age-error role="status" aria-live="polite">誕生日を入力してください。</p><dl class="age-results" data-age-result aria-live="polite" hidden><div><dt>生まれてから</dt><dd data-age-value="days"></dd></div><div><dt>月齢（日付の差）</dt><dd data-age-value="months"></dd></div><div><dt>年齢</dt><dd data-age-value="years"></dd></div><div><dt>週齢（日数の換算）</dt><dd data-age-value="weeks"></dd></div></dl><aside class="journal-policy"><h2>計算方法と注意</h2><p>誕生日を0日として日付の差を求めます。月齢は誕生日と同じ日を基準とし、その日がない月は月末を区切りとします。「今日」は端末の現地日付です。修正月齢、法令上の年齢、健診・予防接種の対象判定には使用しないでください。</p><p>入力はページ内だけで計算し、保存・送信しません。成長や発達の評価は行いません。</p></aside><noscript><p>計算にはJavaScriptが必要です。</p></noscript></section><script defer src="{SITE_URL}static/baby-age.js?v={static_version('baby-age.js')}"></script>'''
    return shell("赤ちゃんの日齢・月齢カレンダー｜誕生日から計算","誕生日と計算日から、生まれて何日・何か月・何週かを暦で計算。誕生日は保存・送信しません。",body,AGE_URL)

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

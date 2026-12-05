// Only an explicitly chosen browsing category is stored. Never a date or identity.
(() => {
  const key = 'baby_cost_age_navigation_v1';
  const stages = {'0-2-months':'0〜2か月','3-5-months':'3〜5か月','6-8-months':'6〜8か月','9-11-months':'9〜11か月','1-2-years':'1〜2歳'};
  const valid = value => Object.hasOwn(stages, value);
  const read = () => { try { const value = localStorage.getItem(key); return valid(value) ? value : null; } catch (_) { return null; } };
  const write = value => { try { if (valid(value)) localStorage.setItem(key,value); else localStorage.removeItem(key); return true; } catch (_) { return false; } };
  const boxes = document.querySelectorAll('[data-age-nav]');
  const base = new Map([...document.querySelectorAll('[data-age-return]')].map(link => [link, link.href]));
  const update = message => {
    const saved = read();
    for (const box of boxes) {
      const resume = box.querySelector('[data-age-resume]');
      if (resume) {
        resume.hidden = !saved;
        if (saved) {
          resume.querySelector('[data-age-saved]').textContent = '前回選んだ時期：' + stages[saved];
          const link = resume.querySelector('[data-age-return]');
          link.href = new URL(saved+'/', base.get(link)).href;
        }
      }
      const save = box.querySelector('[data-age-save]');
      if (save) {
        save.hidden = false;
        save.textContent = saved === box.dataset.ageStage ? 'この時期を保存済み' : 'この時期を保存';
        save.disabled = saved === box.dataset.ageStage;
        box.querySelector('[data-age-clear]').hidden = !saved;
      }
      const status = box.querySelector('[data-age-status]');
      if(status) status.textContent = message || (saved ? '保存中：'+stages[saved]+'（この端末のみ）' : '誕生日の入力不要。時期だけを端末内に保存できます。');
    }
  };
  for (const box of boxes) {
    box.addEventListener('click', event => {
      const target = event.target.closest('[data-age-select],[data-age-save],[data-age-clear]');
      if (!target || (target.matches('a') && (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey))) return;
      const value = target.dataset.ageSelect || target.dataset.ageSave;
      const ok = write(value);
      update(ok ? (value ? 'この端末に保存しました。' : '保存を解除しました。') : '端末に保存できませんでした。読みものは引き続き利用できます。');
    });
  }
  window.addEventListener('pageshow', () => update());
  update();
})();

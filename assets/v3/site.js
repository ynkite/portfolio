/* 한 화면 = 한 장. 키보드, 휠, 밀기, 아래 막대의 점으로 넘긴다.
   휴대폰에서는 화면의 칸(.part) 하나가 한 장이 된다. 「스크롤로 보기」 나 눕힌 휴대폰에서는 보통 스크롤 문서. */
(() => {
  const R = document.documentElement, $ = (s, p = document) => p.querySelector(s), $$ = (s, p = document) => [...p.querySelectorAll(s)];
  const deck = $('.deck'); if (!deck) return;
  const track = $('.track'), scrs = $$('.scr', track), steps = $$('.steps a'), cnt = $('.cnt'), live = $('.live');
  const pv = $('.pv'), nx = $('.nx'), tg = $('.viewtoggle');
  const mqPhone = matchMedia('(max-aspect-ratio:1/1) and (max-width:600px)'), mqShort = matchMedia('(max-height:480px) and (orientation:landscape)');
  const B = document.body.dataset;
  let units = scrs, i = 0, paged = false;
  const store = { get v() { try { return localStorage.getItem('view') } catch { return null } }, set v(x) { try { x ? localStorage.setItem('view', x) : localStorage.removeItem('view') } catch {} } };

  function setup(first) {
    const keep = units[i] ? units[i].closest('.scr') : scrs[0];
    paged = !(mqShort.matches || store.v === 'flow');
    R.classList.toggle('paged', paged);
    units = paged && mqPhone.matches ? scrs.flatMap(s => { const p = $$(':scope>.part', s); return p.length ? p : [s] }) : scrs;
    if (tg) { tg.textContent = paged ? '스크롤로 보기' : '한 장씩 보기'; tg.hidden = mqShort.matches }
    $$('.scr,.part', track).forEach(e => e.inert = false);
    let n = units.findIndex(u => u === keep || u.closest('.scr') === keep);
    if (first) {
      const h = decodeURIComponent(location.hash.slice(1));
      if (h === 'last') n = units.length - 1;
      else if (h) { const t = document.getElementById(h); if (t) n = Math.max(0, units.findIndex(u => u === t || u.closest('.scr') === t)) }
    }
    if (paged) { fitAll(); go(Math.max(0, n), true) } else { pickAll(); $$('.dg,.go-bars,.st').forEach(d => d.classList.add('go')); if (first && location.hash) $(location.hash)?.scrollIntoView() }
  }

  /* 넘치는 장만 5%씩 줄임(0.75 까지). 검사 스크립트가 data-z 를 읽는다 */
  function fit(u) {
    u.style.removeProperty('--z'); delete u.dataset.z;
    for (let z = 0.95; (u.scrollHeight > u.clientHeight + 1 || u.scrollWidth > u.clientWidth + 1) && z >= 0.749; z -= 0.05) { u.style.setProperty('--z', z.toFixed(2)); u.dataset.z = z.toFixed(2) }
  }
  /* 도식은 가로판과 세로판이 같이 들어 있다. 그 칸에서 글자가 더 크게 나오는 쪽을 고른다 */
  function pick(f) {
    const fb = $('.fb', f), h = $('.dg-h', f), v = $('.dg-v', f); if (!fb || !h || !v) return;
    const b = fb.getBoundingClientRect(); if (!b.width) return;
    const cap = parseFloat(getComputedStyle(R).fontSize) * (paged ? .145 : .1);
    const sc = s => { const vb = s.viewBox.baseVal; return Math.min(b.width / vb.width, paged ? b.height / vb.height : 9, cap) };
    const useV = sc(v) * .93 > sc(h) * 1.04;
    f.classList.toggle('use-v', useV); f.classList.toggle('use-h', !useV);
  }
  const pickAll = () => $$('.dgw').forEach(pick);
  const fitAll = () => { pickAll(); paged && units.forEach(fit) };

  function go(n, now) {
    if (!paged) return;
    if (n < 0) { if (B.prev) location.href = B.prev + '#last'; return }
    if (n >= units.length) { if (B.next) location.href = B.next; return }
    i = n;
    track.classList.toggle('now', !!now);
    track.style.setProperty('--i', i);
    if (now) requestAnimationFrame(() => requestAnimationFrame(() => track.classList.remove('now')));
    const u = units[i], s = u.closest('.scr'), si = scrs.indexOf(s);
    units.forEach((x, k) => x.inert = k !== i);
    $$('.dg,.go-bars,.st', u).forEach(d => d.classList.add('go'));
    [u, units[i + 1]].forEach(x => x && $$('img[loading=lazy]', x).forEach(m => m.loading = 'eager'));
    $$('video', track).forEach(v => v.pause());
    steps.forEach((a, k) => { k === si ? a.setAttribute('aria-current', 'step') : a.removeAttribute('aria-current'); a.parentNode.classList.toggle('done', k < si) });
    const name = s.dataset.name || '';
    if (cnt) { cnt.hidden = units.length < 2; cnt.innerHTML = `<span class="nm">${name}</span><b>${(units === scrs ? si : i) + 1}</b> / ${units.length}` }
    if (live) live.textContent = `${name}, ${scrs.length}장 가운데 ${si + 1}번째`;
    if (pv) pv.disabled = i === 0 && !B.prev;
    if (nx) { const last = i === units.length - 1; nx.disabled = last && !B.next; nx.classList.toggle('go', last && !!B.next); nx.querySelector('span').textContent = last && B.next ? (B.nextName || '다음') : ''; nx.setAttribute('aria-label', last && B.next ? `다음: ${B.nextName}` : '다음 화면') }
    history.replaceState(null, '', si ? '#' + s.id : location.pathname + location.search);
  }
  const step = d => go(i + d);

  /* 키보드 */
  addEventListener('keydown', e => {
    if (!paged || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    const t = e.target, k = e.key;
    if (t.closest('input,textarea,select,video,[contenteditable]')) return;
    if ((k === ' ' || k === 'Enter') && t.closest('a,button,summary')) return;
    const d = { ArrowDown: 1, ArrowRight: 1, PageDown: 1, ' ': e.shiftKey ? -1 : 1, ArrowUp: -1, ArrowLeft: -1, PageUp: -1 }[k];
    if (d) { e.preventDefault(); step(d) }
    else if (k === 'Home') { e.preventDefault(); go(0) }
    else if (k === 'End') { e.preventDefault(); go(units.length - 1) }
  });

  /* 휠: 한 번 굴리면 한 장. 트랙패드 관성(값이 줄어드는 연속 이벤트)은 새 손짓으로 치지 않는다 */
  let lock = 0, lastT = 0, lastA = 0;
  addEventListener('wheel', e => {
    if (!paged || e.ctrlKey) return;
    e.preventDefault();
    const d = Math.abs(e.deltaY) >= Math.abs(e.deltaX) ? e.deltaY : e.deltaX, a = Math.abs(d), t = e.timeStamp;
    const fresh = t - lastT > 150 || a > lastA + 2 || (a >= lastA && a >= 50);
    lastT = t; lastA = a;
    if (t < lock || a < 3 || !fresh) return;
    lock = t + 620; step(d > 0 ? 1 : -1);
  }, { passive: false });

  /* 밀기: 위로나 왼쪽으로 밀면 다음 장 */
  let tx = 0, ty = 0, on = false;
  let strip = false;   /* 옆으로 미는 띠(휴대폰 캡처 셋) 안에서 시작한 손짓은 좌우로 장을 넘기지 않는다 */
  deck.addEventListener('touchstart', e => { on = e.touches.length === 1; tx = e.touches[0].clientX; ty = e.touches[0].clientY; const r = e.target.closest('.row.ph3'); strip = !!r && getComputedStyle(r).overflowX === 'auto' && r.scrollWidth > r.clientWidth + 1 }, { passive: true });
  deck.addEventListener('touchend', e => {
    if (!paged || !on) return; on = false;
    const dx = e.changedTouches[0].clientX - tx, dy = e.changedTouches[0].clientY - ty, ax = Math.abs(dx), ay = Math.abs(dy);
    if (Math.max(ax, ay) < 45 || (window.visualViewport && visualViewport.scale > 1.01)) return;
    if (ay > ax * 1.2) step(dy < 0 ? 1 : -1); else if (ax > ay * 1.2 && !strip) step(dx < 0 ? 1 : -1);
  }, { passive: true });

  steps.forEach((a, k) => a.addEventListener('click', e => { if (!paged) return; e.preventDefault(); go(units.findIndex(u => u.closest('.scr') === scrs[k])) }));
  pv?.addEventListener('click', () => step(-1));
  nx?.addEventListener('click', () => step(1));
  tg?.addEventListener('click', () => { store.v = paged ? 'flow' : ''; setup(); if (!paged) units[i]?.closest('.scr').scrollIntoView() });

  /* 고르기: 작은 그림 줄, 단계 단추 */
  $$('[data-sw]').forEach(sw => {
    const bs = $$('[data-sw-b]', sw), ps = $$('[data-sw-p]', sw);
    const sel = n => { bs.forEach((b, k) => b.setAttribute('aria-pressed', k === n)); ps.forEach((p, k) => p.hidden = k !== n); $$('img[loading=lazy]', ps[n]).forEach(m => m.loading = 'eager'); $$('video', sw).forEach(v => v.pause()); if (ps[n].matches('.dgw')) pick(ps[n]); const u = sw.closest('.part,.scr'); if (paged && u) fit(units.includes(u) ? u : u.closest('.scr')) };
    bs.forEach((b, k) => b.addEventListener('click', () => sel(k)));
    sel(0);
  });

  /* 영상: 처음에는 재생 단추만 보이고, 누르면 조작 막대와 함께 재생한다. JS 가 없으면 조작 막대가 처음부터 보인다 */
  $$('.wf > video[controls]').forEach(v => { v.removeAttribute('controls'); const b = document.createElement('button'); b.type = 'button'; b.className = 'play'; b.setAttribute('aria-label', '영상 재생');
    b.addEventListener('click', () => { v.controls = true; b.remove(); v.play() }); v.after(b) });

  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => setup(), 120) });
  addEventListener('load', fitAll);
  document.fonts?.ready.then(fitAll);
  setup(true);
  window.deck = { go, get n() { return units.length }, get i() { return i }, get units() { return units } };   /* 검사 스크립트용 */
})();

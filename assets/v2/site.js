// 탭 두 곳(TripLinker 단계, Agent Office 기능). JS 가 없으면 모든 화면이 차례로 보인다.
document.querySelectorAll('[data-tabs]').forEach(function (box) {
  var tabs = Array.prototype.slice.call(box.querySelectorAll('[role="tab"]'));
  function pick(t, focus) {
    tabs.forEach(function (o) {
      var on = o === t;
      o.setAttribute('aria-selected', on);
      o.tabIndex = on ? 0 : -1;
      document.getElementById(o.getAttribute('aria-controls')).hidden = !on;
    });
    if (focus) t.focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { pick(t); });
    t.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
      if (!d) return;
      e.preventDefault();
      pick(tabs[(i + d + tabs.length) % tabs.length], true);
    });
  });
  pick(tabs[0]);
});

// 수상과 자격증: 펼침 글자 바꾸기
var cr = document.getElementById('credits-box');
if (cr) cr.addEventListener('toggle', function () {
  cr.querySelector('.open').textContent = cr.open ? '접기' : '펼치기';
});

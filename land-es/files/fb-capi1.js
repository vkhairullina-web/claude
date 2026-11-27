(function () {
  const currentScript = document.currentScript;
  const PIXEL_ID = currentScript?.dataset.pixelId || 'XXXXXXXXXXXXXXX';
  const FORM_SELECTOR = '.my-form-class';

  // ════════════════════════════════════════════════════════════════
  // ЗАМЕР ВРЕМЕНИ НА ЛЕНДИНГЕ (суммарно через перезагрузки/заходы)
  //
  // Накопленные секунды храним в localStorage, привязанные к clickid.
  // Каждый заход добавляет своё активное время (без учёта фона) к итогу.
  // Перезагрузил страницу / ушёл и вернулся — время продолжает копиться.
  // ════════════════════════════════════════════════════════════════

  function lsGet(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function lsSet(key, val) { try { localStorage.setItem(key, val); } catch (e) {} }

  // ── ключ накопителя: привязка к clickid из URL (переживает F5) ──
  function getTimeKey() {
    let id = '';
    try {
      const p = new URL(location.href).searchParams;
      id = p.get('subid') || p.get('clickid') || p.get('sid5') || p.get('fbclid') || '';
    } catch (e) {}
    // отсекаем нерасшитый макрос: {{subid}}, {clickid} и т.п.
    if (id && (id.indexOf('{') !== -1 || id.indexOf('}') !== -1)) {
      id = '';
    }
    // валидный clickid -> копим через перезагрузки;
    // нет id -> разовый уникальный ключ, чтобы НЕ смешивать чужие времена
    // в один общий счётчик (такой заход считает только текущую загрузку)
    return 'tos_' + (id || 'noid_' + Math.random().toString(36).slice(2, 10));
  }

  const __timeKey = getTimeKey();
  const __scrollKey = __timeKey + '_sd'; // ключ для глубины скролла (тот же clickid)

  // уже накоплено в предыдущих заходах (мс)
  let __savedMs = 0;
  (function () {
    const raw = lsGet(__timeKey);
    const n = raw ? parseInt(raw, 10) : 0;
    if (!isNaN(n) && n > 0) __savedMs = n;
  })();

  // ── Максимальная глубина скролла (0..100), копится через заходы ──
  // Возврат вверх НЕ уменьшает максимум: храним только самую дальнюю точку.
  let __maxScroll = 0;
  (function () {
    const raw = lsGet(__scrollKey);
    const n = raw ? parseInt(raw, 10) : 0;
    if (!isNaN(n) && n > 0) __maxScroll = Math.min(n, 100);
  })();

  function updateScroll() {
    const doc = document.documentElement;
    const scrollable = doc.scrollHeight - doc.clientHeight;
    let pct;
    if (scrollable <= 0) {
      pct = 100; // страница короче экрана — считаем просмотренной полностью
    } else {
      const y = window.scrollY || doc.scrollTop || 0;
      pct = Math.round(y / scrollable * 100);
    }
    if (pct > __maxScroll) {
      __maxScroll = Math.min(pct, 100);
      lsSet(__scrollKey, String(__maxScroll)); // сразу сохраняем новый максимум
    }
  }

  window.addEventListener('scroll', updateScroll, { passive: true });
  window.addEventListener('resize', updateScroll, { passive: true });
  // первичный замер (вдруг страница короткая или открыта не сверху)
  updateScroll();

  function getScrollDepth() {
    updateScroll();
    return __maxScroll;
  }

  // ── Покрытие: сколько % страницы реально побывало в вьюпорте ──
  // Делим страницу на 10 корзин по 10%. Отмечаем те, что попали в окно
  // просмотра. Перепрыгнул якорем к форме -> средние корзины пустые ->
  // покрытие низкое, хотя max-глубина высокая. Копится через заходы.
  const __coverKey = __timeKey + '_cov';
  let __seen = 0; // битовая маска 10 корзин (бит i = корзина i просмотрена)
  (function () {
    const raw = lsGet(__coverKey);
    const n = raw ? parseInt(raw, 10) : 0;
    if (!isNaN(n) && n > 0) __seen = n;
  })();

  function updateCoverage() {
    const doc = document.documentElement;
    const full = doc.scrollHeight;
    if (full <= 0) return;
    const top = window.scrollY || doc.scrollTop || 0;
    const bottom = top + doc.clientHeight;
    // какие 10%-корзины пересекаются с видимым окном [top, bottom]
    const first = Math.floor(top / full * 10);
    const last = Math.floor((bottom - 1) / full * 10);
    let changed = false;
    for (let i = Math.max(0, first); i <= Math.min(9, last); i++) {
      const bit = 1 << i;
      if ((__seen & bit) === 0) { __seen |= bit; changed = true; }
    }
    if (changed) lsSet(__coverKey, String(__seen));
  }

  window.addEventListener('scroll', updateCoverage, { passive: true });
  window.addEventListener('resize', updateCoverage, { passive: true });
  updateCoverage();

  // считаем отмеченные корзины -> % покрытия (0..100, шаг 10)
  function getCoverage() {
    updateCoverage();
    let count = 0;
    for (let i = 0; i < 10; i++) if (__seen & (1 << i)) count++;
    return count * 10;
  }

  // активное время ТЕКУЩЕГО захода
  const __startTs = Date.now();
  let __hiddenMs = 0;     // сколько вкладка была в фоне за этот заход
  let __hiddenFrom = 0;

  document.addEventListener('visibilitychange', function () {
    if (document.hidden) {
      __hiddenFrom = Date.now();
      persist(); // сохраняем при уходе в фон
    } else if (__hiddenFrom) {
      __hiddenMs += Date.now() - __hiddenFrom;
      __hiddenFrom = 0;
    }
  });

  // активные мс текущего захода
  function currentActiveMs() {
    let hidden = __hiddenMs;
    if (document.hidden && __hiddenFrom) hidden += Date.now() - __hiddenFrom;
    return Math.max(0, Date.now() - __startTs - hidden);
  }

  // суммарные мс = накопленное ранее + активное сейчас
  function totalMs() { return __savedMs + currentActiveMs(); }

  // секунды для отправки в форму
  function getLeadTimeSec() { return Math.round(totalMs() / 1000); }

  // запись итога в localStorage
  function persist() { lsSet(__timeKey, String(totalMs())); }

  // периодически сохраняем (чтобы при resets/закрытии итог не терялся)
  setInterval(persist, 3000);
  // сохраняем перед закрытием/перезагрузкой вкладки
  window.addEventListener('pagehide', persist);
  window.addEventListener('beforeunload', persist);

  // ════════════════════════════════════════════════════════════════

  (function(f,b,e,v,n,t,s){
    if (f.fbq) return;
    n = f.fbq = function(){ n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
    if (!f._fbq) f._fbq = n;
    n.push = n;
    n.loaded = !0;
    n.version = '2.0';
    n.queue = [];
    t = b.createElement(e);
    t.async = !0;
    t.src = v;
    s = b.getElementsByTagName(e)[0];
    s.parentNode.insertBefore(t, s);
  })(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');

  if (typeof fbq === 'function') {
    fbq('init', PIXEL_ID);
    fbq('track', 'PageView');
  }

  function genEventId() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
      const r = Math.random() * 16 | 0;
      const v = c === 'x' ? r : ((r & 0x3) | 0x8);
      return v.toString(16);
    });
  }

  function getCookie(name) {
    const m = document.cookie.match(
      new RegExp('(?:^|; )' + name.replace(/([.$?*|{}()[\]\\/+^])/g, '\\$1') + '=([^;]*)')
    );
    return m ? decodeURIComponent(m[1]) : '';
  }

  function setCookie(name, value, days) {
    try {
      const maxAge = days * 24 * 60 * 60;
      document.cookie =
        name + '=' + encodeURIComponent(value) +
        '; path=/' +
        '; max-age=' + maxAge +
        '; SameSite=Lax';
    } catch (e) {}
  }

  function getParam(name) {
    try {
      return new URL(window.location.href).searchParams.get(name) || '';
    } catch (e) {
      return '';
    }
  }

  function genFbp() {
    const ts = Math.floor(Date.now() / 1000);
    const rnd = Math.floor(Math.random() * 10000000000);
    return 'fb.1.' + ts + '.' + rnd;
  }

  function getOrCreateFbp() {
    let fbp = getCookie('_fbp');
    if (fbp) return fbp;

    fbp = genFbp();
    setCookie('_fbp', fbp, 90);
    return fbp;
  }

  function genFbcFromFbclid(fbclid) {
    if (!fbclid) return '';
    const ts = Date.now();  // миллисекунды, как стандарт FB Pixel
    return 'fb.1.' + ts + '.' + fbclid;
  }

  function getOrCreateFbclid() {
    const fromUrl = getParam('fbclid');

    if (fromUrl) {
      setCookie('_fbclid', fromUrl, 90);
      return fromUrl;
    }

    return getCookie('_fbclid') || '';
  }

  function getOrCreateFbc() {
    const fromCookie = getCookie('_fbc');
    if (fromCookie) return fromCookie;

    const fbclid = getOrCreateFbclid();
    if (!fbclid || fbclid.indexOf('{{') !== -1 || fbclid.indexOf('}') !== -1) {
      return '';
    }

    const fbc = genFbcFromFbclid(fbclid);
    setCookie('_fbc', fbc, 90);
    return fbc;
  }

  function getEventId() {
    return genEventId();
  }

  function ensureHidden(form, name, value) {
    if (!form) return null;

    let input = form.querySelector('input[name="' + name + '"]');
    if (!input) {
      input = document.createElement('input');
      input.type = 'hidden';
      input.name = name;
      form.appendChild(input);
    }

    input.value = value || '';
    return input;
  }

  function removeHiddenIfEmpty(form, name, value) {
    const input = form.querySelector('input[name="' + name + '"]');

    if (value) {
      ensureHidden(form, name, value);
      return;
    }

    if (input) {
      input.remove();
    }
  }

  function applyTrackingToForm(form, forceNewEventId) {
    if (!form || !form.matches(FORM_SELECTOR)) return;

    const eid = forceNewEventId ? getEventId() : (form.querySelector('input[name="event_id"]')?.value || getEventId());
    const fbp = getOrCreateFbp();
    const fbclid = getOrCreateFbclid();
    const fbc = getOrCreateFbc();
    const pageUrl = location.href;
    const ua = navigator.userAgent;

    ensureHidden(form, 'event_id', eid);
    ensureHidden(form, 'fbp', fbp);
    ensureHidden(form, 'event_source_url', pageUrl);
    ensureHidden(form, 'ua', ua);
    // суммарное время на ленде (строкой, чтобы "0" не стало пустым)
    ensureHidden(form, 'time_on_site', String(getLeadTimeSec()));
    // максимальная глубина скролла 0..100
    ensureHidden(form, 'scroll_depth', String(getScrollDepth()));
    // покрытие: % страницы, реально побывавший в вьюпорте 0..100
    ensureHidden(form, 'scroll_coverage', String(getCoverage()));

    removeHiddenIfEmpty(form, 'fbclid', fbclid);
    removeHiddenIfEmpty(form, 'fbc', fbc);
  }

  function applyToAllForms() {
    document.querySelectorAll(FORM_SELECTOR).forEach(function (form) {
      applyTrackingToForm(form, false);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', applyToAllForms);
  } else {
    applyToAllForms();
  }

  const obs = new MutationObserver(function () {
    applyToAllForms();
  });

  obs.observe(document.documentElement, { childList: true, subtree: true });

  // запись времени в момент отправки формы
  document.addEventListener('submit', function (e) {
    const form = e.target;
    if (!form || !form.matches(FORM_SELECTOR)) return;
    persist();
    applyTrackingToForm(form, true);
  }, true);

  // подстраховка: фиксируем время прямо при нажатии кнопки (capture-фаза,
  // срабатывает до submit-обработчика и до программного form.submit())
  function stampTimeFromButton(e) {
    const target = e.target;
    if (!target || !target.closest) return;
    const btn = target.closest('.my-form-class button[type="submit"], .my-form-class .button-submit');
    if (!btn) return;
    const form = btn.closest('form');
    if (form && form.matches(FORM_SELECTOR)) {
      persist();
      ensureHidden(form, 'time_on_site', String(getLeadTimeSec()));
      ensureHidden(form, 'scroll_depth', String(getScrollDepth()));
      ensureHidden(form, 'scroll_coverage', String(getCoverage()));
    }
  }
  document.addEventListener('mousedown', stampTimeFromButton, true);
  document.addEventListener('touchstart', stampTimeFromButton, true);
})();
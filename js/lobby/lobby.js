/* Lobby: Play-menu style quick rows, underline category tabs, search, compact video rows.
   Each video row opens its remastered mode (data/modes/<id>.js, listed in CM_DATA.modeIndex) or, until one
   exists, the ported legacy mode for that video. */
(function () {
  'use strict';
  var CM = window.CM, U = CM.util, $ = U.$;
  var CAT_ORDER = ['Horror Chess', 'Variants & Games', 'Variant Bots', 'Challenges & Odds', 'Powerups & Rule Twists', 'Drawback Chess', 'Dice Chess', 'Other Videos'];
  var L = CM.lobby = { tab: 'all', list: [], byId: {}, sort: 'new', kind: '' };
  /* pol-ui: placeholder art per category (thumbnail loading / blocked): a hue for the card and a piece glyph */
  /* lobby 3D: tag tabs filter on modeIndex tags (tools/build-data.mjs) instead of the video category, so a mode keeps
     its own category tab and also shows under the tag; [tab id, insert after this category] */
  /* cfb-lobby (critic 2026-11-27: 31 tabs from two overlapping lists): the tab strip is ONE list of <= 8 groups, each a
     set of video categories; an unknown category falls into Other. The finer video types (Horror, Dice, Odds, 4-Player
     ... and the 3D tag) moved into the Type picker beside Sort, which filters inside the current tab. */
  var GROUPS = [['Horror', ['Horror Chess']], ['Variants', ['Variants & Games']], ['Bots', ['Variant Bots']],
    ['Challenges', ['Challenges & Odds']], ['Rule Twists', ['Powerups & Rule Twists', 'Drawback Chess', 'Dice Chess']], ['Other', ['Other Videos']]];
  var TAG_KINDS = ['3D'];   /* modeIndex tags offered in the Type picker */
  L.groups = GROUPS;
  var CAT_HUE = { 'Horror Chess': 0, 'Variants & Games': 95, 'Variant Bots': 200, 'Challenges & Odds': 30, 'Powerups & Rule Twists': 270, 'Drawback Chess': 330, 'Dice Chess': 50, 'Other Videos': 160 };
  L.catHue = CAT_HUE;   /* loader-v3: the mode loading screen uses the same category hue as the tapped thumbnail */
  var PAWN = '<svg class="vrow__ph pawnspin" viewBox="0 0 45 45" aria-hidden="true"><path d="M22.5 9a4 4 0 0 0-3.22 6.38 6.48 6.48 0 0 0-.87 10.65C15.41 27.09 11 31.58 11 39.5h23c0-7.92-4.41-12.41-7.41-13.47a6.46 6.46 0 0 0-.87-10.65A4 4 0 0 0 22.5 9z"/></svg>';

  function fmtDur(s) { if (!s) return ''; var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = String(s % 60).padStart(2, '0'); return h ? h + ':' + String(m).padStart(2, '0') + ':' + x : m + ':' + x; }
  function fmtViews(n) { var f = function (x, u) { return (x >= 10 ? Math.floor(x) : Math.floor(x * 10) / 10) + u; }; return n >= 1e6 ? f(n / 1e6, 'M') : n >= 1e3 ? f(n / 1e3, 'K') : String(n || 0); }

  /* ---------- s5-ui: animated thumbnails (owner 3:17 PM "more stimulating") ----------
     Mouse hover or keyboard focus on a mode card plays its video: YouTube's own storyboard stills (mq1, mq2 = frames
     from the video; mq3 is usually the end screen, skipped) crossfade over the card art every 900 ms, the art pushing
     in slightly. One card at a time, created on demand and removed on leave. Touch never triggers it (no hover on a
     phone; a tap opens the mode). Off with reduced motion. App-only site modes have no video and keep their art. */
  L.thAnim = (function () {
    var cur = null, timer = 0;
    function calm() { return document.documentElement.classList.contains('reduce-motion') || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); }
    function stop() {
      if (!cur) return; clearInterval(timer); var a = cur.querySelector('.th-anim'); if (a) a.remove(); cur.classList.remove('is-anim'); cur = null;
    }
    function start(card) {
      if (cur === card) return; stop(); if (calm()) return;
      var o = card.matches('[data-open]') ? card : card.querySelector('[data-open]'), id = o && o.dataset.open, v = id && L.byId[id];
      if (!v || v.site || /^icm-/.test(id)) return;
      var th = card.querySelector('.mcard__th, .hero__media, .rnd__th'); if (!th) return;
      var box = document.createElement('span'); box.className = 'th-anim'; box.setAttribute('aria-hidden', 'true');
      box.innerHTML = ['mq1', 'mq2'].map(function (n) { return '<img alt="" decoding="async" src="https://i.ytimg.com/vi/' + encodeURIComponent(id) + '/' + n + '.jpg">'; }).join('');
      U.qsa('img', box).forEach(function (im) { im.addEventListener('load', function () { im.classList.add('is-ok'); }); });
      th.appendChild(box); cur = card; card.classList.add('is-anim');
      var k = -1, ims = U.qsa('img', box);
      var step = function () { k = (k + 1) % (ims.length + 1); ims.forEach(function (im, i) { im.classList.toggle('is-on', i === k); }); };
      timer = setInterval(step, 900); setTimeout(step, 250);
    }
    function bind(root) {
      var sel = '.mcard, .hero__card, .rnd__pick';
      root.addEventListener('pointerover', function (e) { if (e.pointerType !== 'mouse') return; var c = e.target.closest(sel); if (c) start(c); else stop(); });
      root.addEventListener('pointerleave', stop);
      root.addEventListener('focusin', function (e) { var c = e.target.closest(sel); if (c && e.target.matches(':focus-visible')) start(c); else stop(); });
      root.addEventListener('focusout', function (e) { if (cur && !cur.contains(e.relatedTarget)) stop(); });
      root.addEventListener('click', stop);
    }
    return { bind: bind, stop: stop };
  })();

  L.init = function () {
    var vids = (CM.DATA.videos || []), idx = CM.DATA.modeIndex || {}, leg = CM.DATA.legacyNames || {}, kinds = CM.DATA.videoKinds || {};
    /* pol-perf: the legacy library is lazy-loaded (CM.app.ensure('legacy') -> L.attachLegacy); until then each row
       carries its legacy mode name from data/legacy_index.js (generated by tools/build-data.mjs) */
    L.list = vids.map(function (v) {
      var m = idx[v.id], ln = Object.prototype.hasOwnProperty.call(leg, v.id) ? leg[v.id] : null;
      var o = { id: v.id, title: U.cleanTitle(v.title), rawTitle: v.title, cat: v.category, date: v.date || '', views: v.views || 0, dur: v.dur || 0,
        remastered: !!m, mode: m ? (m.name || m.title) : ln || 'Chess', legacy: null, hasLegacy: ln != null, frame: m && m.frame,
        kind: kinds[v.id] || '', tags: (m && m.tags) || [], thumb: (m && m.thumb) || '' };  /* fin-ui: mode card image (build-data: assets/modes/<id>/thumb.jpg) */  /* pol-ui: short category badge (tools/mode-kind.mjs via build-data) */
      o.s = U.norm(v.title + ' ' + o.mode + ' ' + v.category + ' ' + o.kind + ' ' + o.tags.join(' '));
      L.byId[v.id] = o; return o;
    });
    /* app-only modes from iwantcheckmate.com that have no video yet (modeIndex .site): listed with a local thumbnail */
    Object.keys(idx).forEach(function (id) {
      var m = idx[id]; if (!m.site || L.byId[id]) return;
      var o = { id: id, title: U.cleanTitle(m.title || m.name), rawTitle: m.title || m.name, cat: m.category || 'Other Videos', date: '', views: 0, dur: 0,
        remastered: true, mode: m.name || m.title, legacy: null, hasLegacy: false, frame: m.frame, kind: kinds[id] || '', tags: m.tags || [], thumb: m.thumb || '', site: true };
      o.s = U.norm(o.rawTitle + ' ' + o.mode + ' ' + o.cat + ' ' + o.kind + ' iwantcheckmate.com');
      L.byId[id] = o; L.list.push(o);
    });
    /* cm_pol (critic: two "Can I SURVIVE Atomic Chess?" rows, nothing to tell them apart): where two different videos
       carry the same list title or the same card name, each gets a quiet subtitle (year, else month + year, else date) */
    (function () {
      function mark(key, field) {
        var g = {}; L.list.forEach(function (o) { var k = U.norm(key(o)); (g[k] = g[k] || []).push(o); });
        Object.keys(g).forEach(function (k) {
          var a = g[k]; if (a.length < 2) return;
          [4, 7, 10].some(function (n) {
            var seen = {}, uniq = a.every(function (o) { var d = (o.date || '').slice(0, n); if (!d || seen[d]) return false; seen[d] = 1; return true; });
            if (uniq || n === 10) a.forEach(function (o) { o[field] = o.date ? (n === 4 ? o.date.slice(0, 4) : n === 7 ? MON[+o.date.slice(5, 7) - 1] + ' ' + o.date.slice(0, 4) : o.date) : (o.kind || ''); });
            return uniq;
          });
        });
      }
      mark(function (o) { return o.title; }, 'dupT');
      mark(function (o) { var m = (CM.DATA.modeIndex || {})[o.id] || {}; return U.cleanTitle(m.name || o.mode || o.title); }, 'dupN');
    })();
    L.cats = CAT_ORDER.filter(function (c) { return L.list.some(function (v) { return v.cat === c; }); })
      .concat(Array.from(new Set(L.list.map(function (v) { return v.cat; }))).filter(function (c) { return CAT_ORDER.indexOf(c) < 0; }));
    L.list.forEach(function (v) { v.grp = groupOf(v.cat); });
    L.tabs = GROUPS.map(function (g) { return g[0]; }).filter(function (g) { return L.list.some(function (v) { return v.grp === g; }); });
    if ($('lobby')) L.thAnim.bind($('lobby'));
    L.renderTabs(); L.renderNewVid(); L.renderHero(); L.renderQuick(); L.renderRandom(); L.render();
    if (wide && wide.addEventListener) wide.addEventListener('change', function () { L.render(); });
    L.sort = CM.store.get('lobbySort', 'new'); if (['new', 'views', 'az'].indexOf(L.sort) < 0) L.sort = 'new';
    var ksel = $('kind'); if (ksel) ksel.addEventListener('change', function () { L.setKindOnly(ksel.value); });
    var sel = $('sort'); if (sel) { sel.value = L.sort; sel.addEventListener('change', function () { L.sort = sel.value; CM.store.set('lobbySort', L.sort); L.render(); }); }
    $('q').addEventListener('input', function () { cancelAnimationFrame(L._qT); L._qT = requestAnimationFrame(L.render); });
    /* pol-ui: clear button, Escape clears, "/" focuses the search (desktop) */
    function clearQ() { $('q').value = ''; L.render(); $('q').focus({ preventScroll: true }); }
    if ($('q-clear')) $('q-clear').addEventListener('click', function (e) { e.preventDefault(); clearQ(); });
    if ($('empty-clear')) $('empty-clear').addEventListener('click', function () { if (L.kind) L.setKindOnly(''); clearQ(); });
    $('q').addEventListener('keydown', function (e) { if (e.key === 'Escape' && $('q').value) { e.preventDefault(); clearQ(); } });
    document.addEventListener('keydown', function (e) {
      if (e.key !== '/' || CM.app.view !== 'lobby' || e.ctrlKey || e.metaKey || e.altKey) return;
      var t = e.target; if (t && (t.tagName === 'INPUT' || t.tagName === 'SELECT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
      e.preventDefault(); $('q').focus();
    });
    $('tabs').addEventListener('click', function (e) { var b = e.target.closest('[data-tab]'); if (b) L.setTab(b.dataset.tab); });
    /* pol-ui2: tabs follow the ARIA tablist pattern: one tab stop, arrow keys / Home / End move between categories */
    $('tabs').addEventListener('keydown', function (e) {
      var bs = U.qsa('[data-tab]', $('tabs')), i = bs.indexOf(document.activeElement), j = -1;
      if (i < 0) return;
      if (e.key === 'ArrowRight') j = (i + 1) % bs.length; else if (e.key === 'ArrowLeft') j = (i - 1 + bs.length) % bs.length;
      else if (e.key === 'Home') j = 0; else if (e.key === 'End') j = bs.length - 1;
      if (j < 0) return; e.preventDefault(); L.setTab(bs[j].dataset.tab); bs[j].focus();
    });
    $('lobby').addEventListener('click', function (e) {
      var more = e.target.closest('[data-more]'); if (more) { L.setTab(more.dataset.more); window.scrollTo({ top: 0 }); return; }
      var fm = e.target.closest('[data-fam]'); if (fm) { L.setFam(fm.dataset.fam); window.scrollTo({ top: 0 }); return; }
      if (e.target.closest('[data-recent-clear]')) { CM.store.set('recent', []); L.renderRecent(); return; }
      if (e.target.closest('[data-hero-shuffle]')) { L.heroShift++; L.renderHero(true); return; }
      if (e.target.closest('[data-roll]')) { L.roll(); L.renderRandom(true); return; }
      var nx = e.target.closest('[data-newvid-close]'); if (nx) { L.dismissNewVid(nx.dataset.newvidClose); return; }
      if (e.target.closest('.hero__yt, .newvid__watch')) return;   /* the YouTube links just open YouTube */
      var r = e.target.closest('[data-open]'); if (r) CM.app.openVideo(r.dataset.open);
      var q = e.target.closest('[data-quick]'); if (q) L.quick(q.dataset.quick);
    });
    /* pol-ui: thumbnails fade in over a skeleton; a blocked/missing thumbnail leaves the category placeholder */
    $('lobby').addEventListener('load', function (e) { if (e.target.tagName === 'IMG' && !e.target.classList.contains('newtag')) {   /* the NEW tag is not the thumbnail */
      /* hero: YouTube answers a missing maxresdefault with a 120x90 grey placeholder, so step down to the next source */
      if (e.target.dataset.fb && e.target.naturalWidth <= 120) { e.target.src = e.target.dataset.fb; e.target.removeAttribute('data-fb'); return; }
      e.target.classList.add('is-loaded'); var th = e.target.parentNode; if (th) th.classList.add('is-done'); } }, true);
    $('lobby').addEventListener('error', function (e) { if (e.target.tagName === 'IMG' && !e.target.classList.contains('newtag')) {
      if (e.target.dataset.fb) { e.target.src = e.target.dataset.fb; e.target.removeAttribute('data-fb'); return; }
      var th = e.target.parentNode; if (th) th.classList.add('is-done', 'is-missing'); e.target.remove(); } }, true);
  };
  /* legacy table: VIDEOS holds [id, title, category] arrays that modes_extra.js maps to its ported modes (runs once,
     after js/legacy/* loaded; same order and calls as the old boot-time code) */
  L.attachLegacy = function () {
    if (L._legacy || typeof VIDEOS === 'undefined') return; L._legacy = true;
    var vids = (CM.DATA.videos || []);
    vids.forEach(function (v) { var a = [v.id, v.title, v.category]; a.explain = null; VIDEOS.push(a); });
    VIDEOS.forEach(function (a) { try { a.mode = modeFor(a[1], a[2]); a.md = modeName(a.mode.m, a.mode.arg); a.exp = explainOf(a); } catch (e) { a.mode = null; } });
    vids.forEach(function (v, k) { var o = L.byId[v.id]; if (o) o.legacy = VIDEOS[k]; });
  };
  /* a tab id is a group label (GROUPS); an old category name (a shelf's See all, a stored link) maps to its group */
  function groupOf(cat) { for (var i = 0; i < GROUPS.length; i++) if (GROUPS[i][1].indexOf(cat) >= 0) return GROUPS[i][0]; return 'Other'; }
  L.groupOf = function (t) { return t === 'all' || GROUPS.some(function (g) { return g[0] === t; }) ? t : groupOf(t); };
  L.inTab = function (v, t) { return t === 'all' || v.grp === L.groupOf(t); };
  L.inKind = function (v, k) { return !k || v.kind === k || v.tags.indexOf(k) >= 0; };
  /* m-ui (owner 2026-11-26 1:28 PM ET: "two separate sorting/filter tab bars ... merge them into ONE tab bar that keeps
     every option"): the category tabs and the old type chips (#kinds) are one underline tab bar now: All, every category
     (and tag tab), a hairline divider, then every video type across the whole library (most common first). One option
     is active at a time: a category sets L.tab, a type ('k:<type>') sets L.kind and searches the whole library. */
  var KPRE = 'k:';
  L.kinds = function () {
    if (L._kinds) return L._kinds;
    var cnt = {}; L.list.forEach(function (v) { if (v.kind) cnt[v.kind] = (cnt[v.kind] || 0) + 1; });
    TAG_KINDS.forEach(function (t) { var n = L.list.filter(function (v) { return v.tags.indexOf(t) >= 0; }).length; if (n) cnt[t] = n; });
    L._kinds = Object.keys(cnt).sort(function (a, b) { return cnt[b] - cnt[a] || a.localeCompare(b); }).map(function (k) { return [k, cnt[k]]; });
    return L._kinds;
  };
  L.curTab = function () { return L.tab; };
  L.renderTabs = function () {
    var n = function (c) { return L.list.filter(function (v) { return L.inTab(v, c); }).length; }, cur = L.curTab();
    /* pol-ui (owner 4:57 PM ET): no 'Remastered N' tab/section any more: it was the rebuild's modes-built counter */
    var tab = function (id, label, count, cls) {
      return '<button type="button" role="tab" class="tab' + (cls ? ' ' + cls : '') + '" data-tab="' + U.esc(id) + '" aria-selected="' + (cur === id) + '" tabindex="' + (cur === id ? 0 : -1) + '">' + U.esc(label) + '<small>' + count + '</small></button>';
    };
    $('tabs').innerHTML = tab('all', 'All', L.list.length) + L.tabs.map(function (c) { return tab(c, c, n(c)); }).join('');
    L.renderKinds();
  };
  /* Type picker: every video type with its count inside the current tab (types with none there are left out) */
  L.renderKinds = function () {
    var sel = $('kind'); if (!sel) return;
    var inTab = L.list.filter(function (v) { return L.inTab(v, L.tab); });
    var opts = L.kinds().map(function (k) { return [k[0], inTab.filter(function (v) { return L.inKind(v, k[0]); }).length]; })
      .filter(function (k) { return k[1] > 0 || k[0] === L.kind; });
    sel.innerHTML = '<option value="">All types</option>' + opts.map(function (k) { return '<option value="' + U.esc(k[0]) + '">' + U.esc(k[0]) + ' (' + k[1] + ')</option>'; }).join('');
    sel.value = L.kind || '';
    if (sel.parentNode) sel.parentNode.classList.toggle('is-on', !!L.kind);
  };
  L.setKindOnly = function (k) { L.kind = k || ''; L.fam = ''; L.renderKinds(); L.toListTop(); L.render(); };
  L.setTab = function (t) {
    L.fam = '';
    if (t.indexOf(KPRE) === 0) { L.kind = t.slice(KPRE.length); L.tab = 'all'; } else L.tab = L.groupOf(t);   /* a tab keeps the Type filter */
    var cur = L.curTab();
    U.qsa('[data-tab]', $('tabs')).forEach(function (b) { b.setAttribute('aria-selected', b.dataset.tab === cur); b.tabIndex = b.dataset.tab === cur ? 0 : -1; });
    L.toListTop();
    var b = $('tabs').querySelector('[aria-selected="true"]'); if (b && b.scrollIntoView) b.scrollIntoView({ inline: 'nearest', block: 'nearest' });
    L.renderKinds(); L.render();
  };
  /* m4-home: a family shelf's "See all" lists that family (js/ui/family.js key) over the whole library; no tab is
     selected while it is on, the feed header has a Clear, and any tab clears it */
  L.fam = '';
  L.setFam = function (k) {
    L.kind = ''; L.tab = 'all'; L.fam = k || '';
    U.qsa('[data-tab]', $('tabs')).forEach(function (b) { var on = !L.fam && b.dataset.tab === 'all'; b.setAttribute('aria-selected', on); b.tabIndex = on || (L.fam && b.dataset.tab === 'all') ? 0 : -1; });
    L.renderKinds(); L.render();
  };
  /* old name kept for callers/tests: toggles a type tab */
  L.setKind = function (k) { L.setTab(k && L.kind !== k ? KPRE + k : 'all'); };
  /* pol-ui2: changing tab or type while scrolled deep keeps the sticky bars and jumps back to the top of the new list */
  L.toListTop = function () { var sr = document.querySelector('.searchrow'); if (!sr) return; var y = sr.getBoundingClientRect().top + window.scrollY - (56 + 46); if (window.scrollY > y) window.scrollTo({ top: Math.max(0, y) }); };
  /* ---------- new-video banner ----------
     lobby 2026-11-26 (owner: "a new banner signaling that the new Jupiter 2011 mode is out for the new video"): a slim
     "NEW" strip at the top of the lobby for the newest video that already has a playable mode file, while it is fresh
     (NEWVID_DAYS). Coming-soon videos are js/lobby/hype.js's banner, not this one. Dismissing it hides it for that
     video only (CM.store), so the next new video shows again. */
  var NEWVID_DAYS = 14, ICO_X = CM.icon ? CM.icon('x') : '';
  function newVid() {
    if (L._newVid !== undefined) return L._newVid;
    /* fin2-lobby: while a featured mode is configured (js/lobby/hype.js FEATURED), its hero banner replaces this strip */
    if (L.featuredId) { L._newVid = null; return null; }
    var idx = CM.DATA.modeIndex || {}, now = Date.now(), best = null;
    (CM.DATA.videos || []).forEach(function (raw) {
      var v = L.byId[raw.id]; if (!v || raw.coming_soon || !idx[v.id] || !v.date) return;
      var t = Date.parse(v.date + 'T12:00:00'); if (isNaN(t) || now - t > NEWVID_DAYS * 864e5) return;
      if (!best || v.date > best.date) best = v;
    });
    L._newVid = best; return best;
  }
  L.renderNewVid = function () {
    var el = $('newvid'), v = newVid(); if (!el) return;
    if (!v || CM.store.get('newVidDismissed', '') === v.id) { el.hidden = true; el.innerHTML = ''; L._newVidOn = false; return; }
    var name = U.cleanTitle(((CM.DATA.modeIndex || {})[v.id] || {}).name || v.mode || v.title), loc = 'assets/modes/' + encodeURIComponent(v.id) + '/';
    var teaser = (CM.DATA.videos || []).filter(function (x) { return x.id === v.id; }).map(function (x) { return x.teaser || ''; })[0] || '';
    el.innerHTML =
      '<button type="button" class="newvid__th" data-open="' + U.esc(v.id) + '" aria-label="Play ' + U.esc(name) + '">' +
        '<img decoding="async" fetchpriority="high" src="' + loc + 'thumb.jpg" data-fb="https://i.ytimg.com/vi/' + encodeURIComponent(v.id) + '/mqdefault.jpg" alt="">' +
        '<span class="newvid__playico" aria-hidden="true">' + ICO_PLAY + '</span></button>' +
      '<div class="newvid__body">' +
        '<p class="newvid__eyebrow">' + L.newTagImg('newtag--inline') + 'Playable now</p>' +
        '<p class="newvid__t">New video: <strong>' + U.esc(name) + '</strong> is out</p>' +
        (teaser ? '<p class="newvid__s">' + U.esc(teaser) + '</p>' : '') +
      '</div>' +
      '<div class="newvid__acts">' +
        '<button type="button" class="btn btn--primary newvid__play" data-open="' + U.esc(v.id) + '">' + ICO_PLAY + 'Play</button>' +
        '<a class="newvid__watch" href="https://www.youtube.com/watch?v=' + encodeURIComponent(v.id) + '" target="_blank" rel="noopener">' + ICO_YT + '<span>Watch</span></a>' +
      '</div>' +
      '<button type="button" class="newvid__x" data-newvid-close="' + U.esc(v.id) + '" aria-label="Dismiss" title="Dismiss">' + ICO_X + '</button>';
    el.hidden = false; L._newVidOn = true;
  };
  L.dismissNewVid = function (id) {
    CM.store.set('newVidDismissed', id);
    var el = $('newvid'); if (!el) return;
    var done = function () { el.hidden = true; el.innerHTML = ''; el.classList.remove('is-out'); L._newVidOn = false; };
    if (document.documentElement.classList.contains('reduce-motion') || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) return done();
    el.classList.add('is-out'); setTimeout(done, 200);
  };

  /* ---------- recommended mode (hero) ----------
     ui-polish 2026-11-25 (owner: "a recommended video to play on the homepage"), restored 2026-11-26 after main's history
     lost it (originally 0f7a2a7): one remastered mode, picked from the most-viewed videos that have a mode file,
     deterministic per local day (everyone sees the same pick that day); the shuffle button steps through that day's order.
     The video featured by the new-video banner is left out so the lobby never shows the same mode twice in a row.
     The description comes from the mode file itself, loaded with a plain <script> (spec.js later reuses CM.MODES). */
  L.heroShift = 0;
  function hash(str) { var h = 2166136261; for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  /* s6c (owner 2026-11-26): "Recommended for you" is the same mode for everyone on a given day, with no server: the
     pool is every playable mode sorted by id (identical on every device, it is the shipped data), and the day picks
     from it by formula on the UTC calendar date:
       d = day of the year (1..366, UTC), y = year, N = pool size, s = a step coprime with N (the first odd number >= N*0.618
       that shares no factor with N)
       index = (y * 37 + d * s) mod N
     Because s is coprime with N, consecutive days walk through the whole pool before any mode repeats. The rest of the
     list keeps that order, so the shuffle (if a view uses heroShift) also agrees across devices. */
  function gcd(a, b) { while (b) { var t = a % b; a = b; b = t; } return a; }
  L.dailyIndex = function (N, date) {
    var t = date || new Date(), y = t.getUTCFullYear(), d = Math.floor((Date.UTC(y, t.getUTCMonth(), t.getUTCDate()) - Date.UTC(y, 0, 1)) / 86400000) + 1;
    var s = Math.max(1, Math.round(N * 0.618)) | 1; while (gcd(s, N) !== 1) s += 2;
    return ((y * 37 + d * s) % N + N) % N;
  };
  function heroPool() {
    if (L._heroPool) return L._heroPool;
    var idx = CM.DATA.modeIndex || {};
    var all = L.list.filter(function (v) { return v.remastered && idx[v.id]; }).sort(function (a, b) { return a.id < b.id ? -1 : a.id > b.id ? 1 : 0; });
    if (!all.length) return (L._heroPool = []);
    var k = L.dailyIndex(all.length);
    L._heroPool = all.slice(k).concat(all.slice(0, k));
    return L._heroPool;
  }
  function shortDesc(t) {
    t = String(t || '').replace(/\s+/g, ' ').trim(); if (t.length <= 170) return t;
    var parts = t.match(/[^.!?]+[.!?]+(\s|$)/g) || [t], out = '';
    for (var i = 0; i < parts.length; i++) { if ((out + parts[i]).length > 170 && out) break; out += parts[i]; }
    return out.length > 200 ? out.slice(0, 190).replace(/\s+\S*$/, '') + '…' : out.trim();
  }
  function modeSpec(id) {
    if (CM.MODES && CM.MODES[id]) return Promise.resolve(CM.MODES[id]);
    if (!CM.mode) { CM.MODES = CM.MODES || {}; CM.mode = function (sp) { if (sp && sp.id) CM.MODES[sp.id] = sp; return sp; }; }
    return U.loadScript('data/modes/' + encodeURIComponent(id) + '.js').then(function () { return (CM.MODES || {})[id] || null; });
  }
  /* fin2-lobby: Lucide icons (js/ui/icons.js) */
  var ico = function (n) { return CM.icon ? CM.icon(n) : ''; };
  var ICO_PLAY = ico('play'), ICO_YT = ico('video');
  /* m4-home (owner 2026-11-26 2:40 PM ET "Make home UI more interesting visually but not vibecoded look"): every Home
     card and shelf carries its presentation family from js/ui/family.js (Lucide icon + accent: guns, dragons, arcade,
     roguelike ...), the same identity the game chrome uses, as a small dark chip on the art. Cached per mode id. */
  var FAM0 = { key: 'standard', label: 'Chess', icon: 'crown', accent: '#81b64c' };
  L._fam = {};
  function fam(v) { var id = v && v.id; if (!id) return FAM0; if (!L._fam[id]) { try { L._fam[id] = CM.family ? CM.family.info(id) : FAM0; } catch (e) { L._fam[id] = FAM0; } } return L._fam[id]; }
  L.famOf = fam;
  /* section header icon: a 28 px chip, Lucide icon (or an image) in the given colour */
  function hico(name, color, img) { return '<i class="shelf__ico"' + (color ? ' style="color:' + color + '"' : '') + ' aria-hidden="true">' + (img ? '<img src="' + img + '" alt="">' : ico(name)) + '</i>'; }
  function fchip(f, label) { return '<span class="fchip' + (label ? ' fchip--l' : '') + '" style="--fam:' + U.esc(f.accent) + '" aria-hidden="true">' + ico(f.icon) + (label ? '<span>' + U.esc(f.label) + '</span>' : '') + '</span>'; }
  L.renderHero = function (animate) {
    var el = $('hero'); if (!el) return;
    var pool = heroPool(); if (!pool.length) { el.hidden = true; return; }
    var v = pool[L.heroShift % pool.length], idx = (CM.DATA.modeIndex || {})[v.id] || {}, hue = CAT_HUE[v.cat] != null ? CAT_HUE[v.cat] : 30;
    var yt = 'https://i.ytimg.com/vi/' + encodeURIComponent(v.id) + '/';
    var name = U.cleanTitle(idx.name || v.mode || v.title);
    /* m3-ui (owner 2026-11-26 1:49 PM ET: "SEPARATE the Recommended for you section from the randomizer"): the
       recommendation is its own titled section with one card and no shuffle; rolling a random mode is #randomizer */
    var f = fam(v);
    /* m4-home: the recommendation is a key-art card: the mode's art full width (16:9) with its family chip and the
       running time, then type/views, the name, the two-line pitch from the mode file, Play + Video */
    el.innerHTML = '<h2 class="sec__h shelf__h hero__h" id="hero-h"><span>' + hico('crown', 'var(--green)') + 'Recommended for you</span></h2>' +
      '<div class="hero__card" style="--fam:' + U.esc(f.accent) + '">' +
      '<button type="button" class="hero__media" data-open="' + U.esc(v.id) + '" aria-label="Play ' + U.esc(name) + '" style="--h:' + hue + '">' + PAWN.replace('vrow__ph', 'vrow__ph hero__ph') +
        (v.thumb ? '<img decoding="async" src="' + U.esc(v.thumb) + '" alt="">' : '<img decoding="async" src="' + yt + 'maxresdefault.jpg" data-fb="' + yt + 'hqdefault.jpg" alt="">') +
        fchip(f, true) + L.newTag(v.id) + (v.dur ? '<span class="vrow__dur">' + fmtDur(v.dur) + '</span>' : '') + '</button>' +
      '<div class="hero__body">' +
        '<p class="hero__meta">' + (v.kind ? '<span class="tag">' + U.esc(v.kind) + '</span>' : '') + fmtViews(v.views) + ' views</p>' +
        '<h2 class="hero__t">' + U.esc(name) + '</h2>' +
        '<p class="hero__vt">' + U.esc(v.title) + '</p>' +
        '<p class="hero__d" id="hero-d"><span class="hero__sk"></span><span class="hero__sk hero__sk--s"></span></p>' +
        '<div class="hero__acts"><button type="button" class="btn btn--primary hero__play" data-open="' + U.esc(v.id) + '">' + ICO_PLAY + 'Play</button>' +
          '<a class="hero__yt" href="https://www.youtube.com/watch?v=' + encodeURIComponent(v.id) + '" target="_blank" rel="noopener" aria-label="Watch the video on YouTube" title="Watch the video">' + ICO_YT + '<span>Video</span></a></div>' +
      '</div></div>';
    el.hidden = false;
    if (animate) { el.classList.remove('is-swap'); void el.offsetWidth; el.classList.add('is-swap'); }
    var seq = L._heroSeq = (L._heroSeq || 0) + 1;
    modeSpec(v.id).then(function (sp) {
      if (seq !== L._heroSeq) return; var d = $('hero-d'); if (!d) return;
      var t = shortDesc(sp && (sp.description || sp.how_to_win)); d.textContent = t; d.hidden = !t;
    }).catch(function () { if (seq === L._heroSeq && $('hero-d')) $('hero-d').hidden = true; });
  };
  L.renderQuick = function () {
    var idx = CM.DATA.modeIndex || {}, h = '';
    if (idx.stockfish) h += '<button type="button" class="qrow" data-quick="stockfish"><span class="qrow__ico"><img src="assets/avatars/stockfish.png" alt=""></span><span><span class="qrow__t">Play Stockfish</span><span class="qrow__s">3600</span></span></button>';
    $('quick').innerHTML = h;
  };
  /* ---------- randomizer (m3-ui, owner 2026-11-26 1:49 PM ET) ----------
     Its own section, apart from the recommendation: it shows the mode it rolled (thumbnail, name, type) so the pick is
     visible before you commit; Roll draws another (never the same twice in a row), Play opens it. Pool = every mode
     that opens (remastered or with a ported legacy mode). The roll is kept for the session. */
  L.randomPool = function () {
    if (!L._rndPool) L._rndPool = L.list.filter(function (v) { return (v.remastered || v.hasLegacy) && !(CM.hype && CM.hype.is && CM.hype.is(v.id)); });
    return L._rndPool;
  };
  L.roll = function () {
    var pool = L.randomPool(); if (!pool.length) return null;
    var prev = L._rolled, v; do { v = U.pick(pool); } while (pool.length > 1 && prev && v.id === prev.id);
    L._rolled = v; return v;
  };
  L.renderRandom = function (animate) {
    var el = $('randomizer'); if (!el) return;
    var v = L._rolled || L.roll(); if (!v) { el.hidden = true; return; }
    var idx = (CM.DATA.modeIndex || {})[v.id] || {}, hue = CAT_HUE[v.cat] != null ? CAT_HUE[v.cat] : 30;
    var name = U.cleanTitle(idx.name || v.mode || v.title), src = v.thumb ? U.esc(v.thumb) : 'https://i.ytimg.com/vi/' + encodeURIComponent(v.id) + '/mqdefault.jpg';
    if (!el.innerHTML) {
      el.innerHTML = '<h2 class="sec__h shelf__h" id="rnd-h"><span>' + hico('dices', 'var(--green)') + 'Random mode</span></h2>' +
        '<div class="rnd__card"><span class="rnd__slot"></span><div class="rnd__acts">' +
        '<button type="button" class="btn rnd__roll" data-roll aria-label="Roll another random mode">' + ico('dices') + '<span>Roll</span></button>' +
        '<button type="button" class="btn btn--primary rnd__play" data-rnd-play>' + ICO_PLAY + '<span>Play</span></button></div></div>';
    }
    var slot = el.querySelector('.rnd__slot');
    slot.innerHTML = '<button type="button" class="rnd__pick" data-open="' + U.esc(v.id) + '" style="--h:' + hue + '" aria-label="Play ' + U.esc(name) + '">' +
      '<span class="rnd__th vrow__th">' + PAWN + '<img decoding="async" src="' + src + '" alt="">' + fchip(fam(v)) + L.newTag(v.id) + '</span>' +
      '<span class="rnd__body"><span class="rnd__eyebrow"><b style="color:' + U.esc(fam(v).accent) + '">' + U.esc(fam(v).label) + '</b>' + (v.kind && v.kind.toLowerCase() !== fam(v).label.toLowerCase() ? ' \u00b7 ' + U.esc(v.kind) : '') + '</span>' +
      '<span class="rnd__t">' + U.esc(name) + '</span></span></button>';
    el.querySelector('[data-rnd-play]').dataset.open = v.id;
    el.hidden = false;
    if (animate) { slot.classList.remove('is-roll'); void slot.offsetWidth; slot.classList.add('is-roll'); }
  };
  L.quick = function (k) {
    if (k === 'stockfish') return CM.app.openMode('stockfish');
    if (k === 'random') { var v = L.roll(); if (v) return CM.app.openVideo(v.id); }
  };
  /* NEW tag (owner 2026-11-28 "use this as the 'new' tag"): assets/ui/new-tag.svg, recreated from the owner's badge, sits in
     the top-left corner of every thumbnail of the current new mode = the mode pinned as FEATURED in js/lobby/hype.js
     (L.featuredId; null while a newer coming-soon video holds the hero slot, so the tag goes away with it). The share
     page's link-preview image gets the same tag from tools/new_tag_embeds.py. */
  L.NEW_TAG = 'assets/ui/new-tag.svg';
  L.newTagImg = function (cls, alt) { return '<img class="newtag' + (cls ? ' ' + cls : '') + '" src="' + L.NEW_TAG + '" alt="' + U.esc(alt || 'New') + '" width="366" height="160" decoding="async">'; };
  L.newTag = function (id, cls) { return id && id === L.featuredId ? L.newTagImg(cls) : ''; };
  function row(v) {
    var hue = CAT_HUE[v.cat] != null ? CAT_HUE[v.cat] : 30;
    return '<button type="button" class="vrow" data-open="' + U.esc(v.id) + '" style="--h:' + hue + '"><span class="vrow__th">' + PAWN + '<img loading="lazy" decoding="async" src="' + (v.thumb ? U.esc(v.thumb) : 'https://i.ytimg.com/vi/' + encodeURIComponent(v.id) + '/mqdefault.jpg') + '" alt="">' + L.newTag(v.id) +
      (v.dur ? '<span class="vrow__dur">' + fmtDur(v.dur) + '</span>' : '') + '</span><span class="vrow__body"><span class="vrow__t">' + U.esc(v.title) + '</span>' +
      '<span class="vrow__m"><i class="catdot" aria-hidden="true"></i>' + (v.kind ? '<span class="tag">' + U.esc(v.kind) + '</span>' : '') + (v.site ? 'iwantcheckmate.com · no video yet' : fmtViews(v.views) + ' views' + (v.date ? ' · <span class="vrow__d">' + fmtDate(v.date) + '</span>' : '')) + '</span></span></button>';
  }
  /* ---------- shelves (fin-ui, owner 2026-11-26 11:49 "make the homepage more interesting") ----------
     Home only (All tab, no search/type): sideways rows of mode cards above the full feed. Cards show the mode card image
     (iwantcheckmate.com's own art) when there is one, else the video thumbnail; a category colour strip and the mode
     name. They live in #shelves, not #rows, so the feed's paging/infinite scroll is untouched. */
  var SHELF_N = 14;
  /* videos whose mode is one of iwantcheckmate.com's own challenges (STATUS.md coverage table); their card image is the
     site's challenge card. A thumb.jpg on any other mode (e.g. a video still) is still used on its row, not here. */
  var SITE_CARDS = ['-fax07t_o5s', 'PDCuJf3SdRY', 'xvibqyL-CqQ', 'byhq5v6BUWg', 'mwv48BWl2DY', 'Ji7frCIfmAQ', 'vPEVQgvjoL4', 'PGBHL6Nc4X0', 'gHAmif0TenY',
    'BYg7rV53WrM', 'CSjh4NrnxLE', '7csbf0L-uio', 'D8rD3rTwgjc', 'LiXg0nHrjxg', 'AoREbapF7y0', 'Ugw05nktuDM', 'OvQYI_S5IZg'];
  function mcard(v, when) {
    var hue = CAT_HUE[v.cat] != null ? CAT_HUE[v.cat] : 30, idx = (CM.DATA.modeIndex || {})[v.id] || {};
    var name = U.cleanTitle(idx.name || v.mode || v.title), src = v.thumb ? U.esc(v.thumb) : 'https://i.ytimg.com/vi/' + encodeURIComponent(v.id) + '/mqdefault.jpg';
    var f = fam(v), sub = when || (v.kind && v.kind.toLowerCase() !== f.label.toLowerCase() ? v.kind : '');
    /* m4-home: family chip on the art (icon in the family accent), family label + type (or "2 h ago") above the name */
    return '<button type="button" class="mcard" data-open="' + U.esc(v.id) + '" style="--h:' + hue + ';--fam:' + U.esc(f.accent) + '" aria-label="' + U.esc(name) + '">' +
      '<span class="mcard__th vrow__th">' + PAWN + '<img loading="lazy" decoding="async" src="' + src + '" alt="">' + fchip(f) + L.newTag(v.id) + (v.thumb ? '' : v.dur ? '<span class="vrow__dur">' + fmtDur(v.dur) + '</span>' : '') + '</span>' +
      (when && / views/.test(when) ? '<span class="mcard__cat mcard__cat--views">' + U.esc(when) + '</span>'   /* s6c: Most watched line */
        : '<span class="mcard__cat"><b>' + U.esc(f.label) + '</b>' + (sub ? '<span> \u00b7 ' + U.esc(sub) + '</span>' : '') + '</span>') +
      '<span class="mcard__t">' + U.esc(name) + (v.dupN ? ' <span class="vrow__sub">\u00b7 ' + U.esc(v.dupN) + '</span>' : '') + '</span></button>';
  }
  /* m4-home: shelf header = [family icon] Title  count ............ See all ›  (count = every mode in that group, the
     shelf shows the top SHELF_N); `more` is a tab id, or 'fam:<key>' for a family (L.setFam) */
  /* s5-qa perf (Home scroll-jank regression vs df207f83, research/qa_full_report.md): family shelves render their cards
     only when the shelf comes within ~1.5 screens of the viewport (IntersectionObserver); until then the row is empty and
     the section keeps its content-visibility size, so the look is unchanged and the Home DOM at load is ~2.4x smaller. */
  L._lazyRows = {};
  function shelf(id, title, count, list, more, f, ic, lazy) {
    if (list.length < 3) return '';
    ic = ic || (f ? hico(f.icon) : '');
    var btn = !more ? '' : more.indexOf('fam:') === 0 ? '<button type="button" class="sec__more" data-fam="' + U.esc(more.slice(4)) + '" aria-label="See all ' + U.esc(title) + '">See all</button>'
      : '<button type="button" class="sec__more" data-more="' + U.esc(more) + '" aria-label="See all ' + U.esc(title) + '">See all</button>';
    return '<section class="shelf' + (f ? ' shelf--fam' : '') + '" aria-labelledby="sh-' + id + '"' + (f ? ' style="--fam:' + U.esc(f.accent) + '"' : '') + '><h2 class="sec__h shelf__h" id="sh-' + id + '"><span>' + ic + U.esc(title) + (count ? '<small class="shelf__n">' + count + '</small>' : '') + '</span>' +
      btn + '</h2>' + (lazy && 'IntersectionObserver' in window ? (L._lazyRows[id] = list, '<div class="shelf__row" data-lazy-row="' + U.esc(id) + '"></div>')
      : '<div class="shelf__row">' + list.map(function (v) { return mcard(v, id === 'top' ? watchedLine(v) : null); }).join('') + '</div>') + '</section>';
  }
  /* s6c (owner): every Most watched card says how many views and how long ago the video came out */
  function postedAgo(iso) {
    if (!iso) return ''; var t = Date.parse(iso + 'T12:00:00Z'); if (isNaN(t)) return '';
    var d = Math.max(0, Math.floor((Date.now() - t) / 86400000));
    if (d < 1) return 'today'; if (d < 2) return 'yesterday'; if (d < 7) return d + ' days ago'; if (d < 30) { var w = Math.floor(d / 7); return w + (w === 1 ? ' week ago' : ' weeks ago'); }
    if (d < 365) { var m = Math.floor(d / 30.44); return m + (m === 1 ? ' month ago' : ' months ago'); } var y = Math.floor(d / 365.25); return y + (y === 1 ? ' year ago' : ' years ago');
  }
  function watchedLine(v) { return fmtViews(v.views) + ' views' + (v.date ? ' \u00b7 ' + postedAgo(v.date) : ''); }
  function fillLazyRows(root) {
    var rows = root.querySelectorAll('[data-lazy-row]'); if (!rows.length) return;
    var fill = function (row) {
      var id = row.getAttribute('data-lazy-row'), list = L._lazyRows[id]; row.removeAttribute('data-lazy-row');
      if (list) row.innerHTML = list.map(function (v) { return mcard(v); }).join('');
    };
    L._shelfIO = L._shelfIO || new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { L._shelfIO.unobserve(e.target); fill(e.target); } });
    }, { rootMargin: '1200px 0px' });
    for (var i = 0; i < rows.length; i++) L._shelfIO.observe(rows[i]);
  }
  /* m4-home: family shelves (js/ui/family.js keys), biggest audience first; horror keeps its own category shelf */
  var FAM_SHELF_N = 5, FAM_TITLE = { guns: 'Guns & shooters', battle: 'Battles', dragon: 'Dragons', nuke: 'Explosive', magic: 'Magic & spells', arcade: 'Arcade games',
    puzzle: 'Puzzles', scifi: 'Sci-fi', dice: 'Dice & luck', rogue: 'Roguelikes', bots: 'Bot ladders', rush: 'Speed chess', multi: 'Multiplayer', drawback: 'Drawback chess', duck: 'Duck chess', fog: 'Fog of war' };
  function famShelves(playable) {
    var g = {};
    playable.forEach(function (v) { var k = fam(v).key; if (!FAM_TITLE[k]) return; (g[k] = g[k] || []).push(v); });
    return Object.keys(g).filter(function (k) { return g[k].length >= 6; })
      .map(function (k) { return { k: k, list: g[k].sort(function (a, b) { return b.views - a.views; }), w: g[k].reduce(function (s, v) { return s + (v.views || 0); }, 0) }; })
      .sort(function (a, b) { return b.w - a.w; }).slice(0, FAM_SHELF_N)
      .map(function (x) { var f = FAM[x.k] || fam(x.list[0]); return shelf('f-' + x.k, FAM_TITLE[x.k], x.list.length, x.list.slice(0, SHELF_N), 'fam:' + x.k, Object.assign({ key: x.k }, f), '', true); }).join('');
  }
  var FAM = (CM.family && CM.family.FAM) || {};
  L.renderShelves = function () {
    var el = $('shelves'); if (!el) return;
    if (L._shelvesHTML == null) {
      var playable = L.list.filter(function (v) { return v.remastered && !(CM.hype && CM.hype.is && CM.hype.is(v.id)) && v.id !== L.featuredId; });
      var cards = playable.filter(function (v) { return v.thumb && (v.site || SITE_CARDS.indexOf(v.id) >= 0); }).sort(byNew);
      var horror = playable.filter(function (v) { return v.cat === 'Horror Chess' && !v.thumb; }).sort(function (a, b) { return b.views - a.views; }).slice(0, SHELF_N);
      var top = playable.filter(function (v) { return v.views && v.cat !== 'Horror Chess'; }).sort(function (a, b) { return b.views - a.views; }).slice(0, SHELF_N);
      var nHorror = L.list.filter(function (v) { return v.cat === 'Horror Chess'; }).length;   /* same count as the Horror Chess tab its See all opens */
      L._shelvesHTML = shelf('site', 'Official challenges', cards.length, cards, '', null, hico('', '', 'assets/avatars/iwantcheckmate.png')) +
        shelf('top', 'Most watched', 0, top, '', null, hico('trophy', '#e6c229')) +
        shelf('horror', 'Horror Chess', nHorror, horror, L.cats.indexOf('Horror Chess') >= 0 ? 'Horror Chess' : '', Object.assign({ key: 'horror' }, FAM.horror || fam(horror[0]))) +
        famShelves(playable);
    }
    if (!el.innerHTML) el.innerHTML = L._shelvesHTML;
    fillLazyRows(el);
  };
  /* ---------- continue playing (m3-ui, owner 2026-11-26 "make the UI more interesting") ----------
     The modes this device opened last (CM.store 'recent': [{id, t}], newest first, max RECENT_N), as a shelf at the top
     of Home. Recorded by CM.app.openVideo through L.noteRecent; "Clear" empties it. Hidden until there are 2 entries. */
  var RECENT_N = 10;
  L.recent = function () {
    var r = CM.store.get('recent', []); if (!Array.isArray(r)) return [];
    return r.filter(function (x) { return x && L.byId[x.id] && !(CM.hype && CM.hype.is && CM.hype.is(x.id)); });
  };
  L.noteRecent = function (id) {
    if (!id || !L.byId[id]) return;
    var r = CM.store.get('recent', []); if (!Array.isArray(r)) r = [];
    r = r.filter(function (x) { return x && x.id !== id; }); r.unshift({ id: id, t: Date.now() });
    CM.store.set('recent', r.slice(0, RECENT_N)); L._recentDirty = true;
  };
  function ago(t) {
    var s = Math.max(0, (Date.now() - t) / 1000);
    if (s < 60) return 'Just now'; if (s < 3600) return Math.floor(s / 60) + ' min ago'; if (s < 86400) return Math.floor(s / 3600) + ' h ago';
    var d = Math.floor(s / 86400); return d === 1 ? 'Yesterday' : d < 30 ? d + ' days ago' : fmtDate(new Date(t).toISOString().slice(0, 10));
  }
  L.renderRecent = function () {
    var el = $('recent'); if (!el) return;
    var r = L.recent();
    if (r.length < 2) { el.innerHTML = ''; el.hidden = true; return; }
    el.innerHTML = '<section class="shelf shelf--recent" aria-labelledby="sh-recent"><h2 class="sec__h shelf__h" id="sh-recent"><span>' + hico('history', 'var(--muted-2)') + 'Continue playing<small class="shelf__n">' + r.length + '</small></span>' +
      '<button type="button" class="sec__more" data-recent-clear>Clear</button></h2><div class="shelf__row shelf__row--recent">' +
      r.map(function (x) { return mcard(L.byId[x.id], ago(x.t)); }).join('') + '</div></section>';
    el.hidden = false; L._recentDirty = false;
  };
  /* app-only rows (no video yet) make the list a list of modes, not videos */
  function countLabel(lst) { return lst.length + (lst.length === 1 ? ' mode' : ' modes'); }
  function byNew(a, b) { return (b.date || '').localeCompare(a.date || ''); }
  function sorter() {
    if (L.sort === 'views') return function (a, b) { return (b.views || 0) - (a.views || 0) || byNew(a, b); };
    if (L.sort === 'az') return function (a, b) { return U.norm(a.title).localeCompare(U.norm(b.title)); };
    return byNew;
  }
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function fmtDate(d) { var m = /^(\d{4})-(\d{2})/.exec(d || ''); return m ? MON[+m[2] - 1] + ' ' + m[1] : ''; }
  /* ---------- modes list: one paged feed with infinite scroll (fin2-lobby) ----------
     Every view (All, a category tab, a type chip, a search) is a single list. The first PAGE rows render at once; an
     IntersectionObserver on a sentinel under the list appends the next PAGE (one insertAdjacentHTML per page, so no
     re-layout of the rows above) until every mode is in. Any change of tab, chip, sort or search re-renders from page 1.
     Thumbnails are loading="lazy" and rows use content-visibility, so long lists stay cheap on a phone. */
  var PAGE = 24, AHEAD = '0px 0px 1200px 0px';
  var wide = window.matchMedia ? window.matchMedia('(min-width: 900px)') : null;
  function feedTitle() { if (L.fam) return U.esc(FAM_TITLE[L.fam] || (FAM[L.fam] || {}).label || L.fam); return L.kind && L.tab === 'all' ? U.esc(L.kind) : L.tab === 'all' ? 'All modes' : U.esc(L.tab) + (L.kind ? ' · ' + U.esc(L.kind) : ''); }
  L.more = function () {
    var f = L._feed, box = $('vlist'); if (!f || !box || L._shown >= f.length) return false;
    var n = Math.min(f.length, L._shown + (wide && wide.matches ? PAGE * 2 : PAGE));
    box.insertAdjacentHTML('beforeend', f.slice(L._shown, n).map(row).join(''));
    L._shown = n;
    var sen = $('feed-more'); if (sen) sen.hidden = n >= f.length;
    try { document.dispatchEvent(new CustomEvent('cm:lobby-rows', { detail: { shown: n, total: f.length } })); } catch (e) { /* old browsers */ }
    return true;
  };
  /* keep filling while the sentinel is still inside the look-ahead band (IO only fires on a change of state) */
  function topUp() {
    var sen = $('feed-more'); if (!sen || sen.hidden || CM.app.view !== 'lobby') return;
    if (sen.getBoundingClientRect().top < window.innerHeight + 1200 && L.more()) requestAnimationFrame(topUp);
  }
  function watch() {
    if (L._io) L._io.disconnect();
    var sen = $('feed-more'); if (!sen) return;
    if (!('IntersectionObserver' in window)) { while (L.more()) { /* no IO: render everything */ } return; }
    L._io = L._io || new IntersectionObserver(function (es) {
      if (es.some(function (e) { return e.isIntersecting; }) && L.more()) requestAnimationFrame(topUp);
    }, { rootMargin: AHEAD });
    L._io.observe(sen);
  }
  var SK = '<span class="sk-row" aria-hidden="true"><span class="vrow__th"></span><span class="vrow__body"><span class="sk-line"></span><span class="sk-line sk-line--s"></span></span></span>';
  L.render = function () {
    var raw = $('q').value.trim(), q = U.norm(raw), lst, srt = sorter(), title;
    var kf = function (v) { return L.inKind(v, L.kind); };
    var ff = L.fam ? function (v) { return fam(v).key === L.fam; } : function () { return true; };
    var home = !q && L.tab === 'all' && !L.kind && !L.fam;
    $('quick').hidden = !home;
    if ($('randomizer')) $('randomizer').hidden = !home || !L.randomPool().length;
    if ($('shelves')) { if (home) L.renderShelves(); $('shelves').hidden = !home; }
    if ($('recent')) { if (home) L.renderRecent(); else $('recent').hidden = true; }
    if ($('hero')) $('hero').hidden = !home || !heroPool().length;
    if ($('newvid')) $('newvid').hidden = !home || !L._newVidOn;
    if ($('q-clear')) $('q-clear').hidden = !raw;
    if (q) { lst = L.list.filter(function (v) { return v.s.indexOf(q) >= 0 && kf(v) && ff(v); }); title = 'Results'; }
    else lst = L.list.filter(function (v) { return (L.tab === 'all' || L.inTab(v, L.tab)) && kf(v) && ff(v); });
    lst.sort(srt); title = title || feedTitle();
    L._feed = lst; L._shown = 0;
    $('rows').innerHTML = lst.length ? '<section class="sec"><h2 class="sec__h"><span>' + title + '</span><small>' + countLabel(lst) + '</small>' +
      (L.fam ? '<button type="button" class="sec__more sec__more--x" data-more="all">Clear</button>' : '') + '</h2>' +
      '<div class="vlist" id="vlist"></div><div class="feed-more" id="feed-more" role="status" aria-label="Loading more modes">' + SK + SK + '</div></section>' : '';
    $('empty').hidden = !!lst.length;
    L.more(); watch(); requestAnimationFrame(topUp);
  };
})();

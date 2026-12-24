(function () {
  'use strict';
  var DATA = window.__DATA__;
  var WORDS = DATA.words, PAIRS = DATA.pairs;
  var WMAP = {}, PMAP = {};
  WORDS.forEach(function (w) { WMAP[w.id] = w; });
  PAIRS.forEach(function (p) { PMAP[p.id] = p; });

  // 章节 / 分组元数据（v2：第1–5章）
  var META = DATA.meta || {};
  var CHAPS = META.chapters || [{ id: 1, name: '第1章 538考点词', n: WORDS.length }];
  var GROUPS = META.groups || {};
  var CH_SHORT = { 1: '第1章', 2: '第2章', 3: '第3章', 4: '第4章', 5: '第5章' };
  function chLabel(c) { return CH_SHORT[c] || ('第' + c + '章'); }
  function chName(c) {
    var x = CHAPS.filter(function (a) { return a.id === c; })[0];
    return x ? x.name : chLabel(c);
  }
  function wordCh(w) { return w.ch || 1; }

  // 同义词词典补充（音标/释义/同近义词/短语），供点击同义词跳转后使用
  var EXTRAS = DATA.extras || {};
  // 文本归一化：连字（ﬁ/ﬂ 等）、弯引号、大小写与多余空白
  var LIG_MAP = { '\uFB00': 'ff', '\uFB01': 'fi', '\uFB02': 'fl', '\uFB03': 'ffi', '\uFB04': 'ffl', '\uFB05': 'st', '\uFB06': 'st' };
  function normWord(s) {
    return String(s == null ? '' : s).replace(/[\uFB00-\uFB06]/g, function (c) { return LIG_MAP[c] || c; })
      .replace(/[\u2018\u2019]/g, "'").replace(/\s+/g, ' ').trim().toLowerCase();
  }
  // 生词本按原形查词：给出常见屈折变化（复数/过去式/进行时/副词等）的原形候选
  function lemmaCandidates(k) {
    var out = [];
    if (!k || k.indexOf(' ') >= 0 || k.length < 3) return out;
    function add(x) { if (x && x.length >= 2 && x !== k && out.indexOf(x) < 0) out.push(x); }
    if (/ies$/.test(k)) add(k.slice(0, -3) + 'y');
    if (/es$/.test(k)) add(k.slice(0, -2));
    if (/s$/.test(k) && !/ss$/.test(k)) add(k.slice(0, -1));
    if (/ied$/.test(k)) add(k.slice(0, -3) + 'y');
    if (/ed$/.test(k)) {
      add(k.slice(0, -2));
      add(k.slice(0, -1));
      if (/(.)\1ed$/.test(k)) add(k.slice(0, -3));
    }
    if (/ing$/.test(k)) {
      var b = k.slice(0, -3);
      add(b);
      if (!/e$/.test(b) && !/y$/.test(b)) add(b + 'e');
      if (/(.)\1ing$/.test(k)) add(k.slice(0, -4));
    }
    if (/ily$/.test(k)) add(k.slice(0, -3) + 'y');
    if (/ly$/.test(k)) add(k.slice(0, -2));
    if (/ier$/.test(k)) add(k.slice(0, -3) + 'y');
    if (/iest$/.test(k)) add(k.slice(0, -4) + 'y');
    return out;
  }
  var WBYNAME = {};
  WORDS.forEach(function (w) { WBYNAME[normWord(w.w)] = w; });
  var XMAP = {};
  var RVWMAP = {}; // 生词本里词库未收录的词：用生词本记录本身生成词卡
  function ensureXWord(lk) {
    var id = 'x:' + lk;
    if (!XMAP[id]) {
      var e = EXTRAS[lk];
      if (!e) return null;
      XMAP[id] = { id: id, w: e.w || lk, ipa: e.ipa || '', m: e.m || '', s: [], ph: e.ph || [], syn: e.syn || [], ex: e.ex || [], t: 0, star: 0, virtual: 1 };
    }
    return XMAP[id];
  }
  function rvWordOf(x) {
    var id = 'rv:' + x.id;
    if (!RVWMAP[id]) {
      RVWMAP[id] = { id: id, w: x.word || '', ipa: x.ipa || '', m: x.note || '', s: [], ph: [], syn: [], ex: [], t: 0, star: 0, virtual: 1, rvSrc: x };
    }
    return RVWMAP[id];
  }
  function mkSynTarget(name) {
    var lk = normWord(name);
    if (!lk) return null;
    if (WBYNAME[lk]) return { id: WBYNAME[lk].id };
    if (EXTRAS[lk] && ensureXWord(lk)) return { id: 'x:' + lk };
    return null;
  }
  function wOf(id) { return WMAP[id] || XMAP[id] || RVWMAP[id] || null; }

  var LS = 'ielts_syn_v1';
  var modalSenseIdx = 0;
  var W_STEPS = [0, 1, 2, 4, 7, 15, 30, 60];
  var P_STEPS = [0, 1, 3, 7, 14, 30];
  // 艾宾浩斯遗忘曲线：错词复习间隔（天）。答对进入下一档，答错回到第 0 档当天重学
  var EB_STEPS = [0, 1, 2, 4, 7, 15, 30];
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  function fmt(d) {
    var y = d.getFullYear(), m = ('0' + (d.getMonth() + 1)).slice(-2), dd = ('0' + d.getDate()).slice(-2);
    return y + '-' + m + '-' + dd;
  }
  function today() { return fmt(new Date()); }
  function addDays(s, n) {
    var p = s.split('-'), d = new Date(+p[0], +p[1] - 1, +p[2]);
    d.setDate(d.getDate() + n);
    return fmt(d);
  }
  function diffDays(a, b) {
    var pa = a.split('-'), pb = b.split('-');
    return Math.round((new Date(+pb[0], +pb[1] - 1, +pb[2]) - new Date(+pa[0], +pa[1] - 1, +pa[2])) / 86400000);
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function rnd(n) { return Math.floor(Math.random() * n); }
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = rnd(i + 1); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function pad(n) { return n < 10 ? '0' + n : '' + n; }

  // ---------- 状态 ----------
  var DB = load();
  function load() {
    try {
      var o = JSON.parse(localStorage.getItem(LS));
      if (o && o.v === 1) {
        o.set = o.set || { nw: 15, np: 25 };
        if (o.set.scope == null) o.set.scope = 'all';
        o.items = o.items || {}; o.hist = o.hist || {}; o.wrong = o.wrong || {}; o.review = o.review || {}; o.rv = o.rv || [];
        return o;
      }
    } catch (e) { }
    return { v: 1, set: { nw: 15, np: 25, scope: 'all' }, items: {}, hist: {}, wrong: {}, review: {}, rv: [] };
  }
  function save() { try { localStorage.setItem(LS, JSON.stringify(DB)); } catch (e) { } syncCloud(); }
  // ---------- 云同步：把学习进度快照上报到云端（供定时提醒读取具体数字） ----------
  var cloud = null;
  function initCloud() {
    try {
      if (window.WorkBuddyCloud && window.WorkBuddyCloud.createWorkBuddyCloud) {
        cloud = window.WorkBuddyCloud.createWorkBuddyCloud({
          endpoint: 'https://ielts-synonym-538.app.workbuddy.host',
          oauthRelayBaseUrl: 'https://www.workbuddy.cn/v2/as/genie-baas/oauth',
          publishableKey: 'wbpk_j4QXxGSQB4pFHKW5Gn0tLg_vS8KdLdMcUnj4UWvdEm291LtmV3K61UQ'
        });
      }
    } catch (e) { cloud = null; }
  }
  var cloudTimer = null;
  function syncCloud() {
    if (!cloud) return;
    if (cloudTimer) return; // 已有待同步任务，合并本次变更
    cloudTimer = setTimeout(function () {
      cloudTimer = null;
      try {
        var payload = {
          key: 'default',
          due_words: dueWords().length,
          due_pairs: duePairs().length,
          new_words: newWordsRemain(),
          wrong_due: dueWrong().length,
          wrong_total: Object.keys(DB.wrong || {}).length,
          learned: learnedWordCount()
        };
        cloud.database.from('study_progress').upsert(payload).then(function (r) {
          if (r && r.error) { try { console.warn('云同步失败', r.error.message); } catch (e) { } }
        }).catch(function () { });
      } catch (e) { }
    }, 2500);
  }
  function hist() {
    var t = today();
    if (!DB.hist[t]) DB.hist[t] = { w: 0, p: 0, nw: 0, np: 0, qc: 0, qt: 0 };
    var h = DB.hist[t];
    h.w = h.w || 0; h.p = h.p || 0; h.nw = h.nw || 0; h.np = h.np || 0; h.qc = h.qc || 0; h.qt = h.qt || 0;
    return h;
  }
  function item(id) { return DB.items[id] || null; }
  function ensureItem(id) {
    if (!DB.items[id]) DB.items[id] = { st: 0, due: today(), reps: 0, last: null, wrong: 0 };
    return DB.items[id];
  }
  function rateSR(id, grade, steps) {
    var it = ensureItem(id);
    it.reps++; it.last = today();
    if (grade === 2) { it.st = Math.min(it.st + 1, steps.length - 1); it.due = addDays(today(), steps[it.st]); }
    else if (grade === 1) { it.due = addDays(today(), 1); }
    else { it.st = 0; it.due = today(); it.wrong = (it.wrong || 0) + 1; }
    save();
  }
  function addWrong(id) {
    DB.wrong[id] = (DB.wrong[id] || 0) + 1;
    // 错词进入艾宾浩斯复习队列：首次答错即入队，当天开始第一轮复习
    if (!DB.review[id]) DB.review[id] = { s: 0, due: today(), n: 1 };
  }
  function dueWrong() {
    var t = today();
    return Object.keys(DB.review).filter(function (id) {
      return DB.review[id].due <= t && (WMAP[id] || PMAP[id]);
    }).sort(function (a, b) { return DB.review[a].due < DB.review[b].due ? -1 : 1; });
  }
  function statusOf(id) {
    var it = DB.items[id];
    if (!it || !it.reps) return 'new';
    if (it.st >= 3) return 'master';
    if (it.due <= today()) return 'due';
    return 'learn';
  }
  function learnedWordCount() { return WORDS.filter(function (w) { var it = DB.items[w.id]; return it && it.reps > 0; }).length; }
  // 背词范围：'all' 或章节 id（字符串/数字）
  function scopeId() { var sc = DB.set.scope; return (sc == null || sc === 'all' || sc === '') ? 'all' : +sc; }
  function scopedWords() {
    var sc = scopeId();
    if (sc === 'all') return WORDS;
    return WORDS.filter(function (w) { return wordCh(w) === sc; });
  }
  function dueWords() {
    var t = today();
    return scopedWords().filter(function (w) { var it = DB.items[w.id]; return it && it.reps > 0 && it.due <= t; })
      .sort(function (a, b) { return DB.items[a.id].due < DB.items[b.id].due ? -1 : 1; });
  }
  function newWordsRemain() { return Math.max(0, DB.set.nw - hist().nw); }
  function newWords() {
    return scopedWords().filter(function (w) { var it = DB.items[w.id]; return !it || !it.reps; });
  }
  function duePairs() {
    var t = today();
    return PAIRS.filter(function (p) { var it = DB.items[p.id]; return it && it.reps > 0 && it.due <= t; })
      .sort(function (a, b) { return DB.items[a.id].due < DB.items[b.id].due ? -1 : 1; });
  }
  function newPairsRemain() { return Math.max(0, DB.set.np - hist().np); }
  function newPairs() { return PAIRS.filter(function (p) { var it = DB.items[p.id]; return !it || !it.reps; }); }
  function streak() {
    var n = 0, d = today();
    function active(day) { var h = DB.hist[day]; return h && (h.w + h.p + h.qc + h.qt) > 0; }
    if (!active(d)) d = addDays(d, -1);
    while (active(d)) { n++; d = addDays(d, -1); }
    return n;
  }

  // ---------- 语音 ----------
  // 主：在线真人发音（有道词典发音接口）；备：浏览器 speechSynthesis
  var voices = [];
  function loadVoices() { try { voices = window.speechSynthesis ? (window.speechSynthesis.getVoices() || []) : []; } catch (e) { } }
  if (window.speechSynthesis) { loadVoices(); window.speechSynthesis.onvoiceschanged = loadVoices; }

  function ttsSpeak(text) {
    try {
      if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) return;
      if (!voices.length) loadVoices();
      window.speechSynthesis.cancel();
      var u = new SpeechSynthesisUtterance(text);
      u.lang = 'en-GB'; u.rate = 0.92;
      var v = voices.filter(function (x) { return /en[-_]GB/i.test(x.lang); })[0] || voices.filter(function (x) { return /^en/i.test(x.lang); })[0];
      if (v) u.voice = v;
      window.speechSynthesis.speak(u);
    } catch (e) { }
  }

  var curAudio = null;
  function speak(text) {
    if (!text) return;
    try { if (window.speechSynthesis) window.speechSynthesis.cancel(); } catch (e) { }
    try { if (curAudio) { curAudio.pause(); curAudio = null; } } catch (e) { }
    var settled = false, fellBack = false;
    function fallback() {
      if (settled) return;
      settled = true; fellBack = true;
      try { if (curAudio) curAudio.pause(); } catch (e) { }
      ttsSpeak(text);
    }
    var url = 'https://dict.youdao.com/dictvoice?type=1&audio=' + encodeURIComponent(text);
    var a = null;
    try {
      a = new Audio(url);
      a.preload = 'auto';
      curAudio = a;
      a.addEventListener('playing', function () { settled = true; });
      a.addEventListener('ended', function () { if (curAudio === a) curAudio = null; });
      a.addEventListener('error', function () { if (curAudio === a) fallback(); });
      var p = a.play();
      if (p && p.catch) p.catch(function () { if (curAudio === a) fallback(); });
      // 2.4 秒内既没加载出音频也没开始播放（被拦截/网络不通）→ 走浏览器 TTS
      setTimeout(function () { if (!settled && curAudio === a && a.paused && a.readyState < 2) fallback(); }, 2400);
      return;
    } catch (e) { ttsSpeak(text); }
  }

  // 发音按钮点击反馈
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.spk');
    if (!b) return;
    b.classList.add('buzz');
    setTimeout(function () { b.classList.remove('buzz'); }, 550);
  });

  // ---------- 页签 ----------
  var curTab = 'home';
  function switchTab(tab) {
    curTab = tab;
    $$('.page').forEach(function (p) { p.classList.toggle('on', p.id === 'page-' + tab); });
    $$('.nav button').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-tab') === tab); });
    window.scrollTo(0, 0);
    if (tab === 'home') renderHome();
    if (tab === 'words') renderWords();
    if (tab === 'pairs') renderPairs(true);
    if (tab === 'quiz') renderQuizPage();
    if (tab === 'rv') renderRv();
    if (tab === 'me') renderMe();
  }
  $$('.nav button').forEach(function (b) { b.addEventListener('click', function () { switchTab(b.getAttribute('data-tab')); }); });

  // ---------- 首页 ----------
  function tierBadge(t) {
    var names = { 1: '第1类', 2: '第2类', 3: '第3类' };
    if (!names[t]) return '<span class="badge">考点词</span>';
    return '<span class="badge t' + t + '">' + names[t] + '</span>';
  }
  function wordBadge(w) {
    var c = wordCh(w);
    if (c === 1) return tierBadge(w.t);
    return '<span class="badge ch ch' + c + '">' + chLabel(c) + '</span>' +
      (w.g ? '<span class="badge grp">' + esc(w.g) + '</span>' : '');
  }
  function renderHome() {
    var d = new Date();
    var wk = ['日', '一', '二', '三', '四', '五', '六'][d.getDay()];
    $('#homeDate').textContent = (d.getMonth() + 1) + '月' + d.getDate() + '日 · 星期' + wk;
    // 背词范围 chips
    var sc = scopeId();
    var sf = '<button class="fchip' + (sc === 'all' ? ' on' : '') + '" data-scope="all">全部 ' + WORDS.length + '</button>';
    CHAPS.forEach(function (c) {
      sf += '<button class="fchip' + (sc === c.id ? ' on' : '') + '" data-scope="' + c.id + '" title="' + esc(c.name) + '">' + chLabel(c.id) + ' ' + c.n + '</button>';
    });
    $('#scopeFilters').innerHTML = sf;
    var dw = dueWords(), nw = newWordsRemain(), dp = duePairs(), np = newPairsRemain(), dwr = dueWrong().length;
    $('#stDueW').textContent = dw.length;
    $('#stNewW').textContent = nw;
    $('#stDueP').textContent = dp.length;
    $('#stDueWrong').textContent = dwr;
    var done = hist().w + hist().p;
    var goal = dw.length + nw + dp.length + Math.min(np, 25);
    $('#goalBar').style.width = (goal ? Math.min(100, Math.round(done / goal * 100)) : 100) + '%';
    $('#goalTxt').textContent = '今日已练 ' + done + ' 项 · ' + (goal ? '还剩 ' + Math.max(0, goal - done) + ' 项' : '今日任务已完成，可自由加练');
    var s = streak();
    $('#streakChip').textContent = '连续 ' + s + ' 天';
    $('#btnStartWord').textContent = (dw.length + Math.min(nw, newWords().length)) ? '背单词 (' + (dw.length + Math.min(nw, newWords().length)) + ')' : '背单词';
    var pc = dp.length + Math.min(np, 24);
    $('#btnStartPair').textContent = pc ? '练替换对 (' + pc + ')' : '练替换对';
    $('#btnStartWrong').textContent = dwr ? '错词复习 (' + dwr + ')' : '错词复习';
    // 章节进度
    var tp = '';
    CHAPS.forEach(function (c) {
      var ws = WORDS.filter(function (w) { return wordCh(w) === c.id; });
      var l = ws.filter(function (w) { var it = DB.items[w.id]; return it && it.reps > 0; }).length;
      var m = ws.filter(function (w) { var it = DB.items[w.id]; return it && it.st >= 3; }).length;
      tp += '<div class="tier-row"><span class="lbl" title="' + esc(c.name) + '">' + chLabel(c.id) + '<br><small class="muted">' + ws.length + '词</small></span>' +
        '<div class="progress"><i style="width:' + (ws.length ? Math.round(l / ws.length * 100) : 0) + '%"></i></div>' +
        '<span class="num">' + l + '/' + ws.length + '<br><small class="muted">掌握' + m + '</small></span></div>';
    });
    $('#tierProgress').innerHTML = tp;
    $('#overallTxt').textContent = '已学 ' + learnedWordCount() + ' / ' + WORDS.length + ' 词';
    var qt = hist().qt, qc = hist().qc;
    $('#accTxt').textContent = qt ? '今日正确率 ' + Math.round(qc / qt * 100) + '%' : '今日正确率 —';
    // recent
    var rec = [];
    Object.keys(DB.items).forEach(function (id) { var it = DB.items[id]; if (it.last) rec.push([it.last, id]); });
    rec.sort(function (a, b) { return a[0] < b[0] ? 1 : -1; });
    var seen = {}, uniq = [];
    rec.forEach(function (x) { if (!seen[x[1]]) { seen[x[1]] = 1; uniq.push(x[1]); } });
    if (!uniq.length) {
      $('#recentBox').innerHTML = '<div class="muted small" style="padding:6px 2px">还没有学习记录。点上面「背单词」开始第一组，15 个新词大约 8 分钟。</div>';
    } else {
      $('#recentBox').innerHTML = uniq.slice(0, 3).map(function (id) {
        if (WMAP[id]) {
          var w = WMAP[id], it = DB.items[id];
          return '<div class="item" data-word="' + id + '" style="padding:10px 2px"><div class="row"><div class="grow"><div class="w">' + esc(w.w) + ' <small>' + (w.ipa ? '/' + esc(w.ipa) + '/' : '') + '</small></div><div class="m">' + esc(w.m) + '</div></div><div class="arrow">›</div></div></div>';
        }
        var p = PMAP[id];
        if (!p) return '';
        return '<div class="item" data-pair="' + id + '" style="padding:10px 2px"><div class="row"><div class="grow"><div class="pairq">' + esc(p.q) + '</div><div class="pairp">↔ ' + esc(p.p) + '</div></div><div class="arrow">›</div></div></div>';
      }).join('');
    }
  }
  $('#btnStartWord').addEventListener('click', function () { startWordSession(); });
  $('#btnStartPair').addEventListener('click', function () { startPairSession(); });
  $('#btnStartWrong').addEventListener('click', function () { startWrongReview(); });
  var sfEl = $('#scopeFilters');
  if (sfEl) sfEl.addEventListener('click', function (e) {
    var b = e.target.closest('.fchip'); if (!b) return;
    var v = b.getAttribute('data-scope');
    DB.set.scope = (v === 'all') ? 'all' : +v;
    save(); renderHome();
    if (v !== 'all') toast('背词范围：' + chName(+v));
  });

  // ---------- 底部弹层 ----------
  var SESS = null;
  function openSheet(title) {
    $('#sheetTitle').textContent = title;
    $('#overlay').classList.add('on');
    document.body.style.overflow = 'hidden';
  }
  function closeSheet() {
    $('#overlay').classList.remove('on');
    document.body.style.overflow = '';
    SESS = null;
    save();
    if (curTab === 'home') renderHome();
    if (curTab === 'quiz') renderQuizPage();
    if (curTab === 'me') renderMe();
    if (curTab === 'words') renderWords();
  }
  $('#sheetClose').addEventListener('click', closeSheet);
  function setProg(i, n) {
    $('#sheetProg').style.width = (n ? Math.round(i / n * 100) : 0) + '%';
    $('#sheetCount').textContent = n ? (Math.min(i + 1, n) + ' / ' + n) : '';
  }

  // =====================================================================
  //  单词学习（SRS 卡片）
  // =====================================================================
  function startWordSession() {
    var q = dueWords().map(function (w) { return w.id; });
    var nw = Math.min(newWordsRemain(), 60);
    q = q.concat(newWords().slice(0, nw).map(function (w) { return w.id; }));
    if (!q.length) {
      openSheet('背单词');
      $('#sheetBody').innerHTML = '<div class="sum"><div class="big">✓</div><div style="font-weight:650;margin-top:6px">今日单词任务已完成</div>' +
        '<div class="muted small" style="margin-top:8px">没有到期复习，新词额度也用完了。可以去「练习」做几组四选一，或在「词库」里自由浏览。</div>' +
        '<div style="margin-top:16px"><button class="btn block" id="sumBack">返回</button></div></div>';
      setProg(0, 0);
      $('#sumBack').addEventListener('click', closeSheet);
      return;
    }
    SESS = { type: 'word', q: q, i: 0, revealed: false, requeued: {}, stats: { 0: 0, 1: 0, 2: 0 }, startCount: q.length };
    openSheet('背单词');
    renderWordCard();
  }
  function renderWordCard() {
    var s = SESS;
    if (s.i >= s.q.length) return (s.type === 'wrong' ? finishWrongReview() : finishWordSession());
    var id = s.q[s.i], w = wOf(id), it = DB.items[id];
    if (!w) { s.i++; return renderWordCard(); }
    if (s.curWordId !== id) { s.curWordId = id; s.senseIdx = 0; }
    setProg(s.i, s.q.length);
    var stars = w.star ? '<span class="badge star">★ 结构考点</span>' : '';
    var badge = w.virtual ? '<span class="badge syn">同义替换词</span>' : wordBadge(w);
    var jb = '';
    if (s.jumpStack && s.jumpStack.length) {
      jb = '<div class="jumpbar"><button class="btn plain sm" id="jumpBack">← 返回 ' + esc(s.jumpStack[s.jumpStack.length - 1]) + '</button></div>';
    }
    var h = jb + '<div class="fc" id="fc">' +
      '<div class="tierline">' + badge + stars + '</div>' +
      '<div class="word">' + esc(w.w) + '</div>' +
      '<div class="ipa">' + (w.ipa ? '/' + esc(w.ipa) + '/' : '') + '</div>' +
      '<div><button class="spk" id="spkBtn">▶ 听发音</button></div>' +
      (s.revealed ? wordBackHTML(w, s.senseIdx) : '<div class="hint">轻点卡片，查看释义与同义词</div>') +
      '</div>';
    if (s.revealed) {
      h += '<div class="rate">' +
        '<button class="r0" data-g="0">不认识</button>' +
        '<button class="r1" data-g="1">有点模糊</button>' +
        '<button class="r2" data-g="2">认识</button></div>';
    }
    $('#sheetBody').innerHTML = h;
    var fc = $('#fc');
    fc.addEventListener('click', function (e) {
      if (e.target.closest('#spkBtn')) return;
      if (!s.revealed) { s.revealed = true; renderWordCard(); }
    });
    $('#spkBtn').addEventListener('click', function (e) { e.stopPropagation(); speak(w.w); });
    var jbtn = $('#jumpBack');
    if (jbtn) jbtn.addEventListener('click', function (e) { e.stopPropagation(); jumpBack(); });
    $$('.synwrap .s', fc).forEach(function (el) {
      el.addEventListener('click', function (e) { e.stopPropagation(); jumpSynonym(el.getAttribute('data-syn')); });
    });
    $$('.synwrap .sd', fc).forEach(function (el) {
      el.addEventListener('click', function (e) { e.stopPropagation(); toast('「' + el.textContent + '」词典暂无释义，暂不能展开'); });
    });
    bindExSpeak(fc);
    $$('.senseChip', fc).forEach(function (b) {
      b.addEventListener('click', function (e) { e.stopPropagation(); s.senseIdx = +b.getAttribute('data-si'); renderWordCard(); });
    });
    if (s.revealed) {
      var grader = s.type === 'wrong' ? gradeWrong : gradeWord;
      $$('.rate button').forEach(function (b) {
        b.addEventListener('click', function () {
          var g = +b.getAttribute('data-g');
          grader(id, g);
        });
      });
      var nc = $('.fc .word'); if (nc) nc.addEventListener('click', function (e) { e.stopPropagation(); });
    }
  }
  // 同义词标签：能查到词典数据的做成可点击（data-syn），查不到的保持静态
  function synChips(list, cls) {
    var out = '';
    (list || []).forEach(function (x) {
      if (mkSynTarget(x)) out += '<span class="s" data-syn="' + esc(x) + '" title="点开背这个词" role="button" tabindex="0">' + esc(x) + '</span>';
      else out += '<span class="' + (cls || 'sd') + '" title="词库暂未收录该词">' + esc(x) + '</span>';
    });
    return out;
  }
  function phPair(p) {
    if (Array.isArray(p)) return [p[0] || '', p[1] || ''];
    return [p && p.e || '', p && p.z || ''];
  }
  function exHTML(list, n) {
    var out = '<div class="exs"><div class="exh">例句' + (list.length > n ? '' : '') + '</div>';
    (list || []).slice(0, n || 1).forEach(function (x) {
      var en = x[0] || '', zh = x[1] || '';
      out += '<div class="ex">' +
        '<div class="exl"><button class="spk exspk" data-say="' + esc(en) + '" aria-label="朗读例句">▶</button>' +
        '<span class="exen">' + esc(en) + '</span></div>' +
        '<div class="exzh">' + esc(zh) + '</div></div>';
    });
    out += '<div class="src">例句来自有道词典，非原书内容</div></div>';
    return out;
  }
  function bindExSpeak(root) {
    $$('.exspk', root).forEach(function (el) {
      el.addEventListener('click', function (e) { e.stopPropagation(); speak(el.getAttribute('data-say')); });
    });
  }
  function senseHTML(w, idx) {
    if (idx < 0 || idx >= w.senses.length) idx = 0;
    var chips = '';
    w.senses.forEach(function (g, i) {
      chips += '<button class="senseChip' + (i === idx ? ' on' : '') + '" data-si="' + i + '">' + esc(g) + '</button>';
    });
    var h = '<div class="senses">' + chips + '</div>';
    var pair = (w.exS && w.exS[idx]) || null;
    if (pair && pair[0]) {
      var en = pair[0] || '', zh = pair[1] || '';
      h += '<div class="exs"><div class="exh">例句</div>' +
        '<div class="ex"><div class="exl"><button class="spk exspk" data-say="' + esc(en) + '" aria-label="朗读例句">▶</button>' +
        '<span class="exen">' + esc(en) + '</span></div><div class="exzh">' + esc(zh) + '</div></div>' +
        '<div class="src">例句按义项生成，非原书内容</div></div>';
    }
    return h;
  }
  function wordBackHTML(w, sIdx) {
    var c = wordCh(w);
    var tag = '';
    if (!w.virtual && c > 1) {
      tag = '<div class="subcap">' + esc(chName(c)) + (w.g ? ' · ' + esc(w.g) : '') + (w.pg ? ' · 原书第 ' + w.pg + ' 页' : '') + '</div>';
    }
    var h = '<div class="back">' + tag;
    if (w.senses && w.senses.length > 1 && w.exS) {
      h += senseHTML(w, typeof sIdx === 'number' ? sIdx : 0);
    } else {
      h += '<div class="mean">' + esc(w.m) + '</div>';
      if (w.ex && w.ex.length) h += exHTML(w.ex, 2);
    }
    if (w.s && w.s.length) {
      var nClickS = w.s.filter(function (x) { return !!mkSynTarget(x); }).length;
      h += '<div class="synwrap">' + synChips(w.s) + '</div>';
      h += '<div class="synhint">' + (c > 1 ? '同近义词来自有道词典，非原书内容。' : '') +
        (nClickS ? '点带底色的词可切换卡片，继续背那个词' : '这些词在库内暂无更多数据') + '</div>';
    }
    if (w.virtual && w.syn && w.syn.length) {
      var nClick = w.syn.filter(function (x) { return !!mkSynTarget(x); }).length;
      h += '<div class="subcap">词典同近义词</div><div class="synwrap">' + synChips(w.syn) + '</div>';
      if (nClick) h += '<div class="synhint">点带底色的词可继续切换（浅色的词库暂未收录）</div>';
    }
    if (w.ph && w.ph.length) {
      h += '<div class="phr"><h4>常用短语 · 词典补充</h4>';
      w.ph.slice(0, w.virtual ? 4 : 6).forEach(function (p) {
        var q = phPair(p);
        h += '<div class="p"><b>' + esc(q[0]) + '</b>' + (q[1] ? '<span>' + esc(q[1]) + '</span>' : '') + '</div>';
      });
      h += '<div class="src">' + (w.virtual ? '该词不是 538 考点词，音标·释义·同近义词·短语来自有道词典' : '短语来自有道词典，非原书内容') + '</div></div>';
    }
    h += '</div>';
    return h;
  }
  // 点击同义词：把该词插入当前第 i 位（原词留在后面，评完还回来）
  function jumpSynonym(syn) {
    var s = SESS; if (!s || s.type !== 'word' || !syn) return;
    var curId = s.q[s.i], cur = wOf(curId);
    if (!cur) return;
    var t = mkSynTarget(syn);
    if (!t) { toast('词库暂无「' + syn + '」的词典数据'); return; }
    if (t.id === curId) { toast('当前卡片就是这个词'); return; }
    s.jumpStack = s.jumpStack || [];
    s.jumpStack.push(cur.w);
    s.q.splice(s.i, 0, t.id);
    s.revealed = false;
    renderWordCard();
  }
  function jumpBack() {
    var s = SESS; if (!s || !s.jumpStack || !s.jumpStack.length) return;
    s.jumpStack.pop();
    s.q.splice(s.i, 1);
    s.revealed = false;
    renderWordCard();
  }
  function toast(msg) {
    var d = document.createElement('div');
    d.className = 'toast'; d.textContent = msg;
    document.body.appendChild(d);
    setTimeout(function () { d.classList.add('out'); }, 1500);
    setTimeout(function () { if (d.parentNode) d.parentNode.removeChild(d); }, 1900);
  }
  function gradeWord(id, g) {
    var s = SESS;
    var w = wOf(id) || {};
    var h = hist(); h.w++;
    s.stats[g]++;
    if (!w.virtual) {
      // 538 词库内的词：走正常的间隔重复与错题本
      var isNew = !(DB.items[id] && DB.items[id].reps);
      rateSR(id, g, W_STEPS);
      if (isNew) h.nw++;
      if (g === 0) addWrong(id); // 背单词点「不认识」也进艾宾浩斯错词复习队列
      if (g === 2 && DB.wrong[id]) { DB.wrong[id] = Math.max(0, DB.wrong[id] - 1); if (!DB.wrong[id]) delete DB.wrong[id]; }
    }
    // 不认识的词（含同义词延伸卡）本轮末再出现一次
    if (g === 0 && !s.requeued[id]) { s.requeued[id] = 1; s.q.push(id); }
    if (s.jumpStack && s.jumpStack.length) s.jumpStack.pop();
    s.i++; s.revealed = false;
    save();
    renderWordCard();
  }
  function finishWordSession() {
    var s = SESS;
    setProg(1, 1);
    $('#sheetProg').style.width = '100%';
    $('#sheetCount').textContent = '完成';
    $('#sheetBody').innerHTML = '<div class="sum"><div class="big">🎉</div>' +
      '<div style="font-weight:700;font-size:17px;margin-top:4px">这一组背完了</div>' +
      '<div class="row-stats"><div><b>' + (s.stats[2] + s.stats[1] + s.stats[0]) + '</b><span>本轮次数</span></div>' +
      '<div><b style="color:var(--good)">' + s.stats[2] + '</b><span>认识</span></div>' +
      '<div><b style="color:var(--warn)">' + s.stats[1] + '</b><span>模糊</span></div>' +
      '<div><b style="color:var(--bad)">' + s.stats[0] + '</b><span>不认识</span></div></div>' +
      '<div class="muted small">已学 ' + learnedWordCount() + ' / ' + WORDS.length + ' 词 · 连续打卡 ' + streak() + ' 天</div>' +
      '<div class="row" style="gap:10px;margin-top:16px"><button class="btn ghost grow" id="sumAgain">再来一组</button><button class="btn grow" id="sumBack">返回</button></div></div>';
    $('#sumAgain').addEventListener('click', function () { startWordSession(); });
    $('#sumBack').addEventListener('click', closeSheet);
  }

  // =====================================================================
  //  替换对学习（SRS 卡片）
  // =====================================================================
  function pairMeta(p) {
    return '<span class="badge s">剑' + p.cam + ' · ' + p.ty + '类 · ' + esc(p.ts) + '</span><span class="badge s">第 ' + p.qn + ' 题</span>' + (p.an ? '<span class="badge anti">反义替换</span>' : '');
  }
  function startPairSession() {
    var q = duePairs().map(function (p) { return p.id; });
    var np = Math.min(newPairsRemain(), 60);
    q = q.concat(newPairs().slice(0, np).map(function (p) { return p.id; }));
    if (!q.length) {
      openSheet('练替换对');
      $('#sheetBody').innerHTML = '<div class="sum"><div class="big">✓</div><div style="font-weight:650;margin-top:6px">今日替换对任务已完成</div>' +
        '<div class="muted small" style="margin-top:8px">没有到期复习，新题额度也用完了。</div><div style="margin-top:16px"><button class="btn block" id="sumBack">返回</button></div></div>';
      setProg(0, 0);
      $('#sumBack').addEventListener('click', closeSheet);
      return;
    }
    SESS = { type: 'pair', q: q, i: 0, revealed: false, requeued: {}, stats: { 0: 0, 1: 0, 2: 0 } };
    openSheet('替换对');
    renderPairCard();
  }
  function renderPairCard() {
    var s = SESS;
    if (s.i >= s.q.length) return (s.type === 'wrong' ? finishWrongReview() : finishPairSession());
    var id = s.q[s.i], p = PMAP[id];
    setProg(s.i, s.q.length);
    var h = '<div class="fc" id="fc">' +
      '<div class="tierline">' + pairMeta(p) + '</div>' +
      '<div class="q-title" style="margin-top:28px">题目中的表达</div>' +
      '<div class="word" style="font-size:26px;margin-top:6px">' + esc(p.q) + '</div>' +
      (s.revealed ? '<div class="back"><div class="q-title">原文中的同义替换</div><div class="mean" style="margin-top:8px;color:var(--accent-ink)">' + esc(p.p) + '</div>' +
        '<div class="hint" style="text-align:center">题目 ↔ 原文，就是雅思阅读的考点所在</div></div>' : '<div class="hint">先在脑中回想原文怎么说，再点卡片看答案</div>') +
      '</div>';
    if (s.revealed) {
      h += '<div class="rate"><button class="r0" data-g="0">没想起来</button><button class="r1" data-g="1">有点印象</button><button class="r2" data-g="2">秒懂</button></div>';
    }
    $('#sheetBody').innerHTML = h;
    $('#fc').addEventListener('click', function () { if (!s.revealed) { s.revealed = true; renderPairCard(); } });
    if (s.revealed) {
      var grader = s.type === 'wrong' ? gradeWrong : gradePair;
      $$('.rate button').forEach(function (b) {
        b.addEventListener('click', function () {
          var g = +b.getAttribute('data-g');
          grader(id, g);
        });
      });
    }
  }
  function gradePair(id, g) {
    var s = SESS;
    var isNew = !(DB.items[id] && DB.items[id].reps);
    rateSR(id, g, P_STEPS);
    var h = hist(); h.p++;
    if (isNew) h.np++;
    s.stats[g]++;
    if (g === 0) { addWrong(id); if (!s.requeued[id]) { s.requeued[id] = 1; s.q.push(id); } }
    s.i++; s.revealed = false;
    save();
    renderPairCard();
  }
  function finishPairSession() {
    var s = SESS;
    $('#sheetProg').style.width = '100%';
    $('#sheetCount').textContent = '完成';
    $('#sheetBody').innerHTML = '<div class="sum"><div class="big">🎯</div>' +
      '<div style="font-weight:700;font-size:17px;margin-top:4px">替换对练完一组</div>' +
      '<div class="row-stats"><div><b>' + (s.stats[2] + s.stats[1] + s.stats[0]) + '</b><span>本轮次数</span></div>' +
      '<div><b style="color:var(--good)">' + s.stats[2] + '</b><span>秒懂</span></div>' +
      '<div><b style="color:var(--warn)">' + s.stats[1] + '</b><span>有点印象</span></div>' +
      '<div><b style="color:var(--bad)">' + s.stats[0] + '</b><span>没想起来</span></div></div>' +
      '<div class="row" style="gap:10px;margin-top:16px"><button class="btn ghost grow" id="sumAgain">再来一组</button><button class="btn grow" id="sumBack">返回</button></div></div>';
    $('#sumAgain').addEventListener('click', function () { startPairSession(); });
    $('#sumBack').addEventListener('click', closeSheet);
  }

  // =====================================================================
  //  错词复习（艾宾浩斯遗忘曲线）
  // =====================================================================
  function startWrongReview() {
    var ids = dueWrong();
    if (!ids.length) {
      openSheet('错词复习');
      $('#sheetBody').innerHTML = '<div class="sum"><div class="big">✓</div>' +
        '<div style="font-weight:650;margin-top:6px">暂无到期错词</div>' +
        '<div class="muted small" style="margin-top:8px">答错的词会按艾宾浩斯遗忘曲线（1·2·4·7·15·30 天）自动排期，到期后在这里复习。</div>' +
        '<div style="margin-top:16px"><button class="btn block" id="sumBack">返回</button></div></div>';
      setProg(0, 0);
      $('#sumBack').addEventListener('click', closeSheet);
      return;
    }
    SESS = { type: 'wrong', q: ids, i: 0, revealed: false, requeued: {}, stats: { 0: 0, 1: 0, 2: 0 } };
    openSheet('错词复习');
    renderWrongCard();
  }
  function renderWrongCard() {
    var s = SESS;
    if (s.i >= s.q.length) return finishWrongReview();
    var id = s.q[s.i];
    if (!WMAP[id] && !PMAP[id]) { s.i++; return renderWrongCard(); }
    setProg(s.i, s.q.length);
    // 单词错词 → 词卡；替换对错词 → 对卡（评分均已分派到 gradeWrong）
    if (WMAP[id]) renderWordCard(); else renderPairCard();
  }
  function gradeWrong(id, g) {
    var s = SESS;
    // 同步喂给正常 SRS（背单词/替换对主线），避免两个队列互相打架
    rateSR(id, g, WMAP[id] ? W_STEPS : P_STEPS);
    var r = DB.review[id] || (DB.review[id] = { s: 0, due: today(), n: 0 });
    if (g === 2) {
      r.s = Math.min(r.s + 1, EB_STEPS.length - 1);
      r.due = addDays(today(), EB_STEPS[r.s]);
      if (DB.wrong[id]) { DB.wrong[id] = Math.max(0, DB.wrong[id] - 1); if (!DB.wrong[id]) delete DB.wrong[id]; }
    } else if (g === 1) {
      r.due = addDays(today(), 1);
    } else {
      r.s = 0; r.due = today(); r.n = (r.n || 0) + 1;
      DB.wrong[id] = (DB.wrong[id] || 0) + 1;
      if (!s.requeued[id]) { s.requeued[id] = 1; s.q.push(id); }
    }
    var h = hist(); h.w++;
    s.stats[g]++;
    s.i++; s.revealed = false;
    save();
    renderWrongCard();
  }
  function finishWrongReview() {
    var s = SESS;
    setProg(1, 1);
    $('#sheetProg').style.width = '100%';
    $('#sheetCount').textContent = '完成';
    var due = dueWrong().length;
    $('#sheetBody').innerHTML = '<div class="sum"><div class="big">🎯</div>' +
      '<div style="font-weight:700;font-size:17px;margin-top:4px">本轮错词复习完成</div>' +
      '<div class="row-stats"><div><b>' + (s.stats[2] + s.stats[1] + s.stats[0]) + '</b><span>本轮</span></div>' +
      '<div><b style="color:var(--good)">' + s.stats[2] + '</b><span>已掌握</span></div>' +
      '<div><b style="color:var(--bad)">' + s.stats[0] + '</b><span>仍不认识</span></div></div>' +
      '<div class="muted small" style="line-height:1.7">' +
      '复习间隔按艾宾浩斯遗忘曲线：1 → 2 → 4 → 7 → 15 → 30 天。答对进入下一档，答错回到当天重学。<br>' +
      (due ? '还有 <b>' + due + '</b> 个错词今天待复习（本轮答错的已重新排到今天）。' : '今天到期的错词已全部清完。') + '</div>' +
      '<div class="row" style="gap:10px;margin-top:16px"><button class="btn ghost grow" id="sumAgain">再来一组</button><button class="btn grow" id="sumBack">返回</button></div></div>';
    $('#sumAgain').addEventListener('click', function () { startWrongReview(); });
    $('#sumBack').addEventListener('click', closeSheet);
  }

  // =====================================================================
  //  练习：同义四选一
  // =====================================================================
  function synPool() {
    return scopedWords().filter(function (w) { return w.s && w.s.length && /^[A-Za-z][A-Za-z' \-]*$/.test(w.w); });
  }
  function pickQuizWords(n) {
    var pool = synPool();
    var learned = pool.filter(function (w) { var it = DB.items[w.id]; return it && it.reps > 0; });
    var src = learned.length >= n ? learned.slice() : pool.slice();
    return shuffle(src).slice(0, n);
  }
  function startChoiceQuiz() {
    var qs = pickQuizWords(10);
    var allSyn = WORDS.filter(function (w) { return w.s && w.s.length; });
    var q = qs.map(function (w) {
      var correct = w.s[rnd(w.s.length)];
      var opts = [correct], used = {};
      used[correct.toLowerCase()] = 1;
      w.s.forEach(function (x) { used[x.toLowerCase()] = 1; });
      var guard = 0;
      while (opts.length < 4 && guard++ < 200) {
        var o = allSyn[rnd(allSyn.length)];
        if (o.id === w.id) continue;
        var cand = o.s[rnd(o.s.length)];
        if (!cand || used[cand.toLowerCase()]) continue;
        used[cand.toLowerCase()] = 1;
        opts.push(cand);
      }
      return { w: w, correct: correct, opts: shuffle(opts) };
    });
    SESS = { type: 'choice', q: q, i: 0, right: 0, wrongIds: [] };
    openSheet('同义四选一');
    renderChoiceQuiz();
  }
  function renderChoiceQuiz() {
    var s = SESS;
    if (s.i >= s.q.length) return finishQuiz('choice');
    var q = s.q[s.i], w = q.w;
    setProg(s.i, s.q.length);
    $('#sheetBody').innerHTML = '<div class="quiz-top"><span>选出 <b>' + esc(w.w) + '</b> 的同义替换</span></div>' +
      '<div class="q-card"><div class="q-word">' + esc(w.w) + '</div>' +
      '<div class="q-sub">' + (w.ipa ? '/' + esc(w.ipa) + '/ ' : '') + '<button class="spk" id="qSpk" style="padding:4px 12px">▶ 听</button></div>' +
      '<div class="opts" id="opts">' + q.opts.map(function (o, k) { return '<button class="opt" data-k="' + k + '">' + String.fromCharCode(65 + k) + '. ' + esc(o) + '</button>'; }).join('') + '</div>' +
      '<div class="feedback" id="fb"></div></div>';
    $('#qSpk').addEventListener('click', function () { speak(w.w); });
    $$('#opts .opt').forEach(function (b) {
      b.addEventListener('click', function () { answerChoice(+b.getAttribute('data-k')); });
    });
  }
  function answerChoice(k) {
    var s = SESS, q = s.q[s.i], w = q.w;
    var chosen = q.opts[k];
    var ok = chosen.toLowerCase() === q.correct.toLowerCase();
    var h = hist(); h.qt++;
    if (ok) { h.qc++; s.right++; } else { s.wrongIds.push(w.id); addWrong(w.id); }
    save();
    $$('#opts .opt').forEach(function (b, idx) {
      b.disabled = true;
      if (q.opts[idx].toLowerCase() === q.correct.toLowerCase()) b.classList.add('right');
      else if (idx === k) b.classList.add('wrong');
    });
    var fb = $('#fb');
    fb.className = 'feedback on ' + (ok ? 'right' : 'wrong');
    fb.innerHTML = ok ? '✓ 正确。' + esc(w.w) + ' = ' + esc(q.correct) + '。' + (w.m || '') : '✗ 正确答案是 <b>' + esc(q.correct) + '</b>。<br>' + esc(w.w) + '：' + esc(w.m);
    fb.insertAdjacentHTML('beforeend', '<div style="margin-top:10px;text-align:right"><button class="btn sm" id="nextQ">下一题 ›</button></div>');
    $('#nextQ').addEventListener('click', function () {
      if (!ok) { var wrongOpt = $$('#opts .opt').find(function (b) { return b.classList.contains('wrong'); }); }
      s.i++; renderChoiceQuiz();
    });
  }
  function finishQuiz(type) {
    var s = SESS;
    $('#sheetProg').style.width = '100%';
    $('#sheetCount').textContent = '完成';
    var n = s.q.length, right = s.right, pct = Math.round(right / n * 100);
    var titles = { choice: '同义四选一', spell: '拼写挑战', pchoice: '替换对四选一', fill: '例句填空' };
    var title = titles[type] || '练习';
    var extra = '';
    if (s.wrongIds && s.wrongIds.length) {
      extra = '<div class="muted small" style="margin-top:10px;line-height:1.8;text-align:left">答错的词已进错题本：' +
        s.wrongIds.map(function (id) { return '<b>' + esc((WMAP[id] || PMAP[id]).w || (WMAP[id] || PMAP[id]).q) + '</b>'; }).join('、') + '</div>';
    }
    $('#sheetBody').innerHTML = '<div class="sum"><div class="big">' + pct + '<span style="font-size:18px">%</span></div>' +
      '<div style="font-weight:700;font-size:17px">' + title + ' · 答对 ' + right + ' / ' + n + '</div>' +
      '<div class="muted small" style="margin-top:6px">' + (pct >= 90 ? '很稳，继续保持。' : pct >= 70 ? '基本过关，错题回看一遍。' : '错得有点多，回词库把这几个词再背一轮。') + '</div>' +
      extra +
      '<div class="row" style="gap:10px;margin-top:16px"><button class="btn ghost grow" id="sumAgain">再来一组</button><button class="btn grow" id="sumBack">返回</button></div></div>';
    $('#sumAgain').addEventListener('click', function () {
      if (type === 'choice') startChoiceQuiz(); else if (type === 'spell') startSpellQuiz(); else if (type === 'fill') startFillQuiz(); else startPChoiceQuiz();
    });
    $('#sumBack').addEventListener('click', closeSheet);
  }

  // =====================================================================
  //  练习：同义配对
  // =====================================================================
  function startMatchQuiz() {
    var pool = synPool();
    var ws = shuffle(pool.slice()).slice(0, 5);
    var left = ws.map(function (w, i) { return { k: i, w: w, syn: w.s[rnd(w.s.length)] }; });
    var right = shuffle(left.map(function (x) { return { k: x.k, syn: x.syn }; }));
    SESS = { type: 'match', left: left, right: right, sel: null, done: {}, errs: 0, t0: Date.now(), quizzes: 0 };
    openSheet('同义配对');
    renderMatchQuiz();
  }
  function renderMatchQuiz() {
    var s = SESS;
    var doneN = Object.keys(s.done).length;
    $('#sheetProg').style.width = Math.round(doneN / 5 * 100) + '%';
    $('#sheetCount').textContent = doneN + ' / 5';
    if (doneN >= 5) {
      var sec = Math.round((Date.now() - s.t0) / 1000);
      var h = hist(); h.qt += 5; h.qc += Math.max(0, 5 - s.errs);
      save();
      $('#sheetBody').innerHTML = '<div class="sum"><div class="big">🔗</div><div style="font-weight:700;font-size:17px;margin-top:4px">5 组全部配对成功</div>' +
        '<div class="row-stats"><div><b>' + sec + ' 秒</b><span>用时</span></div><div><b style="color:var(--bad)">' + s.errs + '</b><span>配错次数</span></div></div>' +
        '<div class="row" style="gap:10px;margin-top:16px"><button class="btn ghost grow" id="sumAgain">再来一组</button><button class="btn grow" id="sumBack">返回</button></div></div>';
      $('#sumAgain').addEventListener('click', function () { startMatchQuiz(); });
      $('#sumBack').addEventListener('click', closeSheet);
      return;
    }
    var L = s.left.map(function (x) {
      return '<div class="mitem' + (s.done[x.k] ? ' done' : '') + (s.sel === x.k ? ' sel' : '') + '" data-side="L" data-k="' + x.k + '">' + esc(x.w.w) + '</div>';
    }).join('');
    var R = s.right.map(function (x) {
      return '<div class="mitem' + (s.done[x.k] ? ' done' : '') + '" data-side="R" data-k="' + x.k + '">' + esc(x.syn) + '</div>';
    }).join('');
    $('#sheetBody').innerHTML = '<div class="small muted" style="margin-bottom:10px">左边选单词，右边选它的同义词。点错的会抖一下。</div>' +
      '<div class="match-wrap"><div class="mcol" id="colL">' + L + '</div><div class="mcol" id="colR">' + R + '</div></div>';
    $$('#sheetBody .mitem').forEach(function (el) {
      el.addEventListener('click', function () {
        var side = el.getAttribute('data-side'), k = +el.getAttribute('data-k');
        if (s.done[k]) return;
        if (side === 'L') { s.sel = (s.sel === k ? null : k); renderMatchQuiz(); }
        else {
          if (s.sel === null) return;
          if (s.sel === k) { s.done[k] = 1; s.sel = null; renderMatchQuiz(); }
          else {
            s.errs++; s.sel = null;
            renderMatchQuiz();
            var bads = $$('#sheetBody .mitem').filter(function (e) { return e.getAttribute('data-k') === '' + k || false; });
            // 对刚才点击的右项加抖动
            var clicked = $$('#colR .mitem')[s.right.findIndex(function (x) { return x.k === k; })];
            if (clicked) { clicked.classList.add('bad'); setTimeout(function () { clicked && clicked.classList.remove('bad'); }, 320); }
          }
        }
      });
    });
  }

  // =====================================================================
  //  练习：拼写挑战
  // =====================================================================
  function startSpellQuiz() {
    var pool = scopedWords().filter(function (w) { return /^[A-Za-z][A-Za-z\-]*$/.test(w.w); });
    var learned = pool.filter(function (w) { var it = DB.items[w.id]; return it && it.reps > 0; });
    var src = learned.length >= 10 ? learned : pool;
    var qs = shuffle(src.slice()).slice(0, 10).map(function (w) { return { w: w }; });
    SESS = { type: 'spell', q: qs, i: 0, right: 0, wrongIds: [], answered: false };
    openSheet('拼写挑战');
    renderSpell();
  }
  function renderSpell() {
    var s = SESS;
    if (s.i >= s.q.length) return finishQuiz('spell');
    var q = s.q[s.i], w = q.w, a = s.answered;
    setProg(s.i, s.q.length);
    $('#sheetBody').innerHTML = '<div class="q-card"><div class="q-title">看释义和音标，拼出这个单词</div>' +
      '<div style="font-size:19px;font-weight:650;margin-top:10px">' + esc(w.m) + '</div>' +
      '<div class="q-sub">' + (w.ipa ? '/' + esc(w.ipa) + '/' : '') + ' <button class="spk" id="qSpk" style="padding:4px 12px">▶ 听发音</button></div>' +
      '<input class="spell-input" id="spellInput" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="在这里输入英文单词">' +
      '<div style="margin-top:12px"><button class="btn block" id="spellSubmit">' + (a ? '下一题 ›' : '确认提交') + '</button></div>' +
      '<div class="feedback" id="fb"></div></div>';
    var inp = $('#spellInput');
    $('#qSpk').addEventListener('click', function () { speak(w.w); });
    if (a) {
      inp.value = q.given || '';
      inp.disabled = true;
      inp.classList.add(q.ok ? 'ok' : 'bad');
      var fb = $('#fb'); fb.className = 'feedback on ' + (q.ok ? 'right' : 'wrong');
      fb.innerHTML = q.ok ? '✓ 拼写正确：<b>' + esc(w.w) + '</b>' : '✗ 正确拼写是 <b>' + esc(w.w) + '</b>，你写的是 ' + esc(q.given || '（空）');
      $('#spellSubmit').addEventListener('click', function () { s.i++; renderSpell(); });
      $('#spellSubmit').focus && $('#spellSubmit').focus();
    } else {
      $('#spellSubmit').addEventListener('click', function () { submitSpell(); });
      inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') submitSpell(); });
      setTimeout(function () { try { inp.focus(); } catch (e) { } }, 80);
    }
  }
  function submitSpell() {
    var s = SESS, q = s.q[s.i], w = q.w;
    var inp = $('#spellInput');
    var val = inp.value.trim();
    q.given = val;
    q.ok = val.toLowerCase().replace(/\s+/g, ' ') === w.w.toLowerCase();
    var h = hist(); h.qt++;
    if (q.ok) { h.qc++; s.right++; } else { s.wrongIds.push(w.id); addWrong(w.id); }
    save();
    renderSpell();
  }

  // =====================================================================
  //  练习：替换对四选一
  // =====================================================================
  function startPChoiceQuiz() {
    var pool = PAIRS.filter(function (p) { return p.p.length <= 60 && p.q.length <= 60; });
    var qs = shuffle(pool.slice()).slice(0, 10).map(function (p) {
      var opts = [p.p], used = {}; used[p.p.toLowerCase()] = 1;
      var guard = 0;
      while (opts.length < 4 && guard++ < 200) {
        var o = PAIRS[rnd(PAIRS.length)];
        if (!o || o.p.toLowerCase() === o.q.toLowerCase()) continue;
        if (used[o.p.toLowerCase()]) continue;
        if (o.ty !== p.ty && rnd(2) === 0) continue;
        used[o.p.toLowerCase()] = 1; opts.push(o.p);
      }
      return { p: p, opts: shuffle(opts) };
    });
    SESS = { type: 'pchoice', q: qs, i: 0, right: 0, wrongIds: [] };
    openSheet('替换对四选一');
    renderPChoice();
  }
  function renderPChoice() {
    var s = SESS;
    if (s.i >= s.q.length) return finishQuiz('pchoice');
    var q = s.q[s.i], p = q.p;
    setProg(s.i, s.q.length);
    $('#sheetBody').innerHTML = '<div class="quiz-top">' + pairMeta(p) + '</div>' +
      '<div class="q-card"><div class="q-title">题目中的表达是</div>' +
      '<div class="q-word" style="font-size:24px;margin-top:6px">' + esc(p.q) + '</div>' +
      '<div class="q-sub" style="margin-top:14px">它在原文中被换成了哪一个？</div>' +
      '<div class="opts" id="opts">' + q.opts.map(function (o, k) { return '<button class="opt" data-k="' + k + '">' + String.fromCharCode(65 + k) + '. ' + esc(o) + '</button>'; }).join('') + '</div>' +
      '<div class="feedback" id="fb"></div></div>';
    $$('#opts .opt').forEach(function (b) {
      b.addEventListener('click', function () { answerPChoice(+b.getAttribute('data-k')); });
    });
  }
  function answerPChoice(k) {
    var s = SESS, q = s.q[s.i], p = q.p;
    var ok = q.opts[k].toLowerCase() === p.p.toLowerCase();
    var h = hist(); h.qt++;
    if (ok) { h.qc++; s.right++; } else { s.wrongIds.push(p.id); addWrong(p.id); }
    save();
    $$('#opts .opt').forEach(function (b, idx) {
      b.disabled = true;
      if (q.opts[idx].toLowerCase() === p.p.toLowerCase()) b.classList.add('right');
      else if (idx === k) b.classList.add('wrong');
    });
    var fb = $('#fb');
    fb.className = 'feedback on ' + (ok ? 'right' : 'wrong');
    fb.innerHTML = (ok ? '✓ 正确：' : '✗ 正确答案是 <b>' + esc(p.p) + '</b>：') + esc(p.q) + ' ↔ ' + esc(p.p);
    fb.insertAdjacentHTML('beforeend', '<div style="margin-top:10px;text-align:right"><button class="btn sm" id="nextQ">下一题 ›</button></div>');
    $('#nextQ').addEventListener('click', function () { s.i++; renderPChoice(); });
  }

  // =====================================================================
  //  练习：例句填空
  // =====================================================================
  function escRe(s) { return String(s == null ? '' : s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function levDist(a, b, max) {
    if (a === b) return 0;
    var la = a.length, lb = b.length;
    if (Math.abs(la - lb) > max) return max + 1;
    var prev = [], cur = [];
    for (var j = 0; j <= lb; j++) prev[j] = j;
    for (var i = 1; i <= la; i++) {
      cur[0] = i; var mr = cur[0];
      for (var j = 1; j <= lb; j++) {
        var c = a[i - 1] === b[j - 1] ? 0 : 1;
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + c);
        if (cur[j] < mr) mr = cur[j];
      }
      if (mr > max) return max + 1;
      var t = prev; prev = cur; cur = t;
    }
    return prev[lb];
  }
  function commonPrefix(a, b) { var n = 0, m = Math.min(a.length, b.length); while (n < m && a[n] === b[n]) n++; return n; }
  function commonSuffix(a, b) { var n = 0, la = a.length, lb = b.length; while (n < la && n < lb && a[la - 1 - n] === b[lb - 1 - n]) n++; return n; }
  function wholeWordRe(w) { return new RegExp('(^|[^A-Za-z])' + escRe(w) + '(?=[^A-Za-z]|$)', 'i'); }
  function hasWholeWord(sen, w) { return wholeWordRe(w).test(sen); }
  function countWhole(sen, w) {
    var m = sen.match(new RegExp('(^|[^A-Za-z])' + escRe(w) + '(?=[^A-Za-z]|$)', 'gi'));
    return m ? m.length : 0;
  }
  function blankWord(sen, w) {
    var re = wholeWordRe(w);
    return re.test(sen) ? sen.replace(re, '$1@@BLANK@@') : null;
  }
  var FILL_POOL = null;
  function fillWordList() {
    if (!FILL_POOL) {
      FILL_POOL = [];
      WORDS.forEach(function (w) { if (/^[a-z]+$/i.test(w.w)) FILL_POOL.push(w); });
    }
    return FILL_POOL;
  }
  function fillPool() {
    return scopedWords().filter(function (w) {
      if (!/^[a-z]+$/i.test(w.w)) return false;
      if (!w.ex || !w.ex.length) return false;
      return w.ex.some(function (x) { return hasWholeWord(x[0], w.w); });
    });
  }
  function bestFillExample(w) {
    var exs = (w.ex || []).filter(function (x) { return hasWholeWord(x[0], w.w); });
    if (!exs.length) return null;
    var once = exs.filter(function (x) { return countWhole(x[0], w.w) === 1; });
    var pool = once.length ? once : exs;
    pool.sort(function (a, b) { return a[0].length - b[0].length; });
    return pool[0];
  }
  function pickDistractors(target, synSet, used) {
    var list = fillWordList();
    var cands = [];
    for (var i = 0; i < list.length; i++) {
      var ow = list[i].w.toLowerCase();
      if (ow === target || used[ow] || synSet[ow]) continue;
      var ld = Math.abs(ow.length - target.length);
      if (ld > 2) continue;
      var d = levDist(target, ow, 4);
      if (d < 1 || d > 4) continue;
      var pf = commonPrefix(target, ow), sf = commonSuffix(target, ow);
      // 迷惑性：编辑距离近，或共享较长前缀/后缀（如 principal/principle、stationary/stationery）
      if (d > 3 && pf < 3 && sf < 3) continue;
      cands.push({ w: list[i].w, score: d * 1000 + ld * 120 - pf * 6 - sf * 6 });
    }
    cands.sort(function (a, b) { return a.score - b.score; });
    var top = shuffle(cands.slice(0, 10));
    var out = [], seen = {}; seen[target] = 1;
    for (var j = 0; j < top.length && out.length < 3; j++) {
      var ol = top[j].w.toLowerCase();
      if (seen[ol]) continue;
      seen[ol] = 1; used[ol] = 1; out.push(top[j].w);
    }
    if (out.length < 3) {
      var rest = shuffle(list.slice());
      for (var k = 0; k < rest.length && out.length < 3; k++) {
        var ol2 = rest[k].w.toLowerCase();
        if (ol2 === target || seen[ol2] || synSet[ol2]) continue;
        seen[ol2] = 1; used[ol2] = 1; out.push(rest[k].w);
      }
    }
    return out;
  }
  function startFillQuiz() {
    var pool = fillPool();
    var learned = pool.filter(function (w) { var it = DB.items[w.id]; return it && it.reps > 0; });
    var src = learned.length >= 10 ? learned : pool;
    var qs = shuffle(src.slice()).slice(0, 10).map(function (w) {
      var ex = bestFillExample(w);
      if (!ex) return null;
      var target = w.w.toLowerCase();
      var synSet = {};
      (w.s || []).forEach(function (x) { synSet[x.toLowerCase()] = 1; });
      var used = {}; used[target] = 1;
      var opts = [w.w].concat(pickDistractors(target, synSet, used));
      return { w: w, blanked: blankWord(ex[0], w.w) || ex[0], en: ex[0], zh: ex[1] || '', correct: w.w, opts: shuffle(opts) };
    }).filter(Boolean);
    SESS = { type: 'fill', q: qs, i: 0, right: 0, wrongIds: [] };
    openSheet('例句填空');
    renderFillQuiz();
  }
  function renderFillQuiz() {
    var s = SESS;
    if (s.i >= s.q.length) return finishQuiz('fill');
    var q = s.q[s.i], w = q.w;
    setProg(s.i, s.q.length);
    var senHtml = esc(q.blanked).replace(/@@BLANK@@/g, '<span class="fill-blank"></span>');
    $('#sheetBody').innerHTML = '<div class="quiz-top"><span>选出能填入空格的单词</span></div>' +
      '<div class="q-card">' +
      '<div class="q-fill-sen">' + senHtml + '</div>' +
      '<div class="q-fill-zh">' + esc(q.zh) + '</div>' +
      '<div style="margin-top:10px"><button class="spk" id="qSpk">▶ 听整句</button></div>' +
      '<div class="opts" id="opts">' + q.opts.map(function (o, k) { return '<button class="opt" data-k="' + k + '">' + String.fromCharCode(65 + k) + '. ' + esc(o) + '</button>'; }).join('') + '</div>' +
      '<div class="feedback" id="fb"></div></div>';
    $('#qSpk').addEventListener('click', function () { speak(q.en); });
    $$('#opts .opt').forEach(function (b) {
      b.addEventListener('click', function () { answerFill(+b.getAttribute('data-k')); });
    });
  }
  function answerFill(k) {
    var s = SESS, q = s.q[s.i], w = q.w;
    var chosen = q.opts[k];
    var ok = chosen.toLowerCase() === q.correct.toLowerCase();
    var h = hist(); h.qt++;
    if (ok) { h.qc++; s.right++; } else { s.wrongIds.push(w.id); addWrong(w.id); }
    save();
    $$('#opts .opt').forEach(function (b, idx) {
      b.disabled = true;
      if (q.opts[idx].toLowerCase() === q.correct.toLowerCase()) b.classList.add('right');
      else if (idx === k) b.classList.add('wrong');
    });
    var fb = $('#fb');
    fb.className = 'feedback on ' + (ok ? 'right' : 'wrong');
    fb.innerHTML = (ok ? '✓ 正确。' : '✗ 正确答案是 <b>' + esc(q.correct) + '</b>。<br>') + esc(q.en) + '<br><span class="muted">' + esc(q.zh) + '</span>';
    fb.insertAdjacentHTML('beforeend', '<div style="margin-top:10px;text-align:right"><button class="btn sm" id="nextQ">下一题 ›</button></div>');
    $('#nextQ').addEventListener('click', function () { s.i++; renderFillQuiz(); });
  }

  // ---------- 练习页 ----------
  function startMode(mode) {
    if (mode === 'choice') startChoiceQuiz();
    else if (mode === 'match') startMatchQuiz();
    else if (mode === 'spell') startSpellQuiz();
    else if (mode === 'pchoice') startPChoiceQuiz();
    else if (mode === 'fill') startFillQuiz();
  }
  document.addEventListener('click', function (e) {
    var m = e.target.closest('.mode');
    if (m) startMode(m.getAttribute('data-mode'));
  });
  function renderQuizPage() {
    var wk = Object.keys(DB.wrong).filter(function (id) { return WMAP[id] || PMAP[id]; });
    if (!wk.length) {
      $('#wrongBox').innerHTML = '<div class="muted small" style="padding:4px 2px">还没有错题。练习或背单词时点「不认识」会自动记到这里。</div>';
    } else {
      wk.sort(function (a, b) { return DB.wrong[b] - DB.wrong[a]; });
      var h = wk.slice(0, 12).map(function (id) {
        var cnt = '<span class="badge anti" style="margin-left:6px">错 ' + DB.wrong[id] + ' 次</span>';
        if (WMAP[id]) {
          var w = WMAP[id];
          return '<div class="item" data-word="' + id + '" style="padding:9px 2px"><div class="row"><div class="grow"><div class="w" style="font-size:14px">' + esc(w.w) + cnt + '</div><div class="m">' + esc(w.m) + '</div><div class="syn">' + esc(w.s.join(', ')) + '</div></div><div class="arrow">›</div></div></div>';
        }
        var p = PMAP[id];
        return '<div class="item" data-pair="' + id + '" style="padding:9px 2px"><div class="row"><div class="grow"><div class="pairq" style="font-size:14px">' + esc(p.q) + cnt + '</div><div class="pairp">↔ ' + esc(p.p) + '</div></div><div class="arrow">›</div></div></div>';
      }).join('');
      var dwrN = dueWrong().length;
      h += '<div style="padding:10px 2px 2px;display:flex;gap:8px;flex-wrap:wrap;align-items:center"><span class="muted small" style="flex:1">共 ' + wk.length + ' 个错题</span><button class="btn sm" id="startWrongBtn">错词复习' + (dwrN ? ' (' + dwrN + ')' : '') + '</button><button class="btn plain sm" id="clearWrong">清空错题本</button></div>';
      $('#wrongBox').innerHTML = h;
      $('#startWrongBtn').addEventListener('click', function () { startWrongReview(); });
      $('#clearWrong').addEventListener('click', function () {
        if (confirm('清空错题本（同时清空错词复习计划）？')) { DB.wrong = {}; DB.review = {}; save(); renderQuizPage(); }
      });
    }
    var h = hist();
    var rows = '';
    ['choice', 'spell', 'pchoice'].forEach(function () { });
    var days = Object.keys(DB.hist).length;
    var qc = 0, qt = 0;
    Object.keys(DB.hist).forEach(function (d) { qc += (DB.hist[d].qc || 0); qt += (DB.hist[d].qt || 0); });
    $('#quizStats').innerHTML = '<div class="kv"><span>累计做题</span><b>' + qt + ' 题</b></div>' +
      '<div class="kv"><span>累计正确率</span><b>' + (qt ? Math.round(qc / qt * 100) + '%' : '—') + '</b></div>' +
      '<div class="kv"><span>今日做题</span><b>' + h.qt + ' 题（对 ' + h.qc + '）</b></div>' +
      '<div class="kv"><span>累计学习天数</span><b>' + days + ' 天</b></div>';
  }

  // =====================================================================
  //  词库
  // =====================================================================
  var wFilter = { ch: 'all', g: 'all', q: '', shown: 80 };
  function wordMatch(w, q) {
    if (!q) return true;
    q = q.toLowerCase();
    return w.w.toLowerCase().indexOf(q) >= 0 || w.m.toLowerCase().indexOf(q) >= 0 ||
      (w.s || []).some(function (s) { return s.toLowerCase().indexOf(q) >= 0; });
  }
  function renderWordFilters() {
    var f = '<button class="fchip' + (wFilter.ch === 'all' ? ' on' : '') + '" data-ch="all">全部 ' + WORDS.length + '</button>';
    CHAPS.forEach(function (c) {
      f += '<button class="fchip' + (wFilter.ch === '' + c.id ? ' on' : '') + '" data-ch="' + c.id + '" title="' + esc(c.name) + '">' + chLabel(c.id) + ' ' + c.n + '</button>';
    });
    f += '<button class="fchip' + (wFilter.ch === 'learned' ? ' on' : '') + '" data-ch="learned">已学</button>';
    $('#wordFilters').innerHTML = f;
    var gbox = $('#wordGroups'); if (!gbox) return;
    var gs = (wFilter.ch !== 'all' && wFilter.ch !== 'learned') ? (GROUPS[wFilter.ch] || GROUPS[+wFilter.ch] || []) : [];
    if (gs.length) {
      gbox.innerHTML = '<button class="fchip' + (wFilter.g === 'all' ? ' on' : '') + '" data-g="all">全部 ' + gs.length + ' 组</button>' +
        gs.map(function (g) { return '<button class="fchip' + (wFilter.g === g ? ' on' : '') + '" data-g="' + esc(g) + '">' + esc(g) + '</button>'; }).join('');
      gbox.style.display = '';
    } else { gbox.innerHTML = ''; gbox.style.display = 'none'; }
  }
  function renderWords() {
    renderWordFilters();
    var list = WORDS.filter(function (w) {
      if (wFilter.ch === 'learned') { var it = DB.items[w.id]; if (!it || !it.reps) return false; }
      else if (wFilter.ch !== 'all' && wordCh(w) !== +wFilter.ch) return false;
      if (wFilter.g !== 'all' && w.g !== wFilter.g) return false;
      return wordMatch(w, wFilter.q);
    });
    $('#wordCount').textContent = '共 ' + list.length + ' 个词条' + (wFilter.q ? '（搜索：' + wFilter.q + '）' : '');
    var show = list.slice(0, wFilter.shown);
    $('#wordList').innerHTML = show.map(function (w) {
      var st = statusOf(w.id);
      var dot = st === 'master' ? '<span class="badge" style="background:#e2f5e9;color:#1a8a53">已掌握</span>' : st === 'new' ? '' : '<span class="badge">已学</span>';
      var synTxt = (w.s && w.s.length) ? '<div class="syn">' + (wordCh(w) === 1 ? '同义：' : '同近义：') + esc(w.s.join(' · ')) + '</div>' : '';
      return '<div class="item" data-word="' + w.id + '"><div class="row"><div class="grow"><div class="w">' + esc(w.w) + (w.ipa ? '<small>/' + esc(w.ipa) + '/</small>' : '') + ' ' + wordBadge(w) + ' ' + dot + '</div>' +
        '<div class="m">' + esc(w.m) + '</div>' + synTxt + '</div><div class="arrow">›</div></div></div>';
    }).join('') || '<div class="empty">没有找到匹配的词</div>';
    $('#wordMoreWrap').innerHTML = list.length > wFilter.shown ? '<button class="btn ghost sm" id="wordMore">加载更多（还有 ' + (list.length - wFilter.shown) + ' 个）</button>' : '';
    var mm = $('#wordMore');
    if (mm) mm.addEventListener('click', function () { wFilter.shown += 120; renderWords(); });
  }
  $('#wordSearch').addEventListener('input', function (e) { wFilter.q = e.target.value.trim(); wFilter.shown = 80; renderWords(); });
  $('#wordFilters').addEventListener('click', function (e) {
    var b = e.target.closest('.fchip'); if (!b) return;
    wFilter.ch = b.getAttribute('data-ch'); wFilter.g = 'all'; wFilter.shown = 80;
    renderWords();
  });
  var wgEl = $('#wordGroups');
  if (wgEl) wgEl.addEventListener('click', function (e) {
    var b = e.target.closest('.fchip'); if (!b) return;
    wFilter.g = b.getAttribute('data-g'); wFilter.shown = 80;
    renderWords();
  });

  // ---------- 单词详情弹窗 ----------
  var modalHist = [];
  function openWordModal(id, si, keepHist) {
    var w = wOf(id);
    if (!w) return;
    if (!keepHist) modalHist = [];
    var it = DB.items[id];
    modalSenseIdx = (typeof si === 'number') ? si : 0;
    var isV = !!w.virtual, rv = w.rvSrc || null;
    var h = '<button class="x" id="mClose">✕</button>';
    if (modalHist.length) {
      var pw = wOf(modalHist[modalHist.length - 1].id);
      h += '<div class="jumpbar"><button class="btn plain sm" id="mBack">← 返回 ' + esc(pw ? pw.w : '上一词') + '</button></div>';
    }
    h += '<div class="hw">' + esc(w.w) + '</div>' +
      '<div class="hsub">' + (w.ipa ? '/' + esc(w.ipa) + '/' : '') + ' <button class="spk" id="mSpk" style="padding:3px 10px;font-size:12px">▶ 听发音</button></div>' +
      '<div style="margin-top:8px">' +
      (rv ? '<span class="badge syn">生词本词条</span>'
        : isV ? '<span class="badge syn">词典补充</span>'
        : wordBadge(w) + (w.star ? ' <span class="badge star">★ 结构考点</span>' : '') + ' <span class="badge s">原书第 ' + w.pg + ' 页</span>') +
      '</div>';
    if (rv) {
      h += '<div class="sec-t">生词本释义</div><div style="font-size:16px;font-weight:600">' + esc(w.m || '（未填写释义）') + '</div>';
      if (rv.ctx) h += '<div class="sec-t">原文语境</div><div class="rv-ctxbox">' + esc(rv.ctx) + '</div>';
      if (rv.srcTitle || rv.srcUrl) {
        h += '<div class="sec-t">来源文章</div><div class="small muted">' +
          (rv.srcUrl ? '<a href="' + esc(rv.srcUrl) + '" target="_blank" rel="noopener" style="color:var(--accent-ink)">' + esc(rv.srcTitle || rv.srcUrl) + '</a>' : esc(rv.srcTitle)) + '</div>';
      }
      h += '<div class="rv-note">该词暂未收录于 538 词库与词典补充，以上释义与语境来自生词本记录。</div>';
    } else if (w.senses && w.senses.length > 1 && w.exS) {
      if (typeof modalSenseIdx !== 'number' || modalSenseIdx < 0 || modalSenseIdx >= w.senses.length) modalSenseIdx = 0;
      var chips2 = '';
      w.senses.forEach(function (g, i) { chips2 += '<button class="senseChip' + (i === modalSenseIdx ? ' on' : '') + '" data-si="' + i + '">' + esc(g) + '</button>'; });
      h += '<div class="sec-t">释义</div><div class="senses">' + chips2 + '</div>';
      var pair2 = (w.exS && w.exS[modalSenseIdx]) || null;
      if (pair2 && pair2[0]) {
        var en2 = pair2[0] || '', zh2 = pair2[1] || '';
        h += '<div class="exs"><div class="exh">例句</div>' +
          '<div class="ex"><div class="exl"><button class="spk exspk" data-say="' + esc(en2) + '" aria-label="朗读例句">▶</button><span class="exen">' + esc(en2) + '</span></div><div class="exzh">' + esc(zh2) + '</div></div>' +
          '<div class="src">例句按义项生成，非原书内容</div></div>';
      }
    } else {
      h += '<div class="sec-t">释义</div><div style="font-size:16px;font-weight:600">' + esc(w.m) + '</div>' +
        (w.ex && w.ex.length ? exHTML(w.ex, 2) : '');
    }
    if (!rv) {
      var synList = isV ? (w.syn || []) : (w.s || []);
      var synTitle = isV ? '词典同近义词' : (wordCh(w) === 1 ? '同义替换（原书）' : '同近义词（有道词典，非原书）');
      h += '<div class="sec-t">' + synTitle + '</div>';
      if (synList.length) {
        var nClick = 0;
        h += '<div class="synwrap modal-syn">' + synList.map(function (x) {
          var t = mkSynTarget(x);
          if (t) { nClick++; return '<span class="s" data-mword="' + esc(t.id) + '" title="点开背这个词" role="button" tabindex="0">' + esc(x) + '</span>'; }
          return '<span class="sd" data-msyn-miss="1" title="词库暂未收录该词">' + esc(x) + '</span>';
        }).join('') + '</div>';
        h += '<div class="synhint" style="text-align:left">' + (nClick ? '点紫底的词可切换词卡；浅色词为词库暂未收录' : '这些词词库暂未收录释义') + '</div>';
      } else {
        h += '<span class="muted small">词典未收录同近义词</span>';
      }
      if (w.ph && w.ph.length) {
        h += '<div class="sec-t">常用短语（有道词典补充，非原书）</div>';
        w.ph.slice(0, 10).forEach(function (p) { var q = phPair(p); h += '<div style="padding:6px 0;border-bottom:1px dashed #efecf7;font-size:13.5px"><b>' + esc(q[0]) + '</b>' + (q[1] ? ' <span class="muted">' + esc(q[1]) + '</span>' : '') + '</div>'; });
      } else {
        h += '<div class="sec-t">常用短语</div><div class="muted small">词典未收录该词的常用短语。</div>';
      }
    }
    if (!isV) {
      h += '<div class="divider"></div><div class="row"><span class="muted small grow">' + (it && it.reps ? '已学 · 复习步 ' + it.st + ' · 下次 ' + it.due : '尚未学习') + '</span>' +
        '<button class="btn sm ' + (it && it.st >= 3 ? 'ghost' : '') + '" id="mMaster">' + (it && it.st >= 3 ? '取消掌握' : '标为已掌握') + '</button></div>';
    }
    $('#modalBox').innerHTML = h;
    $('#modal').classList.add('on');
    $('#mClose').addEventListener('click', closeModal);
    var mb = $('#mBack');
    if (mb) mb.addEventListener('click', function () {
      var prev = modalHist.pop();
      if (prev) openWordModal(prev.id, prev.si, true);
    });
    $('#mSpk').addEventListener('click', function () { speak(w.w); });
    bindExSpeak($('#modalBox'));
    $$('#modalBox .senseChip').forEach(function (b) {
      b.addEventListener('click', function () { openWordModal(id, +b.getAttribute('data-si'), true); });
    });
    $$('#modalBox .modal-syn .s').forEach(function (el) {
      el.addEventListener('click', function (e) {
        e.stopPropagation();
        var t = el.getAttribute('data-mword');
        if (!t) return;
        modalHist.push({ id: id, si: modalSenseIdx });
        openWordModal(t, 0, true);
      });
    });
    $$('#modalBox .modal-syn .sd').forEach(function (el) {
      el.addEventListener('click', function (e) {
        e.stopPropagation();
        toast('「' + el.textContent + '」词典暂未收录释义，暂无词卡');
      });
    });
    var mst = $('#mMaster');
    if (mst) mst.addEventListener('click', function () {
      var cur = DB.items[id];
      if (cur && cur.st >= 3) { cur.st = 1; cur.due = today(); }
      else { var x = ensureItem(id); x.reps = Math.max(x.reps, 1); x.st = 3; x.due = addDays(today(), 7); x.last = x.last || today(); }
      save(); openWordModal(id, modalSenseIdx, true); if (curTab === 'words') renderWords(); if (curTab === 'home') renderHome();
    });
  }
  function openPairModal(id) {
    var p = PMAP[id];
    $('#modalBox').innerHTML = '<button class="x" id="mClose">✕</button>' +
      '<div style="margin-bottom:6px">' + pairMeta(p) + '</div>' +
      '<div class="sec-t">题目中的表达</div><div style="font-size:19px;font-weight:650">' + esc(p.q) + '</div>' +
      '<div class="sec-t">原文中的同义替换</div><div style="font-size:19px;font-weight:650;color:var(--accent-ink)">' + esc(p.p) + '</div>' +
      '<div class="muted small" style="margin-top:12px">该替换对收录于《雅思阅读538考点词真经》第6章 · 剑桥雅思真题 ' + p.cam + ' ' + p.ty + '类 ' + esc(p.ts) + ' 第 ' + p.qn + ' 题' + (p.an ? '（反义替换）' : '') + '</div>';
    $('#modal').classList.add('on');
    $('#mClose').addEventListener('click', closeModal);
  }
  function closeModal() { $('#modal').classList.remove('on'); modalHist = []; }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { if ($('#modal').classList.contains('on')) closeModal(); else if ($('#overlay').classList.contains('on')) closeSheet(); }
    if (e.key === ' ' && SESS && !SESS.revealed && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); var fc = $('#fc'); if (fc) fc.click(); }
  });
  $('#modal').addEventListener('click', function (e) { if (e.target.id === 'modal') closeModal(); });
  document.addEventListener('click', function (e) {
    var w = e.target.closest('[data-word]'); if (w) { openWordModal(w.getAttribute('data-word')); return; }
    var p = e.target.closest('[data-pair]'); if (p) { openPairModal(p.getAttribute('data-pair')); }
  });

  // =====================================================================
  //  替换对列表
  // =====================================================================
  var pFilter = { kind: 'all', cam: 'all', q: '', shown: 60 };
  function pairMatch(p) {
    if (pFilter.kind === 'anti') { if (!p.an) return false; }
    else if (pFilter.kind !== 'all' && p.ty !== pFilter.kind) return false;
    if (pFilter.cam !== 'all' && p.cam !== +pFilter.cam) return false;
    if (pFilter.q) {
      var q = pFilter.q.toLowerCase();
      if (p.q.toLowerCase().indexOf(q) < 0 && p.p.toLowerCase().indexOf(q) < 0) return false;
    }
    return true;
  }
  var pairCamsInit = false;
  function renderPairs(reset) {
    if (!pairCamsInit) {
      pairCamsInit = true;
      var cams = [];
      for (var i = 7; i <= 19; i++) cams.push(i);
      $('#pairCam').innerHTML = '<button class="fchip on" data-cam="all">全部真题</button>' + cams.map(function (c) { return '<button class="fchip" data-cam="' + c + '">剑' + c + '</button>'; }).join('');
      $('#pairCam').addEventListener('click', function (e) {
        var b = e.target.closest('.fchip'); if (!b) return;
        pFilter.cam = b.getAttribute('data-cam'); pFilter.shown = 60;
        $$('#pairCam .fchip').forEach(function (x) { x.classList.toggle('on', x === b); });
        renderPairs();
      });
      $('#pairKind').addEventListener('click', function (e) {
        var b = e.target.closest('.fchip'); if (!b) return;
        pFilter.kind = b.getAttribute('data-k'); pFilter.shown = 60;
        $$('#pairKind .fchip').forEach(function (x) { x.classList.toggle('on', x === b); });
        renderPairs();
      });
      $('#pairSearch').addEventListener('input', function (e) { pFilter.q = e.target.value.trim(); pFilter.shown = 60; renderPairs(); });
    }
    if (reset) pFilter.shown = 60;
    var list = PAIRS.filter(pairMatch);
    $('#pairCount').textContent = '共 ' + list.length + ' 对同义替换' + (pFilter.q ? '（搜索：' + pFilter.q + '）' : '');
    var show = list.slice(0, pFilter.shown);
    $('#pairList').innerHTML = show.map(function (p) {
      return '<div class="item" data-pair="' + p.id + '"><div class="meta">' + pairMeta(p) + '</div>' +
        '<div class="pairq" style="margin-top:5px">' + esc(p.q) + '</div><div class="pairp">↔ ' + esc(p.p) + '</div></div>';
    }).join('') || '<div class="empty">没有符合条件的替换对</div>';
    $('#pairMoreWrap').innerHTML = list.length > pFilter.shown ? '<button class="btn ghost sm" id="pairMore">加载更多（还有 ' + (list.length - pFilter.shown) + ' 对）</button>' : '';
    var mm = $('#pairMore');
    if (mm) mm.addEventListener('click', function () { pFilter.shown += 100; renderPairs(); });
  }

  // =====================================================================
  //  我的 / 统计
  // =====================================================================
  function renderMe() {
    var learned = learnedWordCount();
    var mastered = WORDS.filter(function (w) { var it = DB.items[w.id]; return it && it.st >= 3; }).length;
    var dueW = dueWords().length, dueP = duePairs().length;
    var pl = PAIRS.filter(function (p) { var it = DB.items[p.id]; return it && it.reps > 0; }).length;
    var h = hist();
    $('#meStats').innerHTML =
      '<div class="kv"><span>考点词 · 已学</span><b>' + learned + ' / ' + WORDS.length + '</b></div>' +
      '<div class="kv"><span>其中已掌握（步长 ≥ 3）</span><b>' + mastered + '</b></div>' +
      '<div class="kv"><span>待复习单词</span><b>' + dueW + '</b></div>' +
      '<div class="kv"><span>替换对 · 已练</span><b>' + pl + ' / ' + PAIRS.length + '</b></div>' +
      '<div class="kv"><span>待复习替换对</span><b>' + dueP + '</b></div>' +
      '<div class="kv"><span>今日学习</span><b>单词 ' + h.w + ' · 替换对 ' + h.p + '</b></div>' +
      '<div class="kv"><span>累计学习天数</span><b>' + Object.keys(DB.hist).length + ' 天</b></div>';
    // 14天柱图
    var days = [], max = 1;
    for (var i = 13; i >= 0; i--) { var d = addDays(today(), -i); var hh = DB.hist[d] || {}; var v = (hh.w || 0) + (hh.p || 0); if (v > max) max = v; days.push([d, v]); }
    $('#chartBars').innerHTML = days.map(function (x) {
      var hpx = 6 + Math.round(x[1] / max * 62);
      var lab = String(+x[0].slice(8));
      return '<div class="bar"><i class="' + (x[1] > 0 ? 'hot' : '') + '" style="height:' + (x[1] > 0 ? hpx : 3) + 'px" title="' + x[0] + '：' + x[1] + '"></i><span>' + lab + '</span></div>';
    }).join('');
    // 掌握度
    var c = { new: 0, learn: 0, due: 0, master: 0 };
    WORDS.forEach(function (w) { c[statusOf(w.id)]++; });
    $('#masterDist').innerHTML =
      '<div class="kv"><span>未学</span><b>' + c['new'] + '</b></div>' +
      '<div class="kv"><span>学习中（1–2 步）</span><b>' + (c['learn'] + c['due']) + '</b></div>' +
      '<div class="kv"><span>已掌握（步长 ≥ 3）</span><b>' + c['master'] + '</b></div>';
    $('#setNewW').value = DB.set.nw;
    $('#setNewP').value = DB.set.np;
    $('#setStreak').textContent = streak();
    var scEl = $('#setScope');
    if (scEl) scEl.textContent = scopeId() === 'all' ? ('全部 ' + WORDS.length + ' 词') : (chName(scopeId()) + '（' + scopedWords().length + ' 词）');
  }
  document.addEventListener('change', function (e) {
    if (e.target.id === 'setNewW') { DB.set.nw = Math.max(5, Math.min(120, +e.target.value || 15)); save(); e.target.value = DB.set.nw; renderHome(); }
    if (e.target.id === 'setNewP') { DB.set.np = Math.max(5, Math.min(150, +e.target.value || 25)); save(); e.target.value = DB.set.np; renderHome(); }
  });
  $('#btnReset').addEventListener('click', function () {
    if (confirm('确定清空全部学习进度？此操作不可恢复。')) {
      DB = { v: 1, set: { nw: 15, np: 25, scope: 'all' }, items: {}, hist: {}, wrong: {}, review: {}, rv: DB.rv || [] };
      save(); renderMe(); renderHome(); renderWords(); renderQuizPage(); renderPairs(true);
    }
  });

  // =====================================================================
  //  阅读生词本（浏览器划词插件同步）
  // =====================================================================
  var RV_COLORS = { yellow: '#ffe066', green: '#a9f0b4', blue: '#a5dbff', pink: '#ffc4de', orange: '#ffcb8f' };
  var rvQuery = '';
  var rvKeyMap = null;

  // 生词本词条解析：先按词库/词典补充精确匹配，再按原形（屈折变化）匹配
  function rvLookup(word) {
    var k = normWord(word);
    if (!k) return null;
    if (!rvKeyMap) {
      rvKeyMap = { lib: {}, extra: {} };
      WORDS.forEach(function (w) { rvKeyMap.lib[normWord(w.w)] = w.id; });
      Object.keys(EXTRAS).forEach(function (e) { var ek = normWord(e); rvKeyMap.extra[ek] = 'x:' + ek; });
    }
    if (rvKeyMap.lib[k]) return { id: rvKeyMap.lib[k], kind: 'lib' };
    if (rvKeyMap.extra[k]) { ensureXWord(k); return { id: rvKeyMap.extra[k], kind: 'extra' }; }
    var cs = lemmaCandidates(k);
    for (var i = 0; i < cs.length; i++) {
      if (rvKeyMap.lib[cs[i]]) return { id: rvKeyMap.lib[cs[i]], kind: 'lemma', lemma: cs[i] };
      if (rvKeyMap.extra[cs[i]]) { ensureXWord(cs[i]); return { id: rvKeyMap.extra[cs[i]], kind: 'lemma', lemma: cs[i] }; }
    }
    return null;
  }
  function rvFmtTime(ts) {
    var d = new Date(ts || Date.now());
    return (d.getMonth() + 1) + '月' + d.getDate() + '日';
  }
  function rvFromRow(r) {
    return {
      id: r.id, word: r.word || '', note: r.note || '', ipa: r.ipa || '', color: r.color || 'yellow',
      srcTitle: r.source_title || '', srcUrl: r.source_url || '', srcSite: r.source_site || '',
      ctx: r.context || '', addedAt: r.added_at ? new Date(r.added_at).getTime() : Date.now(), mastered: !!r.mastered
    };
  }
  function rvToRow(v) {
    return {
      id: v.id, word: v.word, note: v.note || '', ipa: v.ipa || '', color: v.color || 'yellow',
      source_title: v.srcTitle || '', source_url: v.srcUrl || '', source_site: v.srcSite || '',
      context: v.ctx || '', added_at: new Date(v.addedAt || Date.now()).toISOString(), mastered: !!v.mastered
    };
  }

  function rvMerge(items) {
    if (!items || !items.length) return 0;
    var map = {}; DB.rv.forEach(function (x) { map[x.id] = x; });
    var n = 0;
    items.forEach(function (it) {
      if (!it || !it.id || !it.word) return;
      var cur = map[it.id];
      if (!cur) { DB.rv.push(it); map[it.id] = it; n++; return; }
      if (!cur.note && it.note) cur.note = it.note;
      if (!cur.ipa && it.ipa) cur.ipa = it.ipa;
      if (!cur.ctx && it.ctx) cur.ctx = it.ctx;
      if (!cur.srcTitle && it.srcTitle) cur.srcTitle = it.srcTitle;
      if (it.color) cur.color = it.color;
      if (it.mastered) cur.mastered = true;
    });
    if (n) save();
    return n;
  }

  function rvPushRows(rows) {
    if (!cloud) return Promise.resolve(false);
    try {
      return cloud.database.from('reading_vocab').upsert(rows).then(function (r) {
        if (r && r.error) { try { console.warn('生词本云同步失败', r.error.message); } catch (e) { } return false; }
        return true;
      }).catch(function () { return false; });
    } catch (e) { return Promise.resolve(false); }
  }

  function rvPull() {
    if (!cloud) return;
    try {
      cloud.database.from('reading_vocab').select('*').order('added_at', { ascending: false }).then(function (r) {
        if (!r || r.error || !r.data) return;
        var cloudItems = r.data.map(rvFromRow);
        rvMerge(cloudItems);
        var cids = {}; r.data.forEach(function (x) { cids[x.id] = 1; });
        var missing = DB.rv.filter(function (x) { return !cids[x.id]; }).map(rvToRow);
        if (missing.length) rvPushRows(missing);
        if (curTab === 'rv') renderRv();
      }).catch(function () { });
    } catch (e) { }
  }

  // 接收插件 content script 通过 postMessage 送来的生词
  window.addEventListener('message', function (e) {
    if (e.source !== window || e.origin !== location.origin) return;
    var m = e.data;
    if (!m || m.channel !== 'iete-vocab-sync' || !Array.isArray(m.items)) return;
    var rows = m.items.filter(function (x) { return x && x.id && x.word; }).map(function (x) {
      return {
        id: String(x.id), word: String(x.word), note: x.note || '', ipa: x.ipa || '', color: x.color || 'yellow',
        source_title: x.source_title || '', source_url: x.source_url || '', source_site: x.source_site || '',
        context: x.context || '', added_at: x.added_at || new Date().toISOString(), mastered: !!x.mastered
      };
    });
    if (!rows.length) return;
    rvMerge(rows.map(rvFromRow));
    if (curTab === 'rv') renderRv();
    rvPushRows(rows).then(function (ok) {
      window.postMessage({ channel: 'iete-vocab-ack', token: m.token, ids: rows.map(function (x) { return x.id; }), cloud: !!ok }, location.origin);
    });
  });

  function renderRv() {
    var list = DB.rv || [];
    var q = rvQuery.trim().toLowerCase();
    var filtered = q ? list.filter(function (x) {
      return (x.word || '').toLowerCase().indexOf(q) >= 0 || (x.note || '').toLowerCase().indexOf(q) >= 0 || (x.srcTitle || '').toLowerCase().indexOf(q) >= 0;
    }) : list.slice();
    var groups = {}, order = [];
    filtered.forEach(function (x) {
      var k = x.srcUrl || 'unknown';
      if (!groups[k]) { groups[k] = { srcUrl: x.srcUrl || '', srcTitle: x.srcTitle || '', srcSite: x.srcSite || '', items: [] }; order.push(k); }
      groups[k].items.push(x);
    });
    order.sort(function (a, b) {
      var ta = Math.max.apply(null, groups[a].items.map(function (x) { return x.addedAt || 0; }));
      var tb = Math.max.apply(null, groups[b].items.map(function (x) { return x.addedAt || 0; }));
      return tb - ta;
    });
    $('#rvCount').textContent = list.length;
    $('#rvSrcCount').textContent = Object.keys(list.reduce(function (m, x) { m[x.srcUrl || 'unknown'] = 1; return m; }, {})).length;
    var html = '';
    order.forEach(function (k) {
      var g = groups[k];
      var host = '';
      try { host = g.srcUrl ? new URL(g.srcUrl).host : ''; } catch (e) { }
      if (!host) host = g.srcSite || '';
      var title = g.srcTitle || host || '未知来源';
      var latest = Math.max.apply(null, g.items.map(function (x) { return x.addedAt || 0; }));
      html += '<div class="rv-grp">';
      html += '<div class="rv-src">' +
        (g.srcUrl ? '<a href="' + esc(g.srcUrl) + '" target="_blank" rel="noopener">' + esc(title) + '</a>' : '<b>' + esc(title) + '</b>') +
        '<div class="rv-meta">' + esc(host) + ' · ' + rvFmtTime(latest) + ' 收词 · ' + g.items.length + ' 词</div></div>';
      g.items.sort(function (a, b) { return (b.addedAt || 0) - (a.addedAt || 0); });
      g.items.forEach(function (x) {
        var rk = rvLookup(x.word), cardId, tag;
        if (rk && rk.kind === 'lib') { cardId = rk.id; tag = '<span class="rv-tag">词库收录</span>'; }
        else if (rk && rk.kind === 'extra') { cardId = rk.id; tag = '<span class="rv-tag">词典补充</span>'; }
        else if (rk && rk.kind === 'lemma') { cardId = rk.id; tag = '<span class="rv-tag">原形 ' + esc(rk.lemma) + '</span>'; }
        else { cardId = 'rv:' + x.id; rvWordOf(x); tag = '<span class="rv-tag rv-tag-raw">生词本释义</span>'; }
        html += '<div class="rv-item">' +
          '<i class="rv-dot" style="background:' + (RV_COLORS[x.color] || RV_COLORS.yellow) + '"></i>' +
          '<div class="rv-main">' +
          '<div class="rv-w">' + '<span class="rv-link" data-word="' + esc(cardId) + '" title="点开查看词卡">' + esc(x.word) + '</span>' +
          (x.ipa ? '<span class="rv-ipa">/' + esc(x.ipa) + '/</span>' : '') +
          tag + '</div>' +
          '<div class="rv-m">' + esc(x.note || '—') + '</div>' +
          (x.ctx ? '<div class="rv-ctx" title="' + esc(x.ctx) + '">…' + esc(x.ctx) + '…</div>' : '') +
          '</div>' +
          '<button class="rv-del" data-rv-del="' + esc(x.id) + '" title="移出生词本">✕</button>' +
          '</div>';
      });
      html += '</div>';
    });
    if (!order.length) {
      html = '<div class="card empty-rv">' + (list.length ? '没有匹配的单词' : '生词本还是空的。<br>装好「雅思阅读划词生词本」Chrome 插件后，在英文网页划词高亮，读完点「结束阅读收词」，单词就会自动出现在这里，并标注来源文章。') + '</div>';
    }
    $('#rvBody').innerHTML = html;
  }

  document.addEventListener('click', function (e) {
    var del = e.target.closest && e.target.closest('[data-rv-del]');
    if (del) {
      var id = del.getAttribute('data-rv-del');
      DB.rv = (DB.rv || []).filter(function (x) { return x.id !== id; });
      save(); renderRv();
      if (cloud) { try { cloud.database.from('reading_vocab').delete().eq('id', id).then(function () { }).catch(function () { }); } catch (err) { } }
    }
  });

  var rvInit = false;
  function initRv() {
    if (rvInit) return; rvInit = true;
    var s = $('#rvSearch');
    if (s) s.addEventListener('input', function (e) { rvQuery = e.target.value || ''; renderRv(); });
    var c = $('#rvClear');
    if (c) c.addEventListener('click', function () {
      if (!DB.rv || !DB.rv.length) return;
      if (!confirm('清空阅读生词本（共 ' + DB.rv.length + ' 词）？此操作会同时删除云端记录，不可恢复。')) return;
      var ids = DB.rv.map(function (x) { return x.id; });
      DB.rv = []; save(); renderRv();
      if (cloud) { try { cloud.database.from('reading_vocab').delete().in('id', ids).then(function () { }).catch(function () { }); } catch (e) { } }
    });
    rvPull();
  }

  // ---------- 初始化 ----------
  initCloud();
  initRv();
  renderHome();
  renderWords();
  renderQuizPage();
  // 词库懒加载：首次进入时如果没有数据异常
  if (!WORDS.length || !PAIRS.length) {
    document.body.insertAdjacentHTML('beforeend', '<div style="position:fixed;left:0;right:0;bottom:70px;text-align:center;color:#d64545;font-size:13px">数据未加载，请确认 data.js 与 index.html 同目录</div>');
  }
})();

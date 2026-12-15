/* Подключается обычным <script> (без ES-модулей), чтобы игра работала
   и на статическом хостинге, и при открытии файла напрямую. */
(function () {
'use strict';

const { CHAPTERS, TIPS, SCHOOL, IMG } = window.IA.data;
const { SPRITE, icon, portrait, scene } = window.IA.assets;

/* ============================================================
   Состояние и прогресс
   ============================================================ */

const STORE_KEY = 'ia-safety-v2';

/* localStorage может быть недоступен (например, при открытии файла напрямую
   или в приватном режиме) — тогда игра просто не сохраняет прогресс. */
const storage = {
  get(key) {
    try { return localStorage.getItem(key); } catch { return null; }
  },
  set(key, value) {
    try { localStorage.setItem(key, value); } catch { /* недоступно — молча пропускаем */ }
  },
};
const defaultState = () => ({ progress: {}, totalScore: 0 });

let state = loadState();

function loadState() {
  try {
    const raw = storage.get(STORE_KEY);
    return raw ? { ...defaultState(), ...JSON.parse(raw) } : defaultState();
  } catch { return defaultState(); }
}
function saveState() {
  storage.set(STORE_KEY, JSON.stringify(state));
}

const isDone = (id) => Boolean(state.progress[id]?.done);
const totalTasks = CHAPTERS.reduce((n, c) => n + c.tasks.length, 0);

function shieldPercent() {
  const correct = CHAPTERS.reduce((n, c) => n + (state.progress[c.id]?.best || 0), 0);
  return Math.round((correct / totalTasks) * 100);
}
function chapterUnlocked(index) {
  const ch = CHAPTERS[index];
  if (!ch) return false;
  if (ch.boss) return CHAPTERS.filter((c) => !c.boss).every((c) => isDone(c.id));
  return true;
}

let session = null;

/* ============================================================
   Утилиты DOM
   ============================================================ */

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const screens = {
  cover: $('#screen-cover'),
  map: $('#screen-map'),
  story: $('#screen-story'),
  task: $('#screen-task'),
  result: $('#screen-result'),
  final: $('#screen-final'),
};

function show(name) {
  Object.entries(screens).forEach(([k, el]) => { el.hidden = k !== name; });
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

const hud = $('#hud');
function setHud({ chapter, step, total, score, lives } = {}) {
  hud.hidden = false;
  if (chapter != null) $('#hud-chapter').textContent = chapter;
  if (step != null && total) $('#hud-fill').style.width = `${(step / total) * 100}%`;
  if (score != null) $('#hud-score').innerHTML = `${icon('star')}<b>${score}</b>`;
  const livesEl = $('#hud-lives');
  if (lives == null) {
    livesEl.hidden = true;
  } else {
    livesEl.hidden = false;
    livesEl.innerHTML = Array.from({ length: 3 }, (_, i) =>
      icon('heart', i < lives ? 'life on' : 'life')).join('');
  }
}

let toastTimer;
function toast(text) {
  const el = $('#toast');
  el.textContent = text;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 2000);
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/* ============================================================
   Звук (WebAudio, без файлов)
   ============================================================ */

const audio = {
  ctx: null,
  on: storage.get('ia-sound') !== 'off',
  ensure() {
    if (!this.on) return null;
    try {
      if (!this.ctx) this.ctx = new (window.AudioContext || window.webkitAudioContext)();
      if (this.ctx.state === 'suspended') this.ctx.resume();
      return this.ctx;
    } catch { return null; }
  },
  tone(freq, start, dur, type = 'sine', gain = 0.05) {
    const ctx = this.ensure();
    if (!ctx) return;
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, ctx.currentTime + start);
    g.gain.setValueAtTime(0, ctx.currentTime + start);
    g.gain.linearRampToValueAtTime(gain, ctx.currentTime + start + 0.015);
    g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + start + dur);
    osc.connect(g).connect(ctx.destination);
    osc.start(ctx.currentTime + start);
    osc.stop(ctx.currentTime + start + dur + 0.02);
  },
  click() { this.tone(520, 0, 0.07, 'triangle', 0.03); },
  ok() { this.tone(660, 0, 0.12, 'sine', 0.05); this.tone(880, 0.09, 0.16, 'sine', 0.045); this.tone(1180, 0.19, 0.22, 'sine', 0.035); },
  bad() { this.tone(240, 0, 0.16, 'sawtooth', 0.035); this.tone(180, 0.12, 0.22, 'sawtooth', 0.03); },
  ping() { this.tone(760, 0, 0.09, 'sine', 0.03); this.tone(1020, 0.08, 0.12, 'sine', 0.025); },
  ring() { this.tone(440, 0, 0.25, 'sine', 0.035); this.tone(520, 0.28, 0.25, 'sine', 0.03); },
};

function soundToggleUI() {
  const btn = $('#btn-sound');
  if (!btn) return;
  btn.innerHTML = `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><use href="#ic-${audio.on ? 'sound-on' : 'sound-off'}"/></svg>`;
  btn.setAttribute('aria-pressed', String(audio.on));
  btn.title = audio.on ? 'Выключить звук' : 'Включить звук';
}

function accentVars(accent) {
  const map = {
    mint: ['var(--mint)', 'var(--mint-l)'],
    lilac: ['var(--lilac)', 'var(--lilac-l)'],
    sky: ['var(--sky)', 'var(--sky-l)'],
    peach: ['var(--peach)', 'var(--peach-l)'],
    rose: ['var(--rose)', 'var(--rose-l)'],
    violet: ['var(--violet)', 'var(--violet-l)'],
  };
  const [c, cl] = map[accent] || map.mint;
  return `--c:${c};--cl:${cl}`;
}

/* ============================================================
   Заставка
   ============================================================ */

function renderCover() {
  const started = Object.keys(state.progress).length > 0;
  $('#btn-continue').hidden = !started;
  $('#btn-start').innerHTML = `${started ? 'Начать заново' : 'Играть'}${icon('chevron', 'btn-chev')}`;
  hud.hidden = true;
  show('cover');
}

/* ============================================================
   Карта миссий
   ============================================================ */

function renderMap() {
  hud.hidden = true;
  const grid = $('#map-grid');
  grid.innerHTML = '';

  CHAPTERS.forEach((ch, i) => {
    const unlocked = chapterUnlocked(i);
    const done = isDone(ch.id);
    const card = document.createElement('button');
    card.type = 'button';
    card.className = `map-card ${done ? 'done' : ''} ${unlocked ? '' : 'locked'} ${ch.boss ? 'boss' : ''}`;
    card.style.cssText = accentVars(ch.accent);
    card.disabled = !unlocked;
    card.setAttribute('aria-label', `${ch.title}. ${done ? 'Пройдено' : unlocked ? 'Открыто' : 'Закрыто'}`);

    const status = done ? 'пройдено' : unlocked ? (ch.boss ? 'финал' : 'открыто') : 'закрыто';
    card.innerHTML = `
      <div class="map-thumb">
        <div class="map-art">${scene(ch.scene, ch.title)}</div>
        <span class="mc-num">${ch.boss ? '<img src="' + IMG.villain + '" alt="" class="mc-fox">' : ch.number}</span>
        <span class="mc-status">${done ? icon('check', 'status-ico') + 'пройдено' : unlocked ? status : icon('lock', 'status-ico') + 'закрыто'}</span>
        ${unlocked ? '' : '<div class="lock-overlay"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><use href="#ic-lock"/></svg></div>'}
      </div>
      <div class="map-body">
        <h3>${ch.title}</h3>
        <p class="mc-sub">${ch.subtitle}</p>
        <span class="mc-score">${done
          ? `Лучший результат: ${state.progress[ch.id].best} из ${ch.tasks.length}`
          : `${ch.tasks.length} задани${ch.tasks.length === 1 ? 'е' : ch.tasks.length < 5 ? 'я' : 'й'}`}</span>
      </div>`;
    card.addEventListener('click', () => startChapter(i));
    grid.appendChild(card);
  });

  const pct = shieldPercent();
  $('#shield-fill').style.width = `${pct}%`;
  $('#shield-label').textContent = `${pct}%`;
  $('#btn-reset').hidden = Object.keys(state.progress).length === 0;
  show('map');
}

/* ============================================================
   История главы
   ============================================================ */

let storyIdx = 0;
let storyChapter = null;

function startChapter(index) {
  const ch = CHAPTERS[index];
  session = { chapterIndex: index, chapter: ch, index: 0, correct: 0, score: 0, lives: ch.boss ? 3 : null };
  storyIdx = 0;
  storyChapter = ch;
  resetStoryArt();
  show('story');
  setHud({
    chapter: `${ch.boss ? 'Финал' : `Миссия ${ch.number}`} · ${ch.title}`,
    step: 0, total: ch.tasks.length, score: session.score, lives: ch.boss ? session.lives : null,
  });
  renderStoryLine();
}

function resetStoryArt() {
  const art = $('#story-art');
  art.dataset.scene = '';
  art.innerHTML = '';
}

function faceBySpeaker(line) {
  const t = line.text;
  if (/😢|обид|груст|смешн/.test(t)) return 'sad';
  if (/\?/.test(t)) return 'worried';
  if (/!/.test(t)) return 'happy';
  return 'neutral';
}

function renderStoryLine() {
  const ch = storyChapter;
  const line = ch.story[storyIdx];
  const villain = line.speaker.includes('Лис');

  $('.story-card').classList.toggle('is-villain', villain);
  const portraitEl = $('#story-portrait');
  portraitEl.classList.toggle('villain', villain);
  portraitEl.innerHTML = villain ? portrait(IMG.villain, line.speaker) : portrait(IMG.hero, line.speaker);

  const art = $('#story-art');
  if (art.dataset.scene !== ch.scene) {
    art.dataset.scene = ch.scene;
    art.innerHTML = scene(ch.scene, ch.title);
  }

  $('#story-speaker').textContent = line.speaker;
  const textEl = $('#story-text');
  textEl.textContent = line.text;
  textEl.style.animation = 'none';
  void textEl.offsetWidth;
  textEl.style.animation = 'fadeUp .3s both';

  const nextBtn = $('#btn-story-next');
  const last = storyIdx === ch.story.length - 1;
  nextBtn.innerHTML = icon(last ? 'check' : 'chevron', 'story-next-ico');
  nextBtn.setAttribute('aria-label', last ? 'Перейти к заданию' : 'Следующая реплика');
  nextBtn.title = last ? 'К заданию' : 'Дальше';
}

function nextStoryLine() {
  if (!storyChapter) return;
  storyIdx += 1;
  if (storyIdx < storyChapter.story.length) renderStoryLine();
  else renderTask();
}

/* ============================================================
   Рендер задания
   ============================================================ */

function currentTask() { return session.chapter.tasks[session.index]; }

const TYPE_LABEL = {
  choice: 'Выбор ответа', password: 'Практика', inbox: 'Почта',
  chat: 'Переписка', call: 'Звонок', audit: 'Мой профиль',
};

function renderTask() {
  const ch = session.chapter;
  const task = currentTask();

  setHud({
    chapter: `${ch.boss ? 'Финал' : `Миссия ${ch.number}`} · ${ch.title}`,
    step: session.index, total: ch.tasks.length,
    score: session.score, lives: session.lives,
  });

  $('#task-count').textContent = `Задание ${session.index + 1} из ${ch.tasks.length}`;
  $('#task-type').textContent = TYPE_LABEL[task.type] || 'Задание';
  $('#task-title').textContent = task.title;

  const qEl = $('#task-question');
  qEl.textContent = task.question || '';
  qEl.hidden = !task.question;

  const body = $('#task-body');
  body.innerHTML = '';

  const fb = $('#task-feedback');
  fb.hidden = true;
  fb.className = 'task-feedback';

  const check = $('#btn-check');
  check.hidden = true;
  check.disabled = false;
  check.onclick = null;
  $('#btn-next').hidden = true;

  ({ choice: buildChoice, password: buildPassword, inbox: buildInbox, chat: buildChat, call: buildCall, audit: buildAudit })[task.type]?.(task, body);

  show('task');
}

/* базовый конструктор варианта с иконкой */
function makeOption({ text, iconName, tint, buildIcon }) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'option';
  const ic = document.createElement('span');
  ic.className = 'opt-icon';
  if (tint) ic.style.setProperty('--tint', tint);
  ic.innerHTML = icon(iconName || 'sparkle');
  const label = document.createElement('span');
  label.textContent = text;
  btn.append(ic, label);
  return btn;
}

/* ── выбор варианта ── */
function buildChoice(task, body) {
  const list = document.createElement('div');
  list.className = 'options grid2';

  task.options.forEach((opt) => {
    const btn = makeOption({ text: opt.text, iconName: opt.icon });
    btn.addEventListener('click', () => {
      if (list.dataset.locked) return;
      list.dataset.locked = '1';
      [...list.children].forEach((el, j) => {
        el.classList.add('locked');
        if (task.options[j].correct) el.classList.add('correct');
      });
      if (!opt.correct) btn.classList.add('wrong');
      const right = task.options.find((o) => o.correct);
      const msg = opt.correct ? opt.feedback : `${opt.feedback} Верный ответ: «${right.text}». ${right.feedback}`;
      finishTask(Boolean(opt.correct), msg);
    });
    list.appendChild(btn);
  });
  body.appendChild(list);
}

/* ── почта ── */
function buildInbox(task, body) {
  const wrap = document.createElement('div');
  wrap.className = 'inbox';
  wrap.innerHTML = `
    <div class="inbox-bar">
      <span class="dots"><i></i><i></i><i></i></span>
      <span class="ib-title">${icon('mailbox')} Входящие Иа</span>
      <span class="ib-count">${task.letters.length} писем</span>
    </div>`;

  const judged = new Map();

  task.letters.forEach((letter, idx) => {
    const mail = document.createElement('div');
    mail.className = 'mail';
    mail.innerHTML = `
      <div class="mail-avatar">${icon('envelope')}</div>
      <div class="mail-main">
        <div class="mail-from"><b>${letter.from}</b><span>${letter.email}</span></div>
        <p class="mail-subject">${letter.subject}</p>
        <p class="mail-preview">${letter.body}</p>
        <div class="mail-more" hidden>
          <p class="mail-body">${letter.body}</p>
          ${letter.link ? `<span class="mail-link">${icon('link')} ${letter.link}</span>` : ''}
          <div class="mail-state">
            <button class="judge j-ok" data-v="read" type="button">${icon('book')} Можно читать</button>
            <button class="judge j-spam" data-v="spam" type="button">${icon('bug')} В спам</button>
          </div>
        </div>
      </div>`;

    mail.addEventListener('click', (e) => {
      if (e.target.closest('.judge') || mail.classList.contains('done')) return;
      mail.classList.toggle('open');
      mail.querySelector('.mail-more').hidden = !mail.classList.contains('open');
    });

    mail.querySelectorAll('.judge').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (mail.classList.contains('done')) return;
        audio.click();
        mail.classList.add('done');
        const answeredSpam = btn.dataset.v === 'spam';
        const right = answeredSpam === letter.phish;
        mail.querySelector('.mail-state').remove();
        const verdict = document.createElement('div');
        verdict.className = `mail-verdict ${right ? 'good' : 'bad'}`;
        verdict.innerHTML = `<b>${right ? `${icon('check')} Верно` : `${icon('cross')} Ошибка — это ${letter.phish ? 'фишинг' : 'обычное письмо'}`}</b>${letter.feedback}`;
        mail.querySelector('.mail-more').appendChild(verdict);
        mail.classList.add('open');
        mail.querySelector('.mail-more').hidden = false;
        mail.querySelector('.mail-avatar').innerHTML = icon(right ? 'check' : 'cross');
        mail.classList.toggle('err', !right);

        judged.set(idx, right);
        const check = $('#btn-check');
        check.hidden = judged.size < task.letters.length;
        check.disabled = judged.size < task.letters.length;
      });
    });

    wrap.appendChild(mail);
  });

  body.appendChild(wrap);

  const check = $('#btn-check');
  check.hidden = true;
  check.disabled = true;
  check.innerHTML = `Проверить почту${icon('chevron','btn-chev')}`;
  check.onclick = () => {
    const right = [...judged.values()].filter(Boolean).length;
    finishTask(right === task.letters.length, `Разобрано верно ${right} из ${task.letters.length}. Смотри на адрес отправителя, домен ссылки и тон письма.`);
  };
}

/* ── переписка ── */
function buildChat(task, body) {
  const phone = document.createElement('div');
  phone.className = 'phone';
  const av = task.contact.avatar === 'villain'
    ? `<img src="${IMG.villain}" alt="">`
    : `<img src="${IMG.hero}" alt="">`;

  phone.innerHTML = `
    <div class="phone-screen">
      <div class="phone-head">
        <div class="ph-av">${av}</div>
        <div><b>${task.contact.name}</b><span>${task.contact.sub}</span></div>
        <span class="ph-signal">${icon('wifi')}</span>
      </div>
      <div class="chat-thread"></div>
      <div class="chat-replies"></div>
    </div>`;
  body.appendChild(phone);

  const thread = phone.querySelector('.chat-thread');
  const repliesBox = phone.querySelector('.chat-replies');
  let idx = 0;

  const addBubble = (text, who = 'them') => {
    const b = document.createElement('div');
    b.className = `bubble ${who === 'me' ? 'me' : ''}`;
    b.textContent = text;
    thread.appendChild(b);
    thread.scrollTop = thread.scrollHeight;
    return b;
  };

  const showReplies = () => {
    repliesBox.innerHTML = '';
    task.replies.forEach((rep) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'reply';
      btn.innerHTML = `<span class="opt-icon">${icon(rep.icon)}</span><span>${rep.text}</span>`;
      btn.addEventListener('click', async () => {
        if (repliesBox.querySelector('.locked')) return;
        repliesBox.querySelectorAll('.reply').forEach((r) => {
          r.classList.add('locked');
          if (task.replies.find((x) => x.text === r.lastElementChild.textContent)?.correct) r.classList.add('correct');
        });
        btn.classList.add(rep.correct ? 'correct' : 'wrong');
        addBubble(rep.text, 'me');

        const typing = addBubble('печатает…', 'them');
        typing.classList.add('typing');
        await sleep(700);
        typing.remove();

        const last = task.intro[task.intro.length - 1]?.text || '';
        let reply;
        if (rep.correct) {
          reply = task.reaction || 'Ладно, пока.';
        } else {
          reply = last;
        }
        const r = addBubble(reply, 'them');
        r.classList.add(rep.correct ? 'reaction-ok' : 'reaction-bad');

        finishTask(rep.correct, rep.feedback);
      });
      repliesBox.appendChild(btn);
    });
  };

  const playIntro = async () => {
    for (const line of task.intro) {
      const typing = addBubble('печатает…');
      typing.classList.add('typing');
      await sleep(650);
      typing.remove();
      addBubble(line.text);
      audio.ping();
    }
    if (task.prompt) {
      const hint = document.createElement('p');
      hint.className = 'task-question';
      hint.style.cssText = 'margin:6px 0 0;font-size:13px;text-align:center;';
      hint.textContent = task.prompt;
      repliesBox.before(hint);
    }
    showReplies();
  };
  playIntro();
}

/* ── звонок ── */
function buildCall(task, body) {
  const ui = document.createElement('div');
  ui.className = 'call-ui';
  ui.innerHTML = `
    <div class="call-av">${icon('person')}</div>
    <div class="call-name">${task.caller}</div>
    <div class="call-sub">${task.callerSub}</div>
    <div class="call-status" id="call-status">входящий вызов…</div>
    <div class="captions"></div>
    <div class="call-actions"></div>`;
  body.appendChild(ui);

  const captions = ui.querySelector('.captions');
  const actions = ui.querySelector('.call-actions');
  const status = ui.querySelector('#call-status');

  const addCaption = (text) => {
    const c = document.createElement('div');
    c.className = 'caption';
    c.innerHTML = `<b>Незнакомец:</b> ${text}`;
    captions.appendChild(c);
  };

  const showActions = () => {
    status.textContent = 'что будешь делать?';
    task.actions.forEach((act) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'call-btn';
      btn.innerHTML = `<span class="opt-icon call-ico">${icon(act.icon)}</span><span>${act.text}</span>`;
      btn.addEventListener('click', () => {
        if (actions.dataset.locked) return;
        actions.dataset.locked = '1';
        actions.querySelectorAll('.call-btn').forEach((b) => {
          b.classList.add('locked');
          const t = b.lastElementChild.textContent;
          if (task.actions.find((a) => a.text === t)?.correct) b.classList.add('correct');
        });
        btn.classList.add(act.correct ? 'correct' : 'wrong');
        status.textContent = act.correct ? 'вызов завершён' : 'разговор продолжается…';
        finishTask(act.correct, act.feedback);
      });
      actions.appendChild(btn);
    });
  };

  (async () => {
    await sleep(400);
    audio.ring();
    for (const line of task.script) {
      addCaption(line);
      audio.ping();
      await sleep(1000);
    }
    showActions();
  })();
}

/* ── аудит профиля ── */
function buildAudit(task, body) {
  const profile = document.createElement('div');
  profile.className = 'profile';
  profile.innerHTML = `
    <div class="profile-cover">
      <div class="profile-av"><img src="${IMG.hero}" alt="Ослик Иа"></div>
    </div>
    <div class="profile-name"><b>Ослик Иа</b><span>открытый профиль · видят все</span></div>
    <div class="profile-grid"></div>`;
  body.appendChild(profile);

  const grid = profile.querySelector('.profile-grid');
  const flagged = new Set();

  task.items.forEach((it, i) => {
    const card = document.createElement('button');
    card.type = 'button';
    card.className = 'pcard';
    card.innerHTML = `
      <span class="pcheck">✓</span>
      <span class="opt-icon">${icon(it.icon)}</span>
      <b>${it.label}</b>
      <span>${it.text}</span>`;
    card.addEventListener('click', () => {
      if (grid.dataset.locked) return;
      if (flagged.has(i)) {
        flagged.delete(i);
        card.classList.remove('hidden-risk');
      } else {
        flagged.add(i);
        card.classList.add('hidden-risk');
      }
      const check = $('#btn-check');
      check.hidden = flagged.size === 0;
      check.disabled = flagged.size === 0;
    });
    grid.appendChild(card);
  });

  const check = $('#btn-check');
  check.hidden = true;
  check.innerHTML = `Проверить профиль${icon('chevron','btn-chev')}`;
  check.onclick = () => {
    grid.dataset.locked = '1';
    let ok = true;
    task.items.forEach((it, i) => {
      const card = grid.children[i];
      card.classList.add('judged');
      const picked = flagged.has(i);
      if (it.risky && picked) card.classList.add('ok');
      else if (it.risky && !picked) { card.classList.add('missed'); ok = false; }
      else if (!it.risky && picked) { card.classList.add('bad'); ok = false; }
    });
    const missed = task.items.filter((it, i) => it.risky && !flagged.has(i)).length;
    const extra = task.items.filter((it, i) => !it.risky && flagged.has(i)).length;
    const msg = ok
      ? 'Все опасные данные спрятаны. Адрес, геометку, документы и телефон не публикуем — и точка.'
      : `${missed ? `Не спрятано опасного: ${missed}. ` : ''}${extra ? `Зря скрыто безопасных: ${extra}. ` : ''}Опасно публиковать адрес, геометку, документы, телефон и расписание.`;
    finishTask(ok, msg);
  };
}

/* ── пароль: лаборатория ── */
const WEAK_PARTS = ['123456', '12345', 'qwerty', 'йцукен', 'password', 'пароль', 'admin', 'qazwsx', '111111', 'iloveyou', '12345678', '1234567890'];

function crackTime(pw) {
  // грубая оценка: перебор с ~10 млрд попыток/сек (современный кластер)
  let pool = 0;
  if (/[a-zа-яё]/.test(pw)) pool += 26;
  if (/[A-ZА-ЯЁ]/.test(pw)) pool += 26;
  if (/\d/.test(pw)) pool += 10;
  if (/[^\wа-яёА-ЯЁ]/.test(pw)) pool += 30;
  if (!pw.length) return { text: '—', cls: '', ico: '⏳' };

  const simple = WEAK_PARTS.some((w) => pw.toLowerCase().replace(/[\s\-_]/g, '').includes(w));
  if (simple) return { text: 'меньше секунды', cls: 'warn', ico: '💀' };

  let combos = Math.pow(Math.max(pool, 2), pw.length);
  if (/^\d+$/.test(pw)) combos = Math.pow(10, pw.length);
  const seconds = combos / 1e10;

  const units = [
    [1, 'меньше секунды', '💀', 'warn'],
    [60, `${Math.round(seconds)} сек`, '😬', 'warn'],
    [3600, `${Math.round(seconds / 60)} мин`, '😬', 'warn'],
    [86400, `${Math.round(seconds / 3600)} ч`, '🙂', 'mid'],
    [2592000, `${Math.round(seconds / 86400)} дн`, '🙂', 'mid'],
    [31536000, `${Math.round(seconds / 2592000)} мес`, '💪', 'mid'],
    [31536000 * 1000, `${Math.round(seconds / 31536000)} лет`, '🛡️', 'good'],
    [Infinity, 'тысячи лет', '🛡️', 'good'],
  ];
  for (const [limit, text, ico, cls] of units) {
    if (seconds < limit) return { text, cls, ico };
  }
  return { text: 'тысячи лет', cls: 'good', ico: '🛡️' };
}

function buildPassword(task, body) {
  const lab = document.createElement('div');
  lab.className = 'lab';
  lab.innerHTML = `
    <div class="pw-field">
      <input id="pw-input" type="text" autocomplete="off" spellcheck="false" placeholder="${task.placeholder || ''}" aria-label="Пароль">
      <button class="pw-eye" type="button" id="pw-eye" title="Показать или скрыть">${icon('eye')}</button>
    </div>
    <ul class="pw-checks"></ul>
    <div class="crack">
      <span class="cr-ico">${icon('hourglass')}</span>
      <div class="cr-txt">
        <div class="cr-label">Хакеру понадобится</div>
        <div class="cr-time" id="cr-time">введи пароль</div>
      </div>
    </div>`;
  body.appendChild(lab);

  const checks = [
    { id: 'len', text: '12+ символов', test: (v) => v.length >= 12 },
    { id: 'case', text: 'Строчные и заглавные', test: (v) => /[a-zа-яё]/.test(v) && /[A-ZА-ЯЁ]/.test(v) },
    { id: 'num', text: 'Цифра', test: (v) => /\d/.test(v) },
    { id: 'sym', text: 'Символ ! @ # - _ ?', test: (v) => /[!@#%^&*\-_?.,+*=()$]/.test(v) },
    { id: 'uniq', text: 'Без простых слов', test: (v) => {
      const low = v.toLowerCase().replace(/[\s\-_]/g, '');
      return Boolean(low) && !WEAK_PARTS.some((w) => low.includes(w));
    } },
  ];

  const ul = lab.querySelector('.pw-checks');
  ul.innerHTML = checks.map((c) => `<li data-id="${c.id}"><span class="ck">•</span>${c.text}</li>`).join('');

  const input = lab.querySelector('#pw-input');
  const eye = lab.querySelector('#pw-eye');
  const crack = lab.querySelector('.crack');
  const crackTimeEl = lab.querySelector('#cr-time');
  const crackIco = lab.querySelector('.cr-ico');
  const pwState = { passed: 0 };

  eye.addEventListener('click', () => {
    input.type = input.type === 'text' ? 'password' : 'text';
    eye.innerHTML = icon(input.type === 'text' ? 'eye' : 'eye-off');
    input.focus();
  });

  const evaluate = () => {
    const value = input.value;
    let passed = 0;
    checks.forEach((c) => {
      const ok = c.test(value);
      if (ok) passed += 1;
      const li = ul.querySelector(`[data-id="${c.id}"]`);
      li.classList.toggle('ok', ok);
      li.querySelector('.ck').textContent = ok ? '✓' : '•';
    });
    pwState.passed = passed;

    const est = crackTime(value);
    crack.className = `crack ${est.cls}`;
    crackTimeEl.textContent = est.text;
    crackIco.textContent = est.ico;

    const check = $('#btn-check');
    check.hidden = false;
    check.disabled = value.length === 0;
  };

  input.addEventListener('input', evaluate);

  const check = $('#btn-check');
  check.hidden = false;
  check.disabled = true;
  check.innerHTML = `Проверить ключ${icon('chevron','btn-chev')}`;
  check.onclick = () => {
    check.hidden = true;
    input.disabled = true;
    eye.disabled = true;
    const ok = pwState.passed >= 4;
    const msg = ok
      ? `Крепкий ключ: ${pwState.passed} из 5 признаков. Хакеру понадобится ${crackTimeEl.textContent}.`
      : `Пока ${pwState.passed} из 5. Добавь длину и символы или собери пароль из трёх несвязанных слов.`;
    finishTask(ok, msg);
  };
  evaluate();
}

/* ============================================================
   Завершение задания
   ============================================================ */

function finishTask(isCorrect, feedbackText) {
  const isBoss = Boolean(session.chapter.boss);
  const fb = $('#task-feedback');
  fb.hidden = false;
  fb.className = `task-feedback ${isCorrect ? 'good' : 'bad'}`;
  $('#fb-icon').innerHTML = icon(isCorrect ? 'check' : 'cross');
  $('#fb-title').textContent = isCorrect ? (isBoss ? 'Лис отступает!' : 'Верно!') : 'Не совсем';
  $('#fb-text').textContent = feedbackText || '';

  if (isCorrect) {
    audio.ok();
    session.correct += 1;
    const pts = isBoss ? 150 : 100;
    session.score += pts;
    toast(`+${pts} очков`);
  } else {
    audio.bad();
    if (isBoss) session.lives -= 1;
  }
  setHud({ score: session.score, lives: session.lives });

  const next = $('#btn-next');
  next.hidden = false;

  if (isBoss && session.lives <= 0) {
    next.textContent = 'Лис победил…';
    next.onclick = () => finishChapter(false);
    return;
  }

  const last = session.index === session.chapter.tasks.length - 1;
  next.innerHTML = `${last ? 'Итоги миссии' : 'Дальше'}${icon('chevron', 'btn-chev')}`;
  next.onclick = () => {
    if (last) finishChapter(true);
    else { session.index += 1; renderTask(); }
  };
}

/* ============================================================
   Итог и финал
   ============================================================ */

function finishChapter(success) {
  const ch = session.chapter;
  const total = ch.tasks.length;
  const prev = state.progress[ch.id];

  if (success) {
    const best = Math.max(prev?.best || 0, session.correct);
    state.progress[ch.id] = { done: true, best, score: Math.max(prev?.score || 0, session.score) };
    state.totalScore = Object.values(state.progress).reduce((n, p) => n + (p.score || 0), 0);
    saveState();
  }

  hud.hidden = true;
  const perfect = session.correct === total;

  $('#result-art').innerHTML = success
    ? `<img src="${IMG.heroHappy}" alt="Ослик Иа">`
    : `<img src="${IMG.villain}" alt="Лис-Фишер">`;
  $('#result-icon').innerHTML = success ? icon(perfect ? 'trophy' : ch.boss ? 'shield' : 'key') : icon('bug');
  $('#result-title').textContent = success
    ? (perfect ? 'Идеально!' : ch.boss ? 'Лис обезврежен!' : 'Миссия пройдена!')
    : 'Лис оказался хитрее';
  $('#result-sub').textContent = success
    ? (ch.boss ? 'Ты выдержал финальную проверку и получил щит знаний.'
      : perfect ? 'Ни одной ошибки. Иа поправляет очки от гордости.'
        : 'Неплохо! Можно вернуться и пройти без ошибок.')
    : 'Три ошибки — и лис снова в сети. Повтори миссии и попробуй снова: теперь ты знаешь ловушки.';

  $('#rs-correct').textContent = session.correct;
  $('#rs-total').textContent = total;
  $('#rs-score').textContent = session.score;

  const tipIndex = (ch.number - 1 + TIPS.length) % TIPS.length;
  document.querySelector('.result-tip .tip-ico').innerHTML = icon('sparkle');
  $('#result-tip-text').textContent = ch.boss
    ? 'Главный щит — привычка: проверять адрес, никому не давать коды и говорить взрослым о странном.'
    : TIPS[tipIndex];

  const nextBtn = $('#btn-result-next');
  const allDone = CHAPTERS.filter((c) => !c.boss).every((c) => isDone(c.id));

  if (success && ch.boss) {
    nextBtn.textContent = 'Смотреть финал →';
    nextBtn.onclick = renderFinal;
  } else if (success) {
    nextBtn.textContent = allDone && !isDone('boss') ? 'К экзамену Лиса →' : 'К карте →';
    nextBtn.onclick = renderMap;
  } else {
    nextBtn.textContent = 'К карте →';
    nextBtn.onclick = renderMap;
  }

  $('#btn-result-retry').onclick = () => startChapter(session.chapterIndex);
  show('result');
}

function renderFinal() {
  hud.hidden = true;
  $('#final-scene').innerHTML = scene(IMG.victory, 'Победа над Лисом-Фишером');
  const score = state.totalScore;
  $('#final-score').textContent = score;
  $('#final-rank').textContent = score >= 2000 ? 'Хранитель цифровой безопасности'
    : score >= 1500 ? 'Опытный защитник'
      : score >= 900 ? 'Внимательный ученик'
        : 'Начинающий страж';
  $('#final-tips').innerHTML = TIPS.map((t) => `<div><span class="tip-check">${icon('check')}</span><p>${t}</p></div>`).join('');
  show('final');
}

/* ============================================================
   События
   ============================================================ */

$('#btn-start').addEventListener('click', () => {
  if (Object.keys(state.progress).length && !confirm('Начать заново? Прогресс сохранится, игра вернётся к карте миссий.')) return;
  renderMap();
});
$('#btn-continue').addEventListener('click', renderMap);
$('#btn-home').addEventListener('click', () => { session = null; renderMap(); });
$('#btn-story-next').addEventListener('click', nextStoryLine);
$('#btn-story-skip').addEventListener('click', () => { if (session) renderTask(); });

$('#btn-reset').addEventListener('click', () => {
  if (!confirm('Сбросить весь прогресс игры?')) return;
  state = defaultState();
  saveState();
  renderMap();
  toast('Прогресс сброшен');
});

$('#btn-final-again').addEventListener('click', () => {
  state = defaultState();
  saveState();
  renderMap();
});
$('#btn-final-map').addEventListener('click', renderMap);

$('#btn-sound').addEventListener('click', () => {
  audio.on = !audio.on;
  storage.set('ia-sound', audio.on ? 'on' : 'off');
  soundToggleUI();
  if (audio.on) audio.click();
});

/* клавиатура */
document.addEventListener('keydown', (e) => {
  if (!screens.task.hidden) {
    if (/^[1-9]$/.test(e.key)) {
      const opts = $$('#task-body .options > .option, #task-body .reply');
      const i = Number(e.key) - 1;
      if (opts[i] && !opts[i].classList.contains('locked')) opts[i].click();
    }
    if (e.key === 'Enter') {
      const next = $('#btn-next');
      const check = $('#btn-check');
      if (!next.hidden) { e.preventDefault(); next.click(); }
      else if (!check.hidden && !check.disabled) { e.preventDefault(); check.click(); }
    }
  } else if (!screens.story.hidden && e.key === 'Enter') {
    nextStoryLine();
  }
});

/* старт */
document.body.insertAdjacentHTML('afterbegin', SPRITE);
$('#cover-scene').innerHTML = scene(IMG.school, 'Ослик Иа в очках возле школы');
$('#cover-avatar').innerHTML = portrait(IMG.heroHappy, 'Ослик Иа');
$('#story-art').hidden = false;
$('#cover-school').textContent = SCHOOL;
soundToggleUI();
$('#foot-school').textContent = SCHOOL;
renderCover();

/* закрываем IIFE */
})();

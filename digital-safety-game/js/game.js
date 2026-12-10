import { CHAPTERS, TIPS, HERO, VILLAIN } from './data.js';

/* ============================================================
   Состояние
   ============================================================ */

const STORE_KEY = 'ia-safety-v1';

const defaultState = () => ({
  progress: {},          // id -> { best: число верных, score: число, done: true }
  totalScore: 0,
});

let state = loadState();

function loadState() {
  try {
    const raw = localStorage.getItem(STORE_KEY);
    if (!raw) return defaultState();
    const parsed = JSON.parse(raw);
    return { ...defaultState(), ...parsed };
  } catch {
    return defaultState();
  }
}

function saveState() {
  try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch { /* приватный режим */ }
}

// «Щит знаний» — доля верных ответов по всем заданиям
function shieldPercent() {
  const all = CHAPTERS.reduce((n, c) => n + c.tasks.length, 0);
  const correct = CHAPTERS.reduce((n, c) => n + (state.progress[c.id]?.best || 0), 0);
  return Math.round((correct / all) * 100);
}

const isDone = (id) => Boolean(state.progress[id]?.done);

function chapterUnlocked(index) {
  const ch = CHAPTERS[index];
  if (!ch) return false;
  if (ch.boss) return CHAPTERS.filter((c) => !c.boss).every((c) => isDone(c.id));
  return true; // обычные главы доступны всегда
}

/* ============================================================
   Игровая сессия
   ============================================================ */

let session = null; // { chapter, index, correct, score, lives, answered }

/* ============================================================
   Утилиты
   ============================================================ */

const $ = (sel) => document.querySelector(sel);
const screens = {
  cover: $('#screen-cover'),
  map: $('#screen-map'),
  story: $('#screen-story'),
  task: $('#screen-task'),
  result: $('#screen-result'),
  final: $('#screen-final'),
};

function show(name) {
  Object.entries(screens).forEach(([key, el]) => { el.hidden = key !== name; });
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

const hud = $('#hud');

function setHud({ chapter, step, total, score, lives }) {
  hud.hidden = false;
  if (chapter != null) $('#hud-chapter').textContent = chapter;
  if (step != null && total) $('#hud-fill').style.width = `${(step / total) * 100}%`;
  if (score != null) $('#hud-score').textContent = `★ ${score}`;
  const livesEl = $('#hud-lives');
  if (lives == null) {
    livesEl.hidden = true;
  } else {
    livesEl.hidden = false;
    livesEl.textContent = '❤'.repeat(lives) + '♡'.repeat(Math.max(0, 3 - lives));
  }
}

let toastTimer;
function toast(text) {
  const el = $('#toast');
  el.textContent = text;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 2200);
}

/* ============================================================
   Заставка и карта
   ============================================================ */

function renderCover() {
  const started = Object.keys(state.progress).length > 0;
  $('#btn-continue').hidden = !started;
  if (started) $('#btn-start').textContent = 'Начать заново →';
  hud.hidden = true;
  show('cover');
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
    card.innerHTML = `
      <div class="mc-top">
        <span class="mc-badge">${ch.badge}</span>
        <span class="mc-status">${done ? '✓ пройдено' : unlocked ? 'открыто' : '🔒 закрыто'}</span>
      </div>
      <h3>${ch.boss ? '' : `${ch.number}. `}${ch.title}</h3>
      <p class="mc-sub">${ch.subtitle}</p>
      <span class="mc-score">${done ? `Лучший результат: ${state.progress[ch.id].best} из ${ch.tasks.length}` : `${ch.tasks.length} заданий`}</span>
    `;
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

function playStory(chapterIndex) {
  const ch = CHAPTERS[chapterIndex];
  storyChapter = ch;
  storyIdx = 0;
  setHud({ chapter: `${ch.boss ? 'Финал' : `Глава ${ch.number}`} · ${ch.title}`, step: 0, total: ch.tasks.length, score: session?.score ?? state.totalScore, lives: ch.boss ? (session?.lives ?? 3) : null });
  show('story');
  renderStoryLine();
}

function renderStoryLine() {
  const ch = storyChapter;
  const line = ch.story[storyIdx];
  const villain = line.speaker.includes('Лис');
  const card = $('.story-card');
  card.classList.toggle('is-villain', villain);

  const portrait = $('#story-portrait');
  portrait.classList.toggle('villain', villain);
  portrait.innerHTML = `<img src="${villain ? VILLAIN : HERO}" alt="${line.speaker}">`;

  $('#story-speaker').textContent = line.speaker;
  const textEl = $('#story-text');
  textEl.textContent = line.text;
  textEl.style.animation = 'none';
  void textEl.offsetWidth;
  textEl.style.animation = 'fadeUp .3s both';

  $('#btn-story-next').textContent = storyIdx === ch.story.length - 1 ? 'К заданиям →' : 'Дальше →';
}

function nextStoryLine() {
  storyIdx += 1;
  if (storyIdx < storyChapter.story.length) {
    renderStoryLine();
  } else {
    renderTask();
  }
}

/* ============================================================
   Главы и задания
   ============================================================ */

function startChapter(index) {
  const ch = CHAPTERS[index];
  session = {
    chapterIndex: index,
    chapter: ch,
    index: 0,
    correct: 0,
    score: 0,
    lives: ch.boss ? 3 : null,
    answers: [],
  };
  playStory(index);
}

function currentTask() {
  return session.chapter.tasks[session.index];
}

function renderTask() {
  const ch = session.chapter;
  const task = currentTask();

  setHud({
    chapter: `${ch.boss ? 'Финал' : `Глава ${ch.number}`} · ${ch.title}`,
    step: session.index,
    total: ch.tasks.length,
    score: session.score,
    lives: session.lives,
  });

  $('#task-count').textContent = `Задание ${session.index + 1} из ${ch.tasks.length}`;
  const typeNames = { choice: 'Выбор ответа', password: 'Практика', sort: 'Сортировка', multi: 'Мультивыбор' };
  $('#task-type').textContent = typeNames[task.type] || 'Задание';
  $('#task-title').textContent = task.title;

  const body = $('#task-body');
  body.innerHTML = '';

  const fb = $('#task-feedback');
  fb.hidden = true;
  fb.className = 'task-feedback';
  const checkBtn = $('#btn-check');
  checkBtn.hidden = true;
  checkBtn.disabled = false;
  checkBtn.onclick = null;
  $('#btn-next').hidden = true;

  if (task.question) {
    const q = document.createElement('p');
    q.className = 'task-question';
    q.textContent = task.question;
    body.appendChild(q);
  }

  if (task.quote) {
    body.appendChild(buildQuote(task));
  }

  if (task.type === 'choice') buildChoice(task, body);
  else if (task.type === 'password') buildPassword(task, body);
  else if (task.type === 'sort') buildSort(task, body);
  else if (task.type === 'multi') buildMulti(task, body);

  show('task');
}

function buildQuote(task) {
  const wrap = document.createElement('div');
  wrap.className = 'quote-card';
  wrap.innerHTML = `
    <img src="${VILLAIN}" alt="">
    <div>
      <p class="qc-name">${task.speaker || 'Незнакомец'}</p>
      <p class="qc-text">${task.quote}</p>
    </div>`;
  return wrap;
}

/* ── выбор одного ответа ── */
function buildChoice(task, body) {
  const list = document.createElement('div');
  list.className = 'options';
  const keys = ['А', 'Б', 'В', 'Г', 'Д'];

  task.options.forEach((opt, i) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'option';
    btn.innerHTML = `<span class="option-key">${keys[i]}</span><span>${opt.text}</span>`;
    btn.addEventListener('click', () => {
      if (list.dataset.locked) return;
      list.dataset.locked = '1';
      const isRight = opt.correct;
      [...list.children].forEach((el, j) => {
        el.classList.add('locked');
        if (task.options[j].correct) el.classList.add('correct');
      });
      if (!isRight) btn.classList.add('wrong');

      const correctOpt = task.options.find((o) => o.correct);
      const msg = isRight ? opt.feedback : `${opt.feedback} Правильный ответ: «${correctOpt.text}». ${correctOpt.feedback}`;
      finishTask(isRight, msg, list);
    });
    list.appendChild(btn);
  });

  body.appendChild(list);
}

/* ── мультивыбор ── */
function buildMulti(task, body) {
  if (task.hint) {
    const h = document.createElement('p');
    h.className = 'task-hint';
    h.textContent = task.hint;
    body.appendChild(h);
  }

  const list = document.createElement('div');
  list.className = 'multi options';
  const chosen = new Set();

  task.options.forEach((opt, i) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'option';
    btn.innerHTML = `<span class="check-box">✓</span><span>${opt.text}</span>`;
    btn.addEventListener('click', () => {
      if (list.dataset.locked) return;
      if (chosen.has(i)) {
        chosen.delete(i);
        btn.classList.remove('selected');
      } else {
        chosen.add(i);
        btn.classList.add('selected');
      }
    });
    list.appendChild(btn);
  });
  body.appendChild(list);

  const check = $('#btn-check');
  check.hidden = false;
  check.textContent = 'Проверить';
  const handler = () => {
    if (list.dataset.locked) return;
    list.dataset.locked = '1';
    check.hidden = true;

    let allRight = true;
    let firstWrongFeedback = '';
    task.options.forEach((opt, i) => {
      const el = list.children[i];
      el.classList.add('selected');
      el.classList.add('locked');
      const picked = chosen.has(i);
      if (opt.correct) {
        el.classList.add('correct');
        if (!picked) {
          allRight = false;
          if (!firstWrongFeedback) firstWrongFeedback = `Пропущено: ${opt.text}. ${opt.feedback}`;
        }
      } else if (picked) {
        allRight = false;
        el.classList.add('wrong');
        el.classList.remove('correct');
        if (!firstWrongFeedback) firstWrongFeedback = opt.feedback;
      } else {
        el.classList.add('dim');
      }
    });

    const rightCount = task.options.filter((o) => o.correct).length;
    const fb = allRight
      ? `Точно отмечено: все ${rightCount} опасных пункта. Остальное публиковать не страшно.`
      : firstWrongFeedback;
    finishTask(allRight, fb, list);
  };
  check.onclick = handler;
}

/* ── пароль ── */
const WEAK_PARTS = ['123456', '12345', 'qwerty', 'йцукен', 'password', 'пароль', 'admin', 'qazwsx', '111111', 'qwertyuiop', 'iloveyou', '12345678'];

function buildPassword(task, body) {
  const field = document.createElement('div');
  field.className = 'pw-field';
  field.innerHTML = `
    <input id="pw-input" type="text" autocomplete="off" spellcheck="false" placeholder="${task.placeholder || ''}" aria-label="Пароль">
    <button class="pw-eye" type="button" id="pw-eye" title="Показать/скрыть">👁️</button>`;
  body.appendChild(field);

  const meter = document.createElement('div');
  meter.className = 'pw-meter';
  meter.innerHTML = '<div id="pw-bar"></div>';
  body.appendChild(meter);

  const checks = [
    { id: 'len', text: 'Длина — не меньше 12 символов', test: (v) => v.length >= 12 },
    { id: 'case', text: 'Есть заглавные и строчные буквы', test: (v) => /[a-zа-яё]/.test(v) && /[A-ZА-ЯЁ]/.test(v) },
    { id: 'num', text: 'Есть хотя бы одна цифра', test: (v) => /\d/.test(v) },
    { id: 'sym', text: 'Есть символ: ! @ # $ % - _ ?', test: (v) => /[!@#$%^&*\-_?.,+*=()]/.test(v) },
    { id: 'uniq', text: 'Нет простых слов и последовательностей', test: (v) => {
      const low = v.toLowerCase().replace(/[\s\-_]/g, '');
      if (!low) return false;
      return !WEAK_PARTS.some((w) => low.includes(w));
    } },
  ];

  const ul = document.createElement('ul');
  ul.className = 'pw-checks';
  ul.innerHTML = checks.map((c) => `<li data-id="${c.id}"><span class="ck">•</span>${c.text}</li>`).join('');
  body.appendChild(ul);

  const input = field.querySelector('#pw-input');
  const bar = meter.querySelector('#pw-bar');
  const eye = field.querySelector('#pw-eye');

  eye.addEventListener('click', () => {
    input.type = input.type === 'text' ? 'password' : 'text';
    eye.textContent = input.type === 'text' ? '👁️' : '🙈';
    input.focus();
  });

  const pwState = { passed: 0 };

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

    const pct = (passed / checks.length) * 100;
    bar.style.width = `${pct}%`;
    bar.style.background = passed <= 2 ? 'var(--bad)' : passed <= 3 ? '#e2a53c' : 'var(--ok)';
    $('#btn-check').hidden = false;
    $('#btn-check').disabled = input.value.length === 0;
  };

  input.addEventListener('input', evaluate);

  const check = $('#btn-check');
  check.hidden = false;
  check.disabled = true;
  check.textContent = 'Проверить пароль';
  check.onclick = () => {
    check.hidden = true;
    input.disabled = true;
    const ok = pwState.passed >= 4;
    const msg = ok
      ? `Отличный ключ: ${pwState.passed} из 5 признаков надёжности. Такой пароль и запоминается фразой, и подбирается крайне тяжело.`
      : `Пока ${pwState.passed} из 5. Добавь длину и символы либо собери пароль из трёх несвязанных слов — получится крепкая фраза.`;
    finishTask(ok, msg, body);
  };
  evaluate();
}

/* ── сортировка ── */
function buildSort(task, body) {
  const items = task.items.map((it) => ({ ...it, picked: null }));
  const container = document.createElement('div');
  const labels = Object.fromEntries(task.buckets.map((b) => [b.id, b]));

  items.forEach((item, idx) => {
    const card = document.createElement('div');
    card.className = 'sort-item';
    card.style.animationDelay = `${idx * 45}ms`;
    card.innerHTML = `
      <p class="si-from"><span class="dot"></span>${item.from}</p>
      <p class="si-text">${item.text}</p>
      <div class="sort-btns">
        ${task.buckets.map((b) => `<button class="sort-btn" type="button" data-bucket="${b.id}">${b.emoji} ${b.label}</button>`).join('')}
      </div>`;
    card.querySelectorAll('.sort-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        if (card.classList.contains('sort-item-judged')) return;
        card.querySelectorAll('.sort-btn').forEach((b) => b.classList.remove('on-safe', 'on-phish'));
        btn.classList.add(btn.dataset.bucket === 'safe' ? 'on-safe' : 'on-phish');
        item.picked = btn.dataset.bucket;
        $('#btn-check').hidden = !items.every((x) => x.picked);
      });
    });
    container.appendChild(card);
  });

  body.appendChild(container);

  const check = $('#btn-check');
  check.hidden = true;
  check.textContent = 'Проверить все письма';
  check.onclick = () => {
    check.hidden = true;
    let right = 0;
    const cards = [...container.children];
    items.forEach((item, i) => {
      const card = cards[i];
      card.classList.add('sort-item-judged');
      const rightBucket = item.bucket;
      const correctLabel = labels[rightBucket];
      card.querySelectorAll('.sort-btn').forEach((b) => {
        b.classList.toggle('right', b.dataset.bucket === rightBucket);
        b.classList.toggle('miss', b.dataset.bucket === item.picked && item.picked !== rightBucket);
      });
      const ok = item.picked === rightBucket;
      if (ok) right += 1;
      const fb = document.createElement('p');
      fb.className = 'si-fb';
      fb.innerHTML = `${ok ? '✅ Верно.' : `❌ Правильно — «${correctLabel.label}».`} ${item.feedback}`;
      card.appendChild(fb);
    });

    const allOk = right === items.length;
    finishTask(allOk, `Верно ${right} из ${items.length}. Читай адрес отправителя, ссылку и тон письма — а не картинку.`, body);
  };
}

/* ── завершение задания ── */
function finishTask(isCorrect, feedbackText, scope) {
  const task = currentTask();
  const isBoss = session.chapter.boss;

  const fb = $('#task-feedback');
  fb.hidden = false;
  fb.className = `task-feedback ${isCorrect ? 'good' : 'bad'}`;
  $('#fb-title').textContent = isCorrect
    ? (isBoss ? 'Лис отступает!' : 'Верно!')
    : 'Не совсем';
  $('#fb-text').textContent = feedbackText || '';

  if (isCorrect) {
    session.correct += 1;
    const pts = isBoss ? 150 : 100;
    session.score += pts;
    toast(`+${pts} очков`);
  } else if (isBoss) {
    session.lives -= 1;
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
  next.textContent = last ? 'Итоги главы →' : 'Дальше →';
  next.onclick = () => {
    if (last) {
      finishChapter(true);
    } else {
      session.index += 1;
      renderTask();
    }
  };
}

/* ============================================================
   Итог главы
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
  const card = $('.result-card');
  const icon = $('#result-icon');
  const title = $('#result-title');
  const sub = $('#result-sub');

  if (success) {
    const perfect = session.correct === total;
    icon.textContent = perfect ? '🏆' : ch.boss ? '🛡️' : '🔑';
    title.textContent = perfect
      ? 'Идеально пройдено!'
      : ch.boss
        ? 'Лис-Фишер обезврежен!'
        : 'Глава пройдена!';
    sub.textContent = ch.boss
      ? 'Ты выдержал финальную проверку и получил «Щит знаний».'
      : perfect
        ? 'Все ответы верные. Ослик Иа поправляет очки от гордости.'
        : 'Неплохо! Можно вернуться и пройти главу без ошибок.';
  } else {
    icon.textContent = '🦊';
    title.textContent = 'Лис-Фишер оказался хитрее';
    sub.textContent = 'Три ошибки — и он снова в сети. Повтори главы и попробуй ещё раз: теперь ты знаешь, где ловушки.';
  }

  $('#rs-correct').textContent = session.correct;
  $('#rs-total').textContent = total;
  $('#rs-score').textContent = session.score;

  const tipIndex = (ch.number - 1 + TIPS.length) % TIPS.length;
  $('#result-tip-text').textContent = ch.boss
    ? 'Главный щит — привычка: проверять адрес, никому не давать коды и рассказывать взрослым о странных ситуациях.'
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

/* ============================================================
   Финал
   ============================================================ */

function renderFinal() {
  hud.hidden = true;
  const score = state.totalScore;
  $('#final-score').textContent = score;

  const rank = score >= 2000 ? 'Хранитель цифровой норы'
    : score >= 1500 ? 'Опытный защитник'
      : score >= 900 ? 'Внимательный ученик'
        : 'Начинающий страж';

  $('#final-rank').textContent = rank;

  const tips = $('#final-tips');
  tips.innerHTML = TIPS.map((t) => `<div><span>✓</span><p style="margin:0">${t}</p></div>`).join('');

  show('final');
}

/* ============================================================
   События
   ============================================================ */

$('#btn-start').addEventListener('click', () => {
  const started = Object.keys(state.progress).length > 0;
  if (started && !confirm('Начать заново? Текущий прогресс сохранится, но игра начнётся с карты.')) {
    return;
  }
  renderMap();
});

$('#btn-continue').addEventListener('click', renderMap);

$('#btn-home').addEventListener('click', () => {
  session = null;
  renderMap();
});

$('#btn-story-next').addEventListener('click', nextStoryLine);
$('#btn-story-skip').addEventListener('click', () => {
  session.index = 0;
  renderTask();
});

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

// клавиатура: 1–4 выбирают ответ, Enter — дальше
document.addEventListener('keydown', (e) => {
  if (!screens.task.hidden) {
    if (/^[1-9]$/.test(e.key)) {
      const opts = document.querySelectorAll('#task-body .options > .option');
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
renderCover();

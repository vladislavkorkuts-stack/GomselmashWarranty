/* ============================================================
   Графика интерфейса: собственный набор линейных иконок (SVG)
   и картинки сцен/персонажей. Эмодзи не используются.
   ============================================================ */

/* ─────────── иконки 24×24 (линейные) ─────────── */
const ICONS = {
  lock: '<rect x="4.6" y="10.6" width="14.8" height="9.6" rx="2.6"/><path d="M8 10.6V8.2a4 4 0 0 1 8 0v2.4"/><circle cx="12" cy="15" r="1.1" fill="currentColor" stroke="none"/><path d="M12 16.1v1.6"/>',
  'lock-open': '<rect x="4.6" y="10.6" width="14.8" height="9.6" rx="2.6"/><path d="M8 10.6V8.2a4 4 0 0 1 7.6-1.5"/><circle cx="12" cy="15" r="1.1" fill="currentColor" stroke="none"/><path d="M12 16.1v1.6"/>',
  key: '<circle cx="8" cy="12" r="3.4"/><path d="M11.4 12H20M17 12v3M14 12v2.4"/>',
  keyboard: '<rect x="2.6" y="6.6" width="18.8" height="11" rx="2.4"/><path d="M6 10.4h.01M9.2 10.4h.01M12.4 10.4h.01M15.6 10.4h.01M18.4 10.4h.01M7.4 14.2h9.2"/>',
  calendar: '<rect x="3.8" y="5.2" width="16.4" height="14.6" rx="2.4"/><path d="M8 2.8v4M16 2.8v4M3.8 10.2h16.4"/><path d="M8 14h2M14 14h2M8 17h2"/>',
  vault: '<rect x="3.8" y="4.6" width="16.4" height="14.8" rx="2.6"/><circle cx="12" cy="12" r="3.6"/><path d="M12 8.4v-1.6M12 17.2v-1.6M9.6 12H8M16 12h-1.6"/>',
  notes: '<rect x="4.8" y="3" width="14.4" height="18" rx="2.6"/><path d="M8.4 8h7.2M8.4 12h7.2M8.4 16h4.4"/>',
  cake: '<path d="M4 20.4h16"/><path d="M5.8 20.4v-6.2a1.6 1.6 0 0 1 1.6-1.6h9.2a1.6 1.6 0 0 1 1.6 1.6v6.2"/><path d="M12 12.6V9.6"/><path d="M12 6.6c.9 1.1.9 2.1 0 3-.9-.9-.9-1.9 0-3z"/>',
  code: '<path d="M8.6 7.6 4.4 12l4.2 4.4M15.4 7.6 19.6 12l-4.2 4.4M13.4 5.6l-2.8 12.8"/>',
  shield: '<path d="M12 3.2 19 6v6.1c0 4.1-2.9 7.1-7 8.7-4.1-1.6-7-4.6-7-8.7V6l7-2.8z"/><path d="M8.8 11.8l2.2 2.2 4.2-4.4"/>',
  question: '<circle cx="12" cy="12" r="8.6"/><path d="M9.6 9.6a2.5 2.5 0 1 1 3.7 2.3c-.7.4-1.1 1-1.1 1.8v.4"/><circle cx="12.1" cy="17" r=".9" fill="currentColor" stroke="none"/>',
  phone: '<path d="M6.4 3.4h3.2l1.5 3.9-2 1.5a12.2 12.2 0 0 0 6.2 6.1l1.5-2 3.9 1.5v3.2c0 1.2-.9 2.1-2.1 2.1A16.4 16.4 0 0 1 4.3 5.5c0-1.2.9-2.1 2.1-2.1z"/>',
  envelope: '<rect x="2.8" y="5.4" width="18.4" height="13.2" rx="2.4"/><path d="M3.4 7.2 12 13.2l8.6-6"/>',
  trash: '<path d="M3.8 6.8h16.4M9 6.8V4.6h6v2.2"/><path d="M6.2 6.8 7.2 20.2h9.6l1-13.4"/><path d="M10 10.6v6M14 10.6v6"/>',
  chat: '<path d="M3.8 5.2h16.4v10.2H9.4L4 19.8V5.2z"/><path d="M7.6 9.2h8.8M7.6 12.2h5.6"/>',
  link: '<path d="M9.4 14.6 14.6 9.4"/><path d="M7.6 12.6 5.7 14.5a3.6 3.6 0 0 0 5.1 5.1l1.9-1.9"/><path d="M16.4 11.4l1.9-1.9a3.6 3.6 0 0 0-5.1-5.1l-1.9 1.9"/>',
  camera: '<rect x="2.8" y="6.8" width="18.4" height="12.4" rx="2.6"/><circle cx="12" cy="13" r="3.6"/><path d="M8.4 6.8 10 4.2h4l1.6 2.6"/>',
  cross: '<path d="M6.4 6.4 17.6 17.6M17.6 6.4 6.4 17.6"/>',
  hourglass: '<path d="M6.8 3.2h10.4M6.8 20.8h10.4"/><path d="M8.2 3.2v2.8L12 10l3.8-4V3.2M8.2 20.8v-2.8L12 14l3.8 4v2.8"/>',
  house: '<path d="M3.6 11 12 4.4 20.4 11"/><path d="M6.2 9.8v10.6h11.6V9.8"/><path d="M10.2 20.4v-4.6h3.6v4.6"/>',
  pin: '<path d="M12 20.8s6.2-6.4 6.2-11.2A6.2 6.2 0 0 0 5.8 9.6c0 4.8 6.2 11.2 6.2 11.2z"/><circle cx="12" cy="9.6" r="2.3"/>',
  book: '<path d="M6.2 3.4h11.2a2.2 2.2 0 0 1 2.2 2.2v15H8.4a2.2 2.2 0 0 1-2.2-2.2V3.4z"/><path d="M6.2 17.4h13.4"/><path d="M9.4 7.4h6.6M9.4 11h6.6"/>',
  id: '<rect x="3.4" y="5.6" width="17.2" height="12.8" rx="2.4"/><circle cx="9" cy="11" r="2.2"/><path d="M5.6 16.2c.7-1.5 1.9-2.2 3.4-2.2s2.7.7 3.4 2.2"/><path d="M14.6 10.4h4M14.6 13.6h3"/>',
  cat: '<path d="M6.2 17.2V11a5.8 5.8 0 0 1 11.6 0v6.2l-2 2H8.2l-2-2z"/><path d="M6.6 11 5.4 6.4 9 8.6M17.4 11l1.2-4.6L15 8.6"/><path d="M9.6 12.4h.02M14.4 12.4h.02" stroke-width="2.4"/><path d="M10.6 16h2.8"/>',
  clock: '<circle cx="12" cy="12" r="8.6"/><path d="M12 7.2V12l3.4 2.2"/>',
  eye: '<path d="M2.6 12S6.2 6.4 12 6.4 21.4 12 21.4 12 17.8 17.6 12 17.6 2.6 12 2.6 12z"/><circle cx="12" cy="12" r="3"/>',
  'eye-off': '<path d="M4.4 8.4C3.2 9.7 2.6 12 2.6 12S6.2 17.6 12 17.6c1.6 0 3-.5 4.2-1.2M8.2 6.9c1.2-.4 2.5-.5 3.8-.5 5.8 0 9.4 5.6 9.4 5.6s-.9 1.4-2.4 2.8"/><path d="M4 4l16 16"/><path d="M9.8 9.8a3 3 0 0 0 4.4 4.4"/>',
  person: '<circle cx="12" cy="8.2" r="3.8"/><path d="M4.6 20.4c1.4-4.1 3.9-6.2 7.4-6.2s6 2.1 7.4 6.2"/>',
  people: '<circle cx="9.2" cy="8.4" r="3.2"/><path d="M3 19.6c1-3.4 3.2-5.2 6.2-5.2s5.2 1.8 6.2 5.2"/><circle cx="17" cy="8" r="2.6"/><path d="M15.4 13.6c2.3.2 3.9 1.8 4.6 4.6"/>',
  ear: '<path d="M15.6 20.6c1.4-1.2 1.6-2.8.4-3.6-1.4-.9-3 .4-2.6 2 .5 2.2 3.2 2.6 4.6.6 2.4-3.4 2-8.2-.8-11.2A6.6 6.6 0 0 0 6.6 13"/>',
  'phone-off': '<path d="M6.4 3.4h3.2l1.5 3.9-2 1.5a12.2 12.2 0 0 0 6.2 6.1l1.5-2 3.9 1.5v3.2c0 1.2-.9 2.1-2.1 2.1A16.4 16.4 0 0 1 4.3 5.5c0-1.2.9-2.1 2.1-2.1z"/><path d="M4 4l16 16"/>',
  redial: '<path d="M19.4 13.4a7.6 7.6 0 1 1-2.2-6"/><path d="M19.8 3.8v4.4h-4.4"/><path d="M9.4 10.6h3.2l.9 2.4-1.5 1a6 6 0 0 0 3 3l1-1.5 2.4.9v2a1.6 1.6 0 0 1-1.9 1.6 12 12 0 0 1-9.3-9.3 1.6 1.6 0 0 1 1.6-1.9z" transform="translate(1.4 1.4) scale(.82)"/>',
  moneyAway: '<rect x="2.6" y="7" width="18.8" height="10" rx="2.2"/><circle cx="12" cy="12" r="2.4"/><path d="M16.4 3.6 19.6 6.8l-3.2 3.2"/>',
  coin: '<circle cx="12" cy="12" r="8.4"/><path d="M12 7.6v8.8M9.8 10h3.4a1.9 1.9 0 0 1 0 3.8H10"/>',
  download: '<path d="M12 3.8v10.4M7.8 10.6 12 14.8l4.2-4.2"/><path d="M4.6 20.2h14.8"/>',
  forward: '<path d="M3.6 12h13.2M12.6 6.8 18 12l-5.4 5.2"/>',
  heart: '<path d="M12 20.2S4.4 15.6 4.4 10.6A4.1 4.1 0 0 1 12 8a4.1 4.1 0 0 1 7.6 2.6c0 5-7.6 9.6-7.6 9.6z"/>',
  report: '<path d="M6 3.2v18"/><path d="M6 4.2h12.2l-2.6 4.1 2.6 4.1H6"/>',
  block: '<circle cx="12" cy="12" r="8.6"/><path d="M5.9 5.9 18.1 18.1"/>',
  swords: '<path d="M4.2 3.4h3.2l10.2 10.2-3.2 3.2L4.2 6.6V3.4z"/><path d="M19.8 3.4h-3.2L6.4 13.6l3.2 3.2L19.8 6.6V3.4z"/><path d="M5.2 18.8l2.6-2.6M18.8 18.8l-2.6-2.6"/>',
  bell: '<path d="M12 3.6a5.2 5.2 0 0 0-5.2 5.2v3.4L5 15.8h14l-1.8-3.6V8.8A5.2 5.2 0 0 0 12 3.6z"/><path d="M10.4 18.8a1.7 1.7 0 0 0 3.2 0"/>',
  star: '<path d="M12 3.4l2.6 5.6 6 .8-4.4 4.3 1.1 6.1L12 17.3l-5.3 2.9 1.1-6.1L3.4 9.8l6-.8z"/>',
  note: '<path d="M9.4 18V6.4l9.2-2v11.2"/><circle cx="7.2" cy="18.2" r="2.4"/><circle cx="16.4" cy="15.8" r="2.4"/>',
  leaf: '<path d="M4.6 19.4C3.8 11.2 9.6 5.4 19.4 5.4c.6 9.8-5.2 15.6-14.8 14z"/><path d="M5.4 18.6 12.6 11.4"/>',
  home: '<path d="M3.4 11.2 12 4.2l8.6 7"/><path d="M5.8 10v10.4h12.4V10"/>',
  check: '<path d="M4.8 12.8 9.6 17.6 19.4 6.8"/>',
  'sound-on': '<path d="M4.4 9.4h3.2L12.4 5v14L7.6 14.6H4.4V9.4z"/><path d="M15.6 9.2a4 4 0 0 1 0 5.6M18 6.6a7.4 7.4 0 0 1 0 10.8"/>',
  'sound-off': '<path d="M4.4 9.4h3.2L12.4 5v14L7.6 14.6H4.4V9.4z"/><path d="M16 9.6l4.4 4.8M20.4 9.6 16 14.4"/>',
  trophy: '<path d="M7.4 3.6h9.2v4.2a4.6 4.6 0 0 1-9.2 0V3.6z"/><path d="M7.4 5.2H4.2v1.6a3.2 3.2 0 0 0 3.2 3.2M16.6 5.2h3.2v1.6a3.2 3.2 0 0 1-3.2 3.2"/><path d="M12 12.4v4.2M8.6 20.4h6.8l-.8-3.8H9.4l-.8 3.8z"/>',
  sparkle: '<path d="M12 3.2l1.9 5.4 5.4 1.9-5.4 1.9L12 17.8l-1.9-5.4L4.7 10.5l5.4-1.9z"/><path d="M18.8 15.6l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7z"/>',
  chevron: '<path d="M9.2 5.6 15.6 12l-6.4 6.4"/>',
  bug: '<rect x="6.4" y="7.6" width="11.2" height="11.2" rx="5.6"/><path d="M12 7.6v11.2M6.6 11h2M15.4 11h2M6.6 15.6h2M15.4 15.6h2M8.6 5.6 7 4M15.4 5.6 17 4"/>',
  wifi: '<path d="M4.4 9.6a11 11 0 0 1 15.2 0"/><path d="M7.4 12.8a6.8 6.8 0 0 1 9.2 0"/><circle cx="12" cy="16.8" r="1.2" fill="currentColor" stroke="none"/>',
  glasses: '<circle cx="7.2" cy="12" r="3.8"/><circle cx="16.8" cy="12" r="3.8"/><path d="M11 12h2M3.4 11 2.4 8M20.6 11l1-3"/>',
  mailbox: '<path d="M3.4 10.4A3.6 3.6 0 0 1 7 6.8h10a3.6 3.6 0 0 1 0 7.2H7"/><path d="M3.4 10.4v-2A1.6 1.6 0 0 1 5 6.8M3.4 14v6.2M20.6 10.4v9.8M6.6 10.4V6.8"/>',
  book2: '<path d="M4 5.2h6.4a2 2 0 0 1 2 2v12.4a2 2 0 0 0-2-2H4V5.2z"/><path d="M20 5.2h-6.4a2 2 0 0 0-2 2v12.4a2 2 0 0 1 2-2H20V5.2z"/>',
  headphones: '<path d="M4.4 14v-2a7.6 7.6 0 0 1 15.2 0v2"/><rect x="2.4" y="13.4" width="4" height="6.2" rx="2"/><rect x="17.6" y="13.4" width="4" height="6.2" rx="2"/>',
  hash: '<path d="M9 4 7.4 20M16.6 4 15 20M4.6 9.2h15M3.8 15h15"/>',
  sword: '<path d="M14.4 3.4 20 3.4 20 9l-9 9-3.4-3.4 9-9z" transform="translate(-1 1)"/><path d="M4 20l4.4-4.4M3.2 16l4.8 4.8"/>',
};

/* ─────────── сборка спрайта ─────────── */
const iconSymbols = Object.entries(ICONS)
  .map(([name, body]) => `<symbol id="ic-${name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${body}</symbol>`)
  .join('');

const SPRITE = `
<svg id="svg-sprite" aria-hidden="true" focusable="false" style="position:absolute;width:0;height:0;overflow:hidden">
  <defs>
    ${iconSymbols}
  </defs>
</svg>`;

/* ─────────── публичные конструкторы ─────────── */

/**
 * Иконка из спрайта.
 * @param {string} name имя символа
 * @param {string} cls дополнительные классы
 */
const icon = (name, cls = '') =>
  `<svg class="ico ${cls}" viewBox="0 0 24 24" aria-hidden="true"><use href="#ic-${name}"/></svg>`;

/** Картинка сцены (сгенерированная иллюстрация) */
const scene = (src, alt = '') =>
  `<img class="scene-img" src="${src}" alt="${alt}" decoding="async">`;

/** Круглый портрет персонажа на картинке */
const portrait = (src, alt = '', cls = '') =>
  `<img class="portrait-img ${cls}" src="${src}" alt="${alt}" decoding="async">`;

/* интерфейс модуля для остальных скриптов */
window.IA = window.IA || {};
window.IA.assets = { SPRITE, icon, scene, portrait };

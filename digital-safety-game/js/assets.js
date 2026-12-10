/* ============================================================
   Собственная векторная графика игры: иконки, персонажи, сцены.
   Никаких внешних картинок и эмодзи — всё нарисовано SVG.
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

/* ─────────── персонажи ─────────── */
const MASCOT_BASE = `
  <g stroke="#2c3b46" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">
    <path d="M22 200c0-26 34-42 78-42s78 16 78 42z" fill="#9fb2c7"/>
    <path d="M64 200c0-16 16-26 36-26s36 10 36 26z" fill="#f3e8d5"/>
    <path d="M68 72C56 42 61 20 76 33c9 8 13 24 13 39z" fill="#93a7bd"/>
    <path d="M132 72c12-30 7-52-8-39-9 8-13 24-13 39z" fill="#93a7bd"/>
    <path d="M71 66c-7-22-3-33 5-26 5 4 8 15 8 26z" fill="#e3b3b8" stroke="none" opacity=".9"/>
    <path d="M129 66c7-22 3-33-5-26-5 4-8 15-8 26z" fill="#e3b3b8" stroke="none" opacity=".9"/>
    <ellipse cx="100" cy="104" rx="50" ry="47" fill="#a9bbcf"/>
    <ellipse cx="100" cy="133" rx="36" ry="26" fill="#f6ecd9"/>
    <ellipse cx="89" cy="130" rx="4" ry="5.4" fill="#8a9cb2" stroke="none"/>
    <ellipse cx="111" cy="130" rx="4" ry="5.4" fill="#8a9cb2" stroke="none"/>
    <path d="M100 52q-15-9-20 5 9-4 13 3M100 52q15-9 20 5-9-4-13 3" fill="#8ea2b8" stroke="none"/>
    <ellipse cx="56" cy="124" rx="9" ry="6" fill="#e8aeb4" stroke="none" opacity=".6"/>
    <ellipse cx="144" cy="124" rx="9" ry="6" fill="#e8aeb4" stroke="none" opacity=".6"/>
    <circle cx="74" cy="99" r="23.5" fill="#ffffff" fill-opacity=".22" stroke="#26343d" stroke-width="6.5"/>
    <circle cx="126" cy="99" r="23.5" fill="#ffffff" fill-opacity=".22" stroke="#26343d" stroke-width="6.5"/>
    <path d="M99 99h2" stroke="#26343d" stroke-width="6"/>
    <path d="M50 96 38 90M150 96l12-6" stroke="#26343d" stroke-width="5.5"/>
  </g>`;

const FACE = {
  neutral: `
    <g>
      <circle cx="75" cy="100" r="6.1" fill="#26343d"/>
      <circle cx="125" cy="100" r="6.1" fill="#26343d"/>
      <circle cx="77.4" cy="97.6" r="1.9" fill="#fff"/>
      <circle cx="127.4" cy="97.6" r="1.9" fill="#fff"/>
      <path d="M90 150q10 8 20 0" fill="none" stroke="#26343d" stroke-width="4" stroke-linecap="round"/>
    </g>`,
  happy: `
    <g fill="none" stroke="#26343d" stroke-width="4.6" stroke-linecap="round">
      <path d="M67 104q7-9 15 0M118 104q7-9 15 0"/>
      <path d="M84 143q16 16 32 0" fill="#b95b64"/>
      <path d="M92 150h16" stroke="#ffffff" stroke-width="4.6"/>
    </g>`,
  worried: `
    <g>
      <circle cx="75" cy="102" r="5.8" fill="#26343d"/>
      <circle cx="125" cy="102" r="5.8" fill="#26343d"/>
      <circle cx="77.4" cy="99.6" r="1.8" fill="#fff"/>
      <circle cx="127.4" cy="99.6" r="1.8" fill="#fff"/>
      <g fill="none" stroke="#26343d" stroke-width="4" stroke-linecap="round">
        <path d="M64 88q9-7 17-2M119 86q9-5 17 2"/>
        <path d="M91 152q9-6 18 0"/>
      </g>
    </g>`,
  sad: `
    <g>
      <circle cx="75" cy="104" r="5.6" fill="#26343d"/>
      <circle cx="125" cy="104" r="5.6" fill="#26343d"/>
      <circle cx="77.4" cy="101.6" r="1.7" fill="#fff"/>
      <circle cx="127.4" cy="101.6" r="1.7" fill="#fff"/>
      <g fill="none" stroke="#26343d" stroke-width="4" stroke-linecap="round">
        <path d="M64 93q9-6 17-1M119 92q9-5 17 1"/>
        <path d="M90 155q10-9 20 0"/>
      </g>
      <path d="M67 124q-3 11 2 15 5-4 2-15z" fill="#8fc7ec" stroke="#2c3b46" stroke-width="2.4"/>
    </g>`,
};

const FOX_BASE = `
  <g stroke="#2c3b46" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">
    <path d="M32 200c2-32 28-48 68-48s66 16 68 48z" fill="#3f3c5c"/>
    
    <path d="M58 76C42 40 48 14 68 30c12 10 16 28 16 46z" fill="#9d7fd6"/>
    <path d="M142 76c16-36 10-62-10-46-12 10-16 28-16 46z" fill="#9d7fd6"/>
    <path d="M64 70c-8-24-4-36 5-26 6 6 9 18 9 28z" fill="#e0c7ea" stroke="none" opacity=".8"/>
    <path d="M136 70c8-24 4-36-5-26-6 6-9 18-9 28z" fill="#e0c7ea" stroke="none" opacity=".8"/>
    <ellipse cx="100" cy="104" rx="52" ry="46" fill="#ab8fe0"/>
    <path d="M100 100c-18 0-38 8-46 26 10 18 28 30 46 30s36-12 46-30c-8-18-28-26-46-26z" fill="#f6ecdf"/>
    <ellipse cx="100" cy="116" rx="9.6" ry="7.4" fill="#3b3a4a"/>
    <path d="M100 123v7M91 133q9 8 18 0" fill="none" stroke="#3b3a4a" stroke-width="3.4"/>
    <path d="M52 92c14-8 32-9 48-9s34 1 48 9c-6 18-22 26-48 26s-42-8-48-26z" fill="#2f3550"/>
    <path d="M69 96q7-6 15 0-7 7-15 0zM116 96q8-6 15 0-7 7-15 0z" fill="#8ff0c9"/>
    <circle cx="76.5" cy="96" r="1.8" fill="#1d2a2a"/>
    <circle cx="123.5" cy="96" r="1.8" fill="#1d2a2a"/>
    <path d="M52 92l-14-6M148 92l14-6" fill="none" stroke="#2c3b46" stroke-width="3.4"/>
    
  </g>`;

/* ─────────── сборка спрайта ─────────── */
const iconSymbols = Object.entries(ICONS)
  .map(([name, body]) => `<symbol id="ic-${name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${body}</symbol>`)
  .join('');

const faceSymbols = Object.entries(FACE)
  .map(([name, body]) => `<symbol id="face-${name}" viewBox="0 0 200 200">${body}</symbol>`)
  .join('');

export const SPRITE = `
<svg id="svg-sprite" aria-hidden="true" focusable="false" style="position:absolute;width:0;height:0;overflow:hidden">
  <defs>
    ${iconSymbols}
    <symbol id="mascot-base" viewBox="0 0 200 200">${MASCOT_BASE}</symbol>
    ${faceSymbols}
    <symbol id="fox-base" viewBox="0 0 200 200">${FOX_BASE}</symbol>
  </defs>
</svg>`;

/* ─────────── публичные конструкторы ─────────── */
export const icon = (name, cls = '') =>
  `<svg class="ico ${cls}" viewBox="0 0 24 24" aria-hidden="true"><use href="#ic-${name}"/></svg>`;

const faceFor = (face) => (['happy', 'worried', 'sad'].includes(face) ? face : 'neutral');

export function mascot({ face = 'neutral', cls = '' } = {}) {
  return `<svg class="mascot ${cls}" viewBox="0 0 200 200" aria-hidden="true">
    <use href="#mascot-base"/><use href="#face-${faceFor(face)}"/></svg>`;
}

export function fox({ cls = '' } = {}) {
  return `<svg class="fox ${cls}" viewBox="0 0 200 200" aria-hidden="true"><use href="#fox-base"/></svg>`;
}

export function portrait(kind = 'hero', face = 'neutral') {
  const isFox = kind === 'fox';
  const bg = isFox ? '#efe9fc' : (face === 'worried' || face === 'sad' ? '#fdece0' : '#e2f5ec');
  return `<svg class="portrait-svg" viewBox="0 0 200 200" aria-hidden="true">
    <rect width="200" height="200" fill="${bg}"/>
    <circle cx="152" cy="42" r="26" fill="#ffffff" opacity=".45"/>
    <circle cx="44" cy="164" r="20" fill="#ffffff" opacity=".35"/>
    ${isFox ? '<use href="#fox-base"/>' : `<use href="#mascot-base"/><use href="#face-${faceFor(face)}"/>`}
  </svg>`;
}

/* ─────────── сцены ─────────── */
const frame = (bg, inner, accent = '#ffffff') => `<svg class="scene" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
  <rect width="320" height="180" fill="${bg}"/>
  <circle cx="286" cy="26" r="52" fill="${accent}" opacity=".38"/>
  <circle cx="26" cy="158" r="46" fill="${accent}" opacity=".3"/>
  ${inner}
</svg>`;

const miniIcon = (name, x, y, size = 24, color = '#2c3b46', width = 1.7) =>
  `<svg x="${x}" y="${y}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"><use href="#ic-${name}"/></svg>`;

const mascotAt = (x, y, size, face = 'neutral') =>
  `<svg x="${x}" y="${y}" width="${size}" height="${size}" viewBox="0 0 200 200" aria-hidden="true"><use href="#mascot-base"/><use href="#face-${faceFor(face)}"/></svg>`;

const foxAt = (x, y, size) =>
  `<svg x="${x}" y="${y}" width="${size}" height="${size}" viewBox="0 0 200 200" aria-hidden="true"><use href="#fox-base"/></svg>`;

const chip = (x, y, w, h, fill = '#ffffff', extra = '') =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${Math.min(h / 2, 12)}" fill="${fill}" stroke="#2c3b46" stroke-width="2.6" opacity=".95"/>${extra}`;

export const SCENES = {
  school: frame('#e7f4ec', `
    <circle cx="262" cy="34" r="18" fill="#f7d774"/>
    <path d="M0 148h320v32H0z" fill="#d6ecdf"/>
    <path d="M96 148V70h132v78z" fill="#fdf6e8" stroke="#2c3b46" stroke-width="3"/>
    <path d="M88 72 162 34l74 38z" fill="#7fc7ad" stroke="#2c3b46" stroke-width="3"/>
    <rect x="118" y="84" width="26" height="22" rx="3" fill="#bfe0f2" stroke="#2c3b46" stroke-width="2.6"/>
    <rect x="154" y="84" width="26" height="22" rx="3" fill="#bfe0f2" stroke="#2c3b46" stroke-width="2.6"/>
    <rect x="190" y="84" width="26" height="22" rx="3" fill="#bfe0f2" stroke="#2c3b46" stroke-width="2.6"/>
    <rect x="140" y="118" width="46" height="30" rx="4" fill="#8fd0b6" stroke="#2c3b46" stroke-width="2.6"/>
    <circle cx="160" cy="62" r="9" fill="#fff" stroke="#2c3b46" stroke-width="2.6"/>
    <path d="M160 56v6l4 2" stroke="#2c3b46" stroke-width="2"/>
    <g fill="#8ecfa8" stroke="#2c3b46" stroke-width="2.6">
      <circle cx="70" cy="112" r="20"/><circle cx="42" cy="124" r="15"/>
      <circle cx="252" cy="116" r="22"/><circle cx="286" cy="128" r="16"/>
    </g>
    <path d="M70 132v18M252 138v14" stroke="#8a6b4b" stroke-width="6" stroke-linecap="round"/>
    <path d="M196 180c-6-18-30-24-52-24-24 0-46 8-56 24z" fill="#e9dfcd"/>
    ${mascotAt(2, 50, 100, 'happy')}
  `, '#ffffff'),

  passwords: frame('#e4f6ee', `
    <rect x="150" y="72" width="86" height="62" rx="12" fill="#4bb392" stroke="#2c3b46" stroke-width="3.4"/>
    <path d="M166 72V56a20 20 0 0 1 40 0v16" fill="none" stroke="#2c3b46" stroke-width="8"/>
    <circle cx="193" cy="98" r="7" fill="#fdf6e8"/><path d="M193 104v12" stroke="#fdf6e8" stroke-width="6" stroke-linecap="round"/>
    <g stroke="#2c3b46" stroke-width="3.4" stroke-linecap="round" fill="none">
      <path d="M232 44c14-14 26-14 32-12M40 92c-10-6-18-4-22 0"/>
    </g>
    <g transform="rotate(-18 240 130)">
      <circle cx="240" cy="130" r="11" fill="#f7d774" stroke="#2c3b46" stroke-width="3"/>
      <path d="M249 130h34M274 130v10M266 130v8" stroke="#2c3b46" stroke-width="5" stroke-linecap="round"/>
    </g>
    ${chip(150, 34, 74, 28, '#ffffff')}${miniIcon('keyboard', 157, 38, 20, '#2b8f6e')}
    ${chip(18, 132, 54, 26, '#ffffff')}${miniIcon('hash', 24, 135, 19, '#6b58c2')}
    ${chip(232, 22, 62, 28, '#ffffff')}${miniIcon('shield', 240, 26, 20, '#2b8f6e')}
    ${mascotAt(4, 52, 92, 'happy')}
  `, '#ffffff'),

  phishing: frame('#33305c', `
    <circle cx="252" cy="40" r="20" fill="#f4f0d8"/>
    <circle cx="244" cy="34" r="6" fill="#33305c" opacity=".18"/>
    <circle cx="258" cy="46" r="4" fill="#33305c" opacity=".14"/>
    <path d="M0 118h320v62H0z" fill="#3d3a6b"/>
    <g stroke="#8f86d6" stroke-width="3" fill="none" opacity=".8">
      <path d="M20 138q14-8 28 0t28 0 28 0"/>
      <path d="M170 152q14-8 28 0t28 0 28 0"/>
      <path d="M60 166q14-8 28 0t28 0"/>
    </g>
    <path d="M236 40 190 92" stroke="#d8b48d" stroke-width="4" stroke-linecap="round"/>
    <path d="M190 92v26" stroke="#8f86d6" stroke-width="2.6"/>
    <g transform="translate(168 116)">
      <rect x="0" y="0" width="44" height="30" rx="5" fill="#f9f6e6" stroke="#2c3b46" stroke-width="2.6"/>
      <path d="M2 3 22 18 42 3" fill="none" stroke="#2c3b46" stroke-width="2.4"/>
    </g>
    <circle cx="190" cy="131" r="30" fill="#f4f0d8" opacity=".12"/>
    <circle cx="190" cy="131" r="20" fill="#f4f0d8" opacity=".12"/>
    <g fill="#efeaff" opacity=".55">
      <rect x="46" y="34" width="30" height="21" rx="3"/>
      <rect x="120" y="24" width="24" height="17" rx="3" transform="rotate(-12 132 32)"/>
      <rect x="86" y="66" width="26" height="18" rx="3" transform="rotate(9 99 75)"/>
    </g>
    ${foxAt(222, 66, 110)}
  `, '#8f86d6'),

  privacy: frame('#e5f1fb', `
    <path d="M160 26l58 20v44c0 34-24 58-58 70-34-12-58-36-58-70V46l58-20z" fill="#ffffff" stroke="#2c3b46" stroke-width="3.4"/>
    <path d="M160 44l42 14v32c0 24-17 42-42 52-25-10-42-28-42-52V58l42-14z" fill="#dceefb"/>
    <g transform="translate(146 74)">
      <rect x="0" y="16" width="30" height="26" rx="7" fill="#4a92cc" stroke="#2c3b46" stroke-width="3"/>
      <path d="M7 16v-7a8 8 0 0 1 16 0v7" fill="none" stroke="#2c3b46" stroke-width="5"/>
    </g>
    ${chip(18, 26, 66, 26, '#ffffff')}${miniIcon('id', 24, 29, 20, '#2b76b0')}
    ${chip(236, 24, 66, 26, '#ffffff')}${miniIcon('pin', 242, 27, 20, '#bd4b67')}
    ${chip(24, 128, 70, 26, '#ffffff')}${miniIcon('house', 30, 131, 20, '#2b76b0')}
    ${chip(240, 124, 62, 26, '#ffffff')}${miniIcon('phone', 246, 127, 20, '#c46b33')}
    <path d="M92 148q68 26 136 0" stroke="#4a92cc" stroke-width="3" fill="none" opacity=".5"/>
    ${mascotAt(2, 48, 96, 'neutral')}
  `, '#ffffff'),

  scam: frame('#fdece0', `
    <g transform="translate(112 22)">
      <rect x="0" y="0" width="96" height="130" rx="16" fill="#fffdf9" stroke="#2c3b46" stroke-width="3.4"/>
      <rect x="8" y="12" width="80" height="96" rx="8" fill="#fdf1e6"/>
      <circle cx="48" cy="46" r="18" fill="#c6d8e8"/>
      <path d="M32 78c2-9 8-14 16-14s14 5 16 14" fill="#c6d8e8"/>
      <rect x="26" y="86" width="44" height="7" rx="3.5" fill="#e2b79a"/>
      <circle cx="48" cy="118" r="7" fill="#e9d9cb"/>
      <path d="M0 26c-16-4-24-12-24-22M96 26c16-4 24-12 24-22" stroke="#e39a63" stroke-width="3.4" fill="none" stroke-linecap="round"/>
      <path d="M-8 34c-22-2-34-12-34-26M104 34c22-2 34-12 34-26" stroke="#e39a63" stroke-width="3" fill="none" opacity=".55" stroke-linecap="round"/>
    </g>
    <g transform="translate(250 100)">
      <circle cx="0" cy="0" r="26" fill="#ffffff" stroke="#2c3b46" stroke-width="3"/>
      <circle cx="0" cy="0" r="9" fill="#e39a63"/><circle cx="0" cy="0" r="11.6" fill="none" stroke="#e39a63" stroke-width="2.6"/>
      <path d="M8 -8l10 -10" stroke="#2c3b46" stroke-width="3" stroke-linecap="round"/>
    </g>
    ${chip(230, 30, 74, 28, '#ffffff')}${miniIcon('bell', 237, 34, 20, '#c46b33')}
    ${mascotAt(2, 44, 100, 'worried')}
  `, '#ffffff'),

  bullying: frame('#fde8ee', `
    <g transform="translate(104 18)">
      <rect x="0" y="0" width="112" height="146" rx="18" fill="#fffdfd" stroke="#2c3b46" stroke-width="3.4"/>
      <rect x="9" y="13" width="94" height="120" rx="9" fill="#fdeef2"/>
      <g>
        <rect x="18" y="24" width="66" height="22" rx="9" fill="#ffffff" stroke="#2c3b46" stroke-width="2.4"/>
        <path d="M28 35h8M40 35h10" stroke="#c77e91" stroke-width="3" stroke-linecap="round"/>
      </g>
      <g>
        <rect x="28" y="54" width="70" height="24" rx="10" fill="#f3c9d5" stroke="#2c3b46" stroke-width="2.4"/>
        <path d="M38 66h10M52 66h14" stroke="#b9546e" stroke-width="3" stroke-linecap="round"/>
      </g>
      <g>
        <rect x="18" y="86" width="58" height="22" rx="9" fill="#ffffff" stroke="#2c3b46" stroke-width="2.4"/>
        <path d="M27 97h6M37 97h9" stroke="#c77e91" stroke-width="3" stroke-linecap="round"/>
      </g>
      <circle cx="56" cy="132" r="8" fill="#f3c9d5" stroke="#2c3b46" stroke-width="2.4"/>
      <path d="M52 130q4 3 8 0" stroke="#b9546e" stroke-width="2.2" fill="none" stroke-linecap="round"/>
    </g>
    <g fill="#c77e91" opacity=".5">
      <circle cx="62" cy="40" r="6"/><circle cx="86" cy="150" r="5"/><circle cx="256" cy="52" r="7"/>
    </g>
    ${chip(238, 108, 68, 28, '#ffffff')}${miniIcon('heart', 245, 112, 20, '#bd4b67')}
    ${mascotAt(0, 48, 96, 'sad')}
  `, '#ffffff'),

  boss: frame('#eae5fa', `
    <path d="M0 0h176L48 180H0z" fill="#8d7ade" opacity=".35"/>
    <path d="M320 0H206L112 180h208z" fill="#4bb392" opacity=".28"/>
    <path d="M188 0l-56 180h22L210 0z" fill="#fff8d8" stroke="#2c3b46" stroke-width="2.6"/>
    <g opacity=".6" stroke="#6b58c2" stroke-width="2.4" fill="none">
      <path d="M26 36h44M26 50h30M52 64h34"/>
      <circle cx="38" cy="86" r="7"/><circle cx="60" cy="86" r="7"/>
    </g>
    <g opacity=".55" stroke="#2b8f6e" stroke-width="2.4" fill="none">
      <path d="M246 118h46M262 132h30M244 146h26"/>
      <circle cx="238" cy="164" r="6"/><circle cx="260" cy="164" r="6"/>
    </g>
    <g transform="translate(-6 18)">${mascotAt(4, 22, 118, 'happy')}</g>
    <g transform="translate(30 108)">
      <path d="M0 0h44l6 22c0 16-11 27-28 32C5 49-6 38-6 22z" fill="#f7d774" stroke="#2c3b46" stroke-width="3"/>
      ${miniIcon('shield', 10, 10, 24, '#2c3b46', 2)}
    </g>
    <g transform="translate(186 26)">${foxAt(0, 0, 128)}</g>
  `, '#ffffff'),

  victory: frame('#e9f8f1', `
    <g>
      <rect x="40" y="24" width="8" height="14" rx="2" fill="#f2a3b5" transform="rotate(24 44 31)"/>
      <rect x="92" y="16" width="8" height="14" rx="2" fill="#f7d774" transform="rotate(-32 96 23)"/>
      <rect x="212" y="20" width="8" height="14" rx="2" fill="#8fc7ec" transform="rotate(48 216 27)"/>
      <rect x="268" y="44" width="8" height="14" rx="2" fill="#9d7fd6" transform="rotate(-18 272 51)"/>
      <circle cx="62" cy="70" r="4" fill="#f7d774"/>
      <circle cx="248" cy="88" r="5" fill="#f2a3b5"/>
      <circle cx="176" cy="26" r="4" fill="#4bb392"/>
    </g>
    <path d="M0 150h320v30H0z" fill="#d5efe2"/>
    <g transform="translate(176 44)">
      <path d="M-22 0h44v20a22 22 0 0 1-44 0z" fill="#f7d774" stroke="#2c3b46" stroke-width="3"/>
      <path d="M-22 4h-14v7a11 11 0 0 0 11 11M22 4h14v7a11 11 0 0 1-11 11" fill="none" stroke="#2c3b46" stroke-width="2.8"/>
      <path d="M0 42v18M-16 76h32l-4-16h-24z" fill="#e9b83f" stroke="#2c3b46" stroke-width="2.8"/>
      ${miniIcon('star', -9, 4, 18, '#2c3b46', 2)}
    </g>
    ${mascotAt(14, 34, 120, 'happy')}
    <g opacity=".9">${foxAt(240, 84, 82)}</g>
  `, '#ffffff'),

  chat: frame('#e5f1fb', `
    <g transform="translate(112 18)">
      <rect x="0" y="0" width="100" height="140" rx="16" fill="#fffdfd" stroke="#2c3b46" stroke-width="3.4"/>
      <rect x="8" y="12" width="84" height="116" rx="8" fill="#eef5fb"/>
      <circle cx="50" cy="46" r="16" fill="#ccd9e6"/>
      <path d="M34 78c2-10 8-15 16-15s14 5 16 15" fill="#ccd9e6"/>
      <rect x="16" y="92" width="66" height="9" rx="4.5" fill="#d5e3ef"/>
      <rect x="16" y="106" width="44" height="9" rx="4.5" fill="#d5e3ef"/>
    </g>
    <g transform="translate(216 34)">
      <circle cx="30" cy="26" r="16" fill="#ffffff" stroke="#2c3b46" stroke-width="3"/>
      <path d="M24 22q6-8 12 0M24 30q6 6 12 0" stroke="#6b58c2" stroke-width="2.6" fill="none" stroke-linecap="round"/>
      <path d="M30 42v6" stroke="#2c3b46" stroke-width="3"/>
    </g>
    ${miniIcon('question', 250, 96, 26, '#6b58c2', 2.2)}
    ${miniIcon('question', 60, 34, 20, '#4a92cc', 2.2)}
    ${mascotAt(0, 50, 96, 'worried')}
  `, '#ffffff'),
};

export const scene = (name) => SCENES[name] || SCENES.school;

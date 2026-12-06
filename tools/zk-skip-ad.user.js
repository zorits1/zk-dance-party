// ==UserScript==
// @name         Cut The Rug – hirdetés "Kihagyás" gomb (YouTube beágyazott lejátszó)
// @namespace    https://zorits1.github.io/zk-dance-party/
// @version      1.0
// @description  A YouTube beágyazott lejátszóban megkeresi a "Hirdetés kihagyása" gombot, és megnyomja – a Zenetérkép (admin) futtatásához. Csak a saját böngészőben fut.
// @match        https://www.youtube.com/embed/*
// @match        https://www.youtube-nocookie.com/embed/*
// @run-at       document-idle
// @grant        none
// ==/UserScript==
(function () {
  'use strict';
  const SEL = ['.ytp-skip-ad-button', '.ytp-ad-skip-button', '.ytp-ad-skip-button-modern', '.ytp-skip-ad-button__text', 'button[class*="skip-ad"]'];
  const visible = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden' };
  function tick() {
    for (const s of SEL) for (const b of document.querySelectorAll(s)) {
      if (!visible(b)) continue;
      (b.closest('button') || b).click();
      return;
    }
  }
  setInterval(tick, 400);
  new MutationObserver(tick).observe(document.documentElement, { childList: true, subtree: true });
})();

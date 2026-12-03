/* IndiaManga Voice Player: chapter.html me </body> se pehle ye line daalo:
   <script src="voice-player.js"></script>                                  */
(function () {
  var playing = false, speed = 3, acc = 0, last = 0, active = -1, imgs = [], ocr = {};
  var LANG = "hi-IN", OCRLANG = "hin+eng", io, ac;

  function css(el, s) { el.style.cssText = s; return el; }
  function mk(tag, txt, s) { var e = document.createElement(tag); if (txt) e.textContent = txt; return css(e, s || ""); }

  // ---------- Sound effects ----------
  function sfx(n) {
    try {
      ac = ac || new (window.AudioContext || window.webkitAudioContext)();
      var t = ac.currentTime, o = ac.createOscillator(), g = ac.createGain();
      var P = { punch: ["sine", 150, 40, .25, .9], whoosh: ["sawtooth", 200, 1200, .4, .25], boom: ["sine", 80, 25, .9, 1], ding: ["triangle", 1200, 1100, .8, .4] }[n];
      if (!P) return;
      o.type = P[0]; o.connect(g); g.connect(ac.destination);
      o.frequency.setValueAtTime(P[1], t); o.frequency.exponentialRampToValueAtTime(P[2], t + P[3]);
      g.gain.setValueAtTime(P[4] * .5, t); g.gain.exponentialRampToValueAtTime(.001, t + P[3] + .1);
      o.start(t); o.stop(t + P[3] + .15);
    } catch (e) {}
  }
  function pickSfx(text) {
    if (!text) return "whoosh";
    if (/!!|\bBOOM\b|धड़ाम/i.test(text)) return "boom";
    if (/!/.test(text)) return "punch";
    if (/\.\.\.|…/.test(text)) return "ding";
    return "whoosh";
  }

  // ---------- OCR (page ka text) ----------
  function loadTess() {
    return new Promise(function (res, rej) {
      if (window.Tesseract) return res();
      var s = document.createElement("script");
      s.src = "https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.min.js";
      s.onload = res; s.onerror = rej; document.head.appendChild(s);
    });
  }
  function getText(i) {
    var img = imgs[i];
    if (!img) return Promise.resolve("");
    if (img.dataset.voice) return Promise.resolve(img.dataset.voice);
    if (!ocr[i]) {
      ocr[i] = loadTess().then(function () {
        return Tesseract.recognize(img.currentSrc || img.src, OCRLANG);
      }).then(function (r) {
        return (r.data.text || "").replace(/\s+/g, " ").trim();
      }).catch(function () { return ""; });
    }
    return ocr[i];
  }

  // ---------- Voice ----------
  function speak(text) {
    try {
      speechSynthesis.cancel();
      if (!text || text.length < 3) return;
      var u = new SpeechSynthesisUtterance(text);
      u.lang = LANG; speechSynthesis.speak(u);
    } catch (e) {}
  }

  function activate(i) {
    if (i === active) return;
    active = i;
    if (!playing) return;
    getText(i + 1); // agla page pehle se ready
    getText(i).then(function (t) {
      if (i !== active || !playing) return;
      sfx(pickSfx(t)); speak(t);
    });
  }

  function findPages() {
    return Array.prototype.filter.call(document.images, function (im) {
      return im.naturalHeight > 300 && im.clientWidth > 200;
    });
  }

  // ---------- UI ----------
  var bar = css(mk("div"), "position:fixed;right:12px;bottom:calc(77px + env(safe-area-inset-bottom,0px));z-index:99999;display:flex;gap:6px;align-items:center;background:#1c1c20;color:#fff;border:1px solid #444;border-radius:12px;padding:8px;font:14px system-ui,sans-serif");
  var btn = mk("button", "🎧 Voice Play", "background:#e5383b;color:#fff;border:0;border-radius:8px;padding:8px 12px;font:inherit;cursor:pointer");
  var rng = css(mk("input"), "width:80px;display:none"); rng.type = "range"; rng.min = 1; rng.max = 12; rng.value = speed;
  var sel = css(mk("select"), "display:none;background:#121214;color:#fff;border:1px solid #444;border-radius:6px;padding:4px");
  [["hi-IN", "hin+eng", "Hindi"], ["en-US", "eng", "English"]].forEach(function (l) {
    var o = mk("option", l[2]); o.value = l[0] + "|" + l[1]; sel.appendChild(o);
  });
  var note = mk("div", "", "position:fixed;right:12px;bottom:calc(138px + env(safe-area-inset-bottom,0px));z-index:99999;background:#1c1c20;color:#fff;border-radius:8px;padding:6px 10px;font:12px system-ui,sans-serif;display:none");
  bar.appendChild(btn); bar.appendChild(rng); bar.appendChild(sel);
  document.body.appendChild(bar); document.body.appendChild(note);

  rng.oninput = function () { speed = +rng.value; };
  sel.onchange = function () { var p = sel.value.split("|"); LANG = p[0]; OCRLANG = p[1]; ocr = {}; };

  btn.onclick = function () {
    if (playing) {
      playing = false; btn.textContent = "🎧 Voice Play";
      rng.style.display = sel.style.display = "none";
      try { speechSynthesis.cancel(); } catch (e) {}
      return;
    }
    imgs = findPages();
    if (!imgs.length) { note.textContent = "Pages abhi load ho rahe hain, thoda ruko aur dobara dabao."; note.style.display = "block"; setTimeout(function () { note.style.display = "none"; }, 3000); return; }
    if (io) io.disconnect();
    io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) activate(imgs.indexOf(e.target)); });
    }, { threshold: .6 });
    imgs.forEach(function (im) { io.observe(im); });
    playing = true; active = -1; btn.textContent = "⏸ Pause";
    rng.style.display = sel.style.display = "";
    if (ac && ac.resume) ac.resume();
    note.textContent = "Pehle page ka text padh raha hu (OCR)..."; note.style.display = "block";
    getText(0).then(function () { note.style.display = "none"; activate(0); });
  };

  function tick(ts) {
    if (playing) {
      var dt = Math.min(ts - last, 50), talking = false;
      try { talking = speechSynthesis.speaking; } catch (e) {}
      if (!talking) {
        acc += speed * dt / 16;
        var d = Math.floor(acc); acc -= d; if (d) window.scrollBy(0, d);
      }
    }
    last = ts; requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();

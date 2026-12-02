/* Manga Library: shared helpers for index.html, series.html, chapter.html and preview/.
   Plain JavaScript, no libraries. Text is always set with textContent.
   Everything on the pages comes from series.json and series/SLUG/chapters.json. */
(function () {
  'use strict';

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  function getJSON(url) {
    return fetch(url, { cache: 'no-cache' }).then(function (r) {
      if (!r.ok) throw new Error(url + ' ' + r.status);
      return r.json();
    });
  }

  // Only chapters that have pages count as readable; sorted by chapter number.
  function readable(chapters) {
    return (chapters || [])
      .filter(function (c) { return c && c.pages && c.pages.length; })
      .sort(function (a, b) { return a.number - b.number; });
  }

  function loadLibrary() {
    return getJSON('series.json')
      .then(function (d) {
        return (d.series || []).filter(function (s) { return s && s.slug; });
      })
      .catch(function () { return []; });
  }

  function loadChapters(slug) {
    return getJSON('series/' + encodeURIComponent(slug) + '/chapters.json')
      .then(function (d) { return readable(d.chapters); })
      .catch(function () { return []; });
  }

  // Each series gets chapterList: its readable chapters.
  function loadLibraryWithChapters() {
    return loadLibrary().then(function (list) {
      return Promise.all(list.map(function (s) {
        return loadChapters(s.slug).then(function (chs) {
          s.chapterList = chs;
          return s;
        });
      }));
    });
  }

  // The newest readable chapter: latest date, then highest number. Null when there are none.
  function newestChapter(s) {
    var best = null;
    (s.chapterList || []).forEach(function (c) {
      if (!best) { best = c; return; }
      var d = c.date || '';
      var bd = best.date || '';
      if (d > bd || (d === bd && c.number > best.number)) best = c;
    });
    return best;
  }

  // Series that have at least one chapter, newest chapter first.
  function byLatest(list) {
    return list
      .filter(function (s) { return s.chapterList && s.chapterList.length; })
      .sort(function (a, b) {
        var A = newestChapter(a);
        var B = newestChapter(b);
        var da = B.date || '';
        var db = A.date || '';
        if (da !== db) return da < db ? -1 : 1;
        if (A.number !== B.number) return B.number - A.number;
        return a.title.localeCompare(b.title);
      });
  }

  function param(name) {
    return new URLSearchParams(window.location.search).get(name);
  }

  function findBySlug(list, slug) {
    for (var i = 0; i < list.length; i++) {
      if (list[i].slug === slug) return list[i];
    }
    return null;
  }

  // Page addresses. The home page is the library: index.html.
  var HOME = 'index.html';
  function homeUrl() { return HOME; }
  function allUrl() { return HOME + '#library'; }
  function genresUrl() { return HOME + '#genres'; }
  function latestUrl() { return HOME + '#latest'; }
  function seriesUrl(slug) { return 'series.html?s=' + encodeURIComponent(slug); }
  function readUrl(slug, number) {
    return 'chapter.html?s=' + encodeURIComponent(slug) + '&ch=' + number;
  }
  function assetUrl(slug, path) { return 'series/' + encodeURIComponent(slug) + '/' + path; }

  function pad(n) { return String(n).padStart(2, '0'); }
  function chapterName(c) { return c.title || ('Chapter ' + c.number); }
  function countText(n) { return n + (n === 1 ? ' chapter' : ' chapters'); }

  function initials(title) {
    var words = String(title || '').trim().split(/\s+/).filter(Boolean);
    return words.slice(0, 2).map(function (w) { return w.charAt(0); }).join('').toUpperCase() || 'M';
  }

  // Cover image, or a placeholder panel with the title when there is no cover yet.
  function cover(series) {
    var box = el('div', 'cover');
    if (series.cover) {
      var img = el('img');
      img.src = assetUrl(series.slug, series.cover);
      img.alt = series.title + ' cover';
      img.loading = 'lazy';
      img.decoding = 'async';
      box.appendChild(img);
    } else {
      var ph = el('div', 'cover-ph');
      ph.setAttribute('aria-hidden', 'true');
      ph.appendChild(el('span', 'cover-ph-mark', initials(series.title)));
      var text = el('div', 'cover-ph-text');
      text.appendChild(el('span', 'cover-ph-title', series.title));
      if (series.title_hi) {
        var hi = el('span', 'cover-ph-hi', series.title_hi);
        hi.lang = 'hi';
        text.appendChild(hi);
      }
      ph.appendChild(text);
      box.appendChild(ph);
    }
    return box;
  }

  function tags(genres, max) {
    var wrap = el('div', 'tags');
    (genres || []).slice(0, max || (genres || []).length).forEach(function (g) {
      wrap.appendChild(el('span', 'tag', g));
    });
    return wrap;
  }

  function statusBadge(series) {
    return el('span', 'badge', series.status || 'Ongoing');
  }

  // A disabled button for "not out yet".
  function comingSoon(extraClass) {
    var b = el('span', 'btn btn-off' + (extraClass ? ' ' + extraClass : ''), 'Coming soon');
    b.setAttribute('aria-disabled', 'true');
    return b;
  }

  // Breadcrumb trail inside a <nav>. items: [{label, href}]; the last item is the
  // current page and is never a link. An empty nav stays hidden.
  function crumbs(nav, items) {
    nav.textContent = '';
    var ol = el('ol', 'crumbs-list');
    items.forEach(function (it, i) {
      var li = el('li');
      var last = i === items.length - 1;
      var node;
      if (!last && it.href) {
        node = el('a', '', it.label);
        node.href = it.href;
      } else {
        node = el('span', '', it.label);
        node.setAttribute('aria-current', 'page');
      }
      li.appendChild(node);
      ol.appendChild(li);
    });
    nav.appendChild(ol);
    nav.hidden = !items.length;
  }

  window.MangaLib = {
    el: el,
    loadLibrary: loadLibrary,
    loadLibraryWithChapters: loadLibraryWithChapters,
    loadChapters: loadChapters,
    readable: readable,
    newestChapter: newestChapter,
    byLatest: byLatest,
    param: param,
    findBySlug: findBySlug,
    homeUrl: homeUrl,
    allUrl: allUrl,
    genresUrl: genresUrl,
    latestUrl: latestUrl,
    seriesUrl: seriesUrl,
    readUrl: readUrl,
    assetUrl: assetUrl,
    pad: pad,
    chapterName: chapterName,
    countText: countText,
    cover: cover,
    tags: tags,
    statusBadge: statusBadge,
    comingSoon: comingSoon,
    crumbs: crumbs
  };
})();

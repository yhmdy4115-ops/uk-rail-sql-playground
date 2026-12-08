/* Tableau Live tab: mounts the standalone renderer built from the .twbx.
   The bundle is loaded the first time this tab is opened, not on first paint. */
(function () {
  'use strict';

  var BASE = 'ukrail-tableau-live/';
  var ORDER = [
    ['revenue-overview', 'Revenue Overview'],
    ['operations', 'Operations Analysis'],
    ['routes-stations', 'Routes & Stations Analysis'],
    ['passenger-ticketing', 'Passenger & Ticketing Analysis'],
    ['story', 'Story']
  ];
  var FILES = [
    BASE + 'engine/ukrail-engine.css',
    BASE + 'data/ukrail-data.js',
    BASE + 'engine/ukrail-engine.js',
    BASE + 'dashboards/revenue-overview.js',
    BASE + 'dashboards/operations.js',
    BASE + 'dashboards/routes-stations.js',
    BASE + 'dashboards/passenger-ticketing.js',
    BASE + 'dashboards/story.js'
  ];

  var loaded = null;
  var current = 'revenue-overview';
  var HOST = null;

  function vq(path) {
    var v = (window.__V || {})[path];
    return v ? '?v=' + v : '';
  }

  function loadOne(path) {
    return new Promise(function (res, rej) {
      var href = path + vq(path);
      if (/\.css$/.test(path)) {
        var l = document.createElement('link');
        l.rel = 'stylesheet';
        l.href = href;
        l.onload = res;
        l.onerror = rej;
        document.head.appendChild(l);
        return;
      }
      var s = document.createElement('script');
      s.src = href;
      s.onload = res;
      s.onerror = rej;
      document.head.appendChild(s);
    });
  }

  function ensureLoaded() {
    if (loaded) return loaded;
    loaded = FILES.reduce(function (p, f) {
      return p.then(function () { return loadOne(f); });
    }, Promise.resolve());
    return loaded;
  }

  function pills(bar) {
    bar.innerHTML = ORDER.map(function (o) {
      return '<button type="button" class="tbl-pill' + (o[0] === current ? ' on' : '') +
        '" data-tb="' + o[0] + '">' + o[1] + '</button>';
    }).join('');
    bar.querySelectorAll('[data-tb]').forEach(function (b) {
      b.addEventListener('click', function () { show(b.getAttribute('data-tb')); });
    });
  }

  function show(id) {
    current = id;
    var bar = HOST.querySelector('#tblbar');
    var host = HOST.querySelector('#tblhost');
    pills(bar);
    host.innerHTML = '';
    if (id === 'story') {
      var el = document.createElement('div');
      host.appendChild(el);
      if (window.UKRAIL && window.UKRAIL.mountStory) window.UKRAIL.mountStory(el);
      return;
    }
    var d = document.createElement('div');
    d.setAttribute('data-ukrail-dashboard', id);
    host.appendChild(d);
    if (window.UKRAIL && window.UKRAIL.mountAll) window.UKRAIL.mountAll();
  }

  function build(panel) {
    if (panel.dataset.built) return;
    panel.dataset.built = '1';
    HOST = panel;
    panel.innerHTML =
      '<div class="tblwrap">' +
      '<div class="tblbar-row"><div class="tblbar" id="tblbar"></div>' +
      '<button class="lvreset" id="tblreset" type="button">Reset</button></div>' +
      '<div class="tblhost" id="tblhost"><div class="lvnote">opening the workbook\u2026</div></div>' +
      '<div class="lvfoot"><span class="lvhonest">Live rebuild by this site from its own data, laid out from the .twbx. ' +
      'Not Tableau running here.</span></div>' +
      '</div>';
    panel.querySelector('#tblreset').addEventListener('click', function () { show(current); });
    pills(panel.querySelector('#tblbar'));
    ensureLoaded().then(function () {
      show(current);
    }).catch(function (e) {
      panel.querySelector('#tblhost').innerHTML =
        '<div class="lvnote bad">could not open the workbook: ' + (e && e.message ? e.message : 'load failed') + '</div>';
    });
  }

  window.TBLive = { build: build };
})();

/* Excel Live tab: mounts the standalone renderer built from the .xlsx.
   The bundle is loaded the first time this tab is opened, not on first paint. */
(function () {
  'use strict';

  var BASE = 'ukrail-excel-live/';
  var FILES = [
    BASE + 'uk-rail-dashboard.css',
    BASE + 'data/uk-rail-data.js',
    BASE + 'uk-rail-engine.js',
    BASE + 'uk-rail-charts.js',
    BASE + 'uk-rail-dashboard.js',
    BASE + 'uk-rail-sheets.js'
  ];

  var loaded = null;
  var current = '01_Dashboard';
  var HOST = null;
  var dash = null;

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

  function sheetOrder() {
    var o = (window.UKRailSheets && window.UKRailSheets.order) || [];
    if (o.indexOf('01_Dashboard') < 0) o = ['01_Dashboard'].concat(o);
    return o;
  }

  function pills(bar) {
    bar.innerHTML = sheetOrder().map(function (name) {
      return '<button type="button" class="tbl-pill' + (name === current ? ' on' : '') +
        '" data-xl="' + name + '">' + name.replace(/_/g, ' ') + '</button>';
    }).join('');
    bar.querySelectorAll('[data-xl]').forEach(function (b) {
      b.addEventListener('click', function () { show(b.getAttribute('data-xl')); });
    });
  }

  function show(name) {
    current = name;
    var bar = HOST.querySelector('#xlbar');
    var host = HOST.querySelector('#xlhost');
    pills(bar);
    if (dash) { try { dash.destroy(); } catch (e) {} dash = null; }
    host.innerHTML = '';
    if (name === '01_Dashboard') {
      /* the sheet is 2025x925; give the host its scaled height so nothing at the
         bottom of the rail is cut off, and let the panel scroll if it must */
      var wpx = host.clientWidth || 1000;
      host.style.height = Math.round(wpx * 925 / 2025 + 18) + 'px';
      var d = document.createElement('div');
      host.appendChild(d);
      if (window.UKRailDashboard) dash = window.UKRailDashboard.mount(d, { fit: true, imgBase: BASE + 'img/' });
    } else if (window.UKRailSheets) {
      window.UKRailSheets.render(name, host);
      /* the pivot sheets draw the workbook's own nav icons with paths relative to the
         bundle root; the site serves the bundle from a subfolder, so re-base them */
      host.querySelectorAll('img').forEach(function (i) {
        var src = i.getAttribute('src') || '';
        if (src.indexOf('img/') === 0) i.setAttribute('src', BASE + src);
      });
    }
  }

  function build(panel) {
    if (panel.dataset.built) return;
    panel.dataset.built = '1';
    HOST = panel;
    panel.innerHTML =
      '<div class="tblwrap">' +
      '<div class="tblbar-row"><div class="tblbar" id="xlbar"></div>' +
      '<button class="lvreset" id="xlreset" type="button">Reset</button></div>' +
      '<div class="tblhost xlhost" id="xlhost"><div class="lvnote">opening the workbook\u2026</div></div>' +
      '<div class="lvfoot"><span class="lvhonest">Live rebuild by this site from its own data, laid out from the .xlsx. ' +
      'Not Excel running here.</span></div>' +
      '</div>';
    panel.querySelector('#xlreset').addEventListener('click', function () { show(current); });
    ensureLoaded().then(function () {
      /* the sheets module mounts its own hidden dashboard with a relative img base;
         point every mount at the bundle folder so nothing requests /img/ */
      if (window.UKRailDashboard && !window.UKRailDashboard.__based) {
        var _m = window.UKRailDashboard.mount;
        window.UKRailDashboard.mount = function (el, opts) {
          opts = opts || {};
          var base = opts.imgBase || 'img/';
          if (base.indexOf('img/') === 0) opts.imgBase = BASE + base;
          return _m(el, opts);
        };
        window.UKRailDashboard.__based = true;
      }
      show(current);
      window.addEventListener('resize', function () {
        if (dash && current === '01_Dashboard') { try { dash.refresh(); } catch (e) {} }
      });
    }).catch(function (e) {
      panel.querySelector('#xlhost').innerHTML =
        '<div class="lvnote bad">could not open the workbook: ' + (e && e.message ? e.message : 'load failed') + '</div>';
    });
  }

  window.XLLive = { build: build };
})();

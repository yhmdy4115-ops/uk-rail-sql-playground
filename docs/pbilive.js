/* The site's own live version of the Power BI report's four chart pages.
   Every number comes from this site's warehouse (railway.sqlite) with the
   same measures the .pbix defines, read in the browser with sql.js. */
(function () {
  'use strict';

  var SQLJS = null, DB = null, bootP = null;
  var C = { orange: '#E88B1A', sky: '#7FB3E8', violet: '#9C86F5', amber: '#E8B01A', teal: '#2FBF9F', grey: '#7C8FA8' };

  function vq(k) { return (window.__V && window.__V[k]) || '1'; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

  function gunzip(url) {
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error(url + ' ' + r.status);
      return r.arrayBuffer();
    }).then(function (buf) {
      if (!window.DecompressionStream) throw new Error('this browser cannot unzip the database');
      return new Response(new Response(buf).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
    }).then(function (a) { return new Uint8Array(a); });
  }
  function lib() {
    if (window.initSqlJs) return window.initSqlJs({ locateFile: function (f) { return 'vendor/' + f; } });
    return new Promise(function (res, rej) {
      var s = document.createElement('script');
      s.src = 'vendor/sql-wasm.js?v=' + vq('wasmjs');
      s.onload = function () { window.initSqlJs({ locateFile: function (f) { return 'vendor/' + f; } }).then(res, rej); };
      s.onerror = rej;
      document.head.appendChild(s);
    });
  }

  var VIEW = [
    'CREATE VIEW v AS SELECT',
    '  f.price AS price, f.lead_time_days AS lead, f.delay_minutes AS delay_minutes,',
    '  f.is_delayed AS is_delayed, f.is_cancelled AS is_cancelled,',
    '  CAST(substr(f.departure_time,1,2) AS INTEGER) AS dep_hour,',
    '  d.full_date AS jdate, d.month_num AS month_no, d.month_name AS month_name,',
    '  d.day_name AS day_name, d.day_of_week AS day_of_week,',
    '  ds1.station_name AS dep_station, ds2.station_name AS arr_station,',
    '  ds1.station_name || \' -> \' || ds2.station_name AS journey_route,',
    '  replace(replace(replace(replace(replace(ds1.station_name || \' -> \' || ds2.station_name,',
    '    \'London \', \'\'), \'Liverpool Lime Street\', \'Liverpool\'),',
    '    \'Manchester Piccadilly\', \'Manchester\'), \'Birmingham New Street\', \'Birmingham\'),',
    '    \' -> \', \' \u2192 \') AS route_short,',
    '  tp.ticket_class AS ticket_class, tp.ticket_type AS ticket_type, tp.railcard AS railcard,',
    '  tp.purchase_type AS purchase_type, tp.payment_method AS payment_method,',
    '  js.journey_status AS journey_status, js.reason_for_delay AS reason_for_delay,',
    '  js.refund_request AS refund_request,',
    '  CASE WHEN f.delay_minutes <= 0 THEN NULL',
    '       WHEN f.delay_minutes <= 15 THEN \'1\u201315 min\'',
    '       WHEN f.delay_minutes <= 30 THEN \'16\u201330 min\'',
    '       WHEN f.delay_minutes <= 60 THEN \'31\u201360 min\'',
    '       WHEN f.delay_minutes <= 120 THEN \'61\u2013120 min\'',
    '       ELSE \'120+ min\' END AS delay_bucket',
    'FROM fact_journeys f',
    'JOIN dim_date d ON d.date_key = f.journey_date_key',
    'JOIN dim_station ds1 ON ds1.station_key = f.departure_station_key',
    'JOIN dim_station ds2 ON ds2.station_key = f.arrival_station_key',
    'JOIN dim_ticket_payment tp ON tp.ticket_payment_key = f.ticket_payment_key',
    'JOIN dim_journey_status js ON js.journey_status_key = f.journey_status_key'
  ].join('\n');

  function boot() {
    if (bootP) return bootP;
    bootP = Promise.all([lib(), gunzip('railway.sqlite.gz?v=' + vq('dbgz'))]).then(function (a) {
      SQLJS = a[0];
      DB = new SQLJS.Database(a[1]);
      DB.exec(VIEW);
      return DB;
    });
    return bootP;
  }

  function rows(sql, args) {
    var st = DB.prepare(sql);
    if (args && args.length) st.bind(args);
    var out = [];
    while (st.step()) out.push(st.getAsObject());
    st.free();
    return out;
  }
  function one(sql, args) { var r = rows(sql, args); return r.length ? r[0] : {}; }

  /* ---------- filter state ---------- */
  var DIM = {
    ticket_type: 'ticket_type', purchase_type: 'purchase_type', ticket_class: 'ticket_class',
    railcard: 'railcard', journey_status: 'journey_status', reason_for_delay: 'reason_for_delay',
    month_name: 'month_name', day_name: 'day_name', delay_bucket: 'delay_bucket',
    dep_hour: 'dep_hour', journey_route: 'journey_route', route_short: 'route_short', jdate: 'jdate'
  };
  var LABEL = {
    ticket_type: 'Ticket Type', purchase_type: 'Purchase Type', ticket_class: 'Ticket Class',
    railcard: 'Railcard', journey_status: 'Journey Status', reason_for_delay: 'Reason for Delay',
    month_name: 'Month', day_name: 'Day', delay_bucket: 'Delay Bucket', dep_hour: 'Departure Hour',
    journey_route: 'Journey Route', route_short: 'Route Short', jdate: 'Date'
  };
  var S = { page: 'overview', filters: {}, highlight: null };

  function where(except) {
    var parts = ['1=1'], args = [];
    Object.keys(S.filters).forEach(function (k) {
      if (except && except.indexOf(k) >= 0) return;
      parts.push(DIM[k] + ' = ?');
      args.push(S.filters[k]);
    });
    return { sql: parts.join(' AND '), args: args };
  }

  /* ---------- formatting ---------- */
  function n0(v) { return (v === null || v === undefined || isNaN(v)) ? '\u2014' : Math.round(v).toLocaleString('en-GB'); }
  function money(v) { return (v === null || isNaN(v)) ? '\u2014' : '\u00a3' + Number(v).toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function money0(v) { return (v === null || isNaN(v)) ? '\u2014' : '\u00a3' + Math.round(v).toLocaleString('en-GB'); }
  function pct(v) { return (v === null || isNaN(v)) ? '\u2014' : (v * 100).toFixed(2) + '%'; }
  function dec1(v) { return (v === null || isNaN(v)) ? '\u2014' : Number(v).toFixed(1); }

  /* ---------- measures over the filtered set ---------- */
  function measures(except) {
    var w = where(except);
    var r = one(
      'SELECT COUNT(*) n, SUM(price) rev, SUM(is_delayed) dl, SUM(is_cancelled) cx,' +
      ' SUM(CASE WHEN refund_request = \'Yes\' THEN 1 ELSE 0 END) rf,' +
      ' SUM(CASE WHEN refund_request = \'Yes\' AND journey_status IN (\'Delayed\',\'Cancelled\') THEN 1 ELSE 0 END) rfd,' +
      ' MAX(lead) mx, AVG(lead) av, SUM(CASE WHEN lead = 0 THEN 1 ELSE 0 END) same,' +
      ' SUM(CASE WHEN lead >= 7 THEN 1 ELSE 0 END) early,' +
      ' SUM(CASE WHEN purchase_type = \'Online\' THEN 1 ELSE 0 END) onl,' +
      ' SUM(CASE WHEN railcard <> \'None\' THEN 1 ELSE 0 END) rlc,' +
      ' COUNT(DISTINCT jdate) days,' +
      ' SUM(CASE WHEN journey_status = \'On Time\' THEN 1 ELSE 0 END) ontime' +
      ' FROM v WHERE ' + w.sql, w.args);
    r.disrupted = (r.dl || 0) + (r.cx || 0);
    return r;
  }

  /* ---------- plotly helpers ---------- */
  var BASE = {
    paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
    font: { color: '#C6D5E8', family: 'inherit', size: 11 },
    margin: { l: 8, r: 12, t: 8, b: 8 },
    hoverlabel: { bgcolor: '#12203a', bordercolor: 'rgba(232,139,26,.5)', font: { color: '#F3E3CB', size: 12 } },
    showlegend: false
  };
  var AX = { gridcolor: 'rgba(255,255,255,.07)', zeroline: false, tickfont: { size: 10.5 }, automargin: true };
  function plot(el, traces, layout) {
    var L = Object.assign({}, BASE, layout || {});
    L.xaxis = Object.assign({}, AX, (layout && layout.xaxis) || {});
    L.yaxis = Object.assign({}, AX, (layout && layout.yaxis) || {});
    Plotly.react(el, traces, L, { displayModeBar: false, responsive: true, displaylogo: false });
  }

  function card(label, value, sub) {
    return '<div class="lvcard"><div class="lvk">' + esc(label) + '</div><div class="lvv">' + value + '</div>'
      + (sub ? '<div class="lvs">' + esc(sub) + '</div>' : '') + '</div>';
  }
  function box(title, sub, id, cls) {
    return '<div class="lvbox ' + (cls || '') + '"><div class="lvb-h">' + esc(title)
      + (sub ? '<span class="lvb-s">' + esc(sub) + '</span>' : '') + '</div>'
      + '<div class="lvplot" id="' + id + '"></div></div>';
  }

  function clickHandler(el, dim, value, page) {
    el.removeAllListeners && el.removeAllListeners('plotly_click');
    el.on('plotly_click', function (d) {
      var pt = (d && d.points && d.points[0]) ? d.points[0] : null;
      if (!pt) return;
      var v = pt.customdata;
      if (v === undefined || v === null) v = pt.label;
      if (v === undefined || v === null) return;
      var key = v;
      while (key && typeof key === 'object' && key.length) key = key[0];
      if (S.filters[dim] === key) delete S.filters[dim];
      else S.filters[dim] = key;
      S.highlight = (S.filters[dim] === key) ? { dim: dim, value: key } : null;
      render(page);
    });
  }

  /* ---------- pages ---------- */
  var PAGES = [
    { key: 'overview', name: 'Overview', ar: '\u0646\u0641\u0633 \u0627\u0644\u0635\u0641\u062d\u0629: \u062b\u0644\u0627\u062b\u0629 \u0623\u0631\u0642\u0627\u0645 \u0648\u062f\u0627\u0626\u0631\u0629 \u0627\u0644\u062d\u0627\u0644\u0629.' },
    { key: 'revenue', name: 'Revenue & Routes', ar: '\u0627\u0644\u0625\u064a\u0631\u0627\u062f\u0627\u062a \u0648\u0627\u0644\u062e\u0637\u0648\u0637\u060c \u0628\u0646\u0641\u0633 \u0627\u0644\u0645\u0642\u0627\u064a\u064a\u0633.' },
    { key: 'tickets', name: 'Tickets & Customers', ar: '\u0627\u0644\u062a\u0630\u0627\u0643\u0631 \u0648\u0627\u0644\u0639\u0645\u0644\u0627\u0621\u060c \u0628\u0646\u0641\u0633 \u0627\u0644\u0645\u0642\u0627\u064a\u064a\u0633.' },
    { key: 'performance', name: 'Performance & Refunds', ar: '\u0627\u0644\u0623\u062f\u0627\u0621 \u0648\u0627\u0644\u0627\u0633\u062a\u0631\u062f\u0627\u062f\u0627\u062a\u060c \u0628\u0646\u0641\u0633 \u0627\u0644\u0645\u0642\u0627\u064a\u064a\u0633.' }
  ];

  function pageOverview(root) {
    var m = measures();
    var h = '<div class="lvrow">'
      + card('Total Tickets', n0(m.n), 'COUNTROWS(Fact_Rides)')
      + card('Total Revenue', money0(m.rev), 'SUM(Price)')
      + card('On Time %', pct(m.ontime / m.n), 'On Time Rides / Total Rides')
      + '</div>';
    h += '<div class="lvrow2">'
      + '<div class="lvbox"><div class="lvb-h">Booking lead time snapshot<span class="lvb-s">four measures on days in advance</span></div>'
      + '<table class="lvt"><tbody>'
      + '<tr><td>Max Days in Advance</td><td>' + n0(m.mx) + '</td></tr>'
      + '<tr><td>Same-Day Booking %</td><td>' + pct(m.same / m.n) + '</td></tr>'
      + '<tr><td>Avg Days in Advance</td><td>' + dec1(m.av) + '</td></tr>'
      + '<tr><td>Early Booking % (7+ days)</td><td>' + pct(m.early / m.n) + '</td></tr>'
      + '</tbody></table></div>'
      + box('Journey status by total revenue', 'click a slice to filter the other visuals', 'lv-ov-donut') + '</div>';
    root.innerHTML = h;

    var r = rows('SELECT journey_status k, SUM(price) v FROM v WHERE ' + where().sql + ' GROUP BY 1 ORDER BY v DESC', where().args);
    plot(root.querySelector('#lv-ov-donut'), [{
      type: 'pie', hole: .55, labels: r.map(function (x) { return x.k; }), values: r.map(function (x) { return x.v; }),
      customdata: r.map(function (x) { return [x.k]; }),
      marker: { colors: [C.orange, C.sky, C.violet], line: { color: '#0B172F', width: 2 } },
      textinfo: 'label+percent', textfont: { size: 11.5, color: '#0B172F' },
      hovertemplate: '%{label}<br>\u00a3%{value:,.0f}<extra></extra>'
    }], { margin: { l: 6, r: 6, t: 6, b: 6 }, showlegend: false });
    clickHandler(root.querySelector('#lv-ov-donut'), 'journey_status', null, 'overview');
  }

  function pageRevenue(root) {
    var m = measures();
    var h = '<div class="lvrow">'
      + card('Total Revenue', money0(m.rev), 'SUM(Price)')
      + card('Avg Ticket Price', money(m.rev / m.n), 'Total Revenue / Total Rides')
      + card('Avg Daily Revenue', money(m.rev / (m.days || 1)), 'Total Revenue / Active Days, ' + n0(m.days) + ' active days')
      + card('Total Tickets', n0(m.n), 'COUNTROWS(Fact_Rides)')
      + '</div>';
    h += slicerHTML('month_name', 'Month');
    h += '<div class="lvrow2">' + box('Total revenue by date, with its 7-day average', 'click a day to filter', 'lv-rv-line', 'wide') + '</div>';
    h += '<div class="lvrow3">'
      + box('Daily revenue analysis: average daily revenue by day of week', 'click a bar to filter', 'lv-rv-day')
      + box('Revenue by ticket class', 'click a slice to filter', 'lv-rv-class')
      + box('Top 10 routes by total revenue', 'click a bar to filter', 'lv-rv-route')
      + '</div>';
    root.innerHTML = h;
    wireSlicers(root, 'revenue');

    var w = where(['jdate']);
    var ser = rows('SELECT jdate d, SUM(price) v FROM v WHERE ' + w.sql + ' GROUP BY 1 ORDER BY 1', w.args);
    var a7 = [], run = [];
    ser.forEach(function (x, i) {
      run.push(x.v);
      var from = Math.max(0, i - 6);
      var sum = 0;
      for (var k = from; k <= i; k++) sum += run[k];
      a7.push(sum / (i - from + 1));
    });
    var dates = ser.map(function (x) { return String(x.d).slice(0, 10); });
    plot(root.querySelector('#lv-rv-line'), [
      { type: 'scatter', mode: 'lines', name: 'Total Revenue', x: dates, y: ser.map(function (x) { return x.v; }),
        line: { color: C.orange, width: 1.4 }, customdata: ser.map(function (x) { return [String(x.d).slice(0, 10)]; }),
        hovertemplate: '%{x}<br>Total Revenue \u00a3%{y:,.0f}<extra></extra>' },
      { type: 'scatter', mode: 'lines', name: 'Revenue 7D Avg', x: dates, y: a7,
        line: { color: C.sky, width: 2 }, hoverinfo: 'skip' }
    ], {
      showlegend: true, legend: { orientation: 'h', y: 1.12, x: 0, font: { size: 10.5, color: '#9FB4CE' } },
      margin: { l: 8, r: 8, t: 26, b: 8 },
      yaxis: { tickprefix: '\u00a3', tickformat: ',.0f' }
    });
    clickHandler(root.querySelector('#lv-rv-line'), 'jdate', null, 'revenue');

    var w2 = where(['day_name']);
    var day = rows('SELECT day_name k, day_of_week o, SUM(price) v, COUNT(DISTINCT jdate) d FROM v WHERE ' + w2.sql + ' GROUP BY 1,2 ORDER BY 2', w2.args);
    plot(root.querySelector('#lv-rv-day'), [{
      type: 'bar', x: day.map(function (x) { return x.k; }), y: day.map(function (x) { return x.v / (x.d || 1); }),
      customdata: day.map(function (x) { return [x.k]; }),
      marker: { color: C.orange }, hovertemplate: '%{x}<br>Avg daily revenue \u00a3%{y:,.2f}<extra></extra>'
    }], { yaxis: { tickprefix: '\u00a3', tickformat: ',.0f' }, xaxis: { tickangle: 0 } });
    clickHandler(root.querySelector('#lv-rv-day'), 'day_name', null, 'revenue');

    var w3 = where(['ticket_class']);
    var cls = rows('SELECT ticket_class k, SUM(price) v FROM v WHERE ' + w3.sql + ' GROUP BY 1 ORDER BY v DESC', w3.args);
    plot(root.querySelector('#lv-rv-class'), [{
      type: 'pie', hole: .55, labels: cls.map(function (x) { return x.k; }), values: cls.map(function (x) { return x.v; }),
      customdata: cls.map(function (x) { return [x.k]; }),
      marker: { colors: [C.orange, C.violet], line: { color: '#0B172F', width: 2 } },
      textinfo: 'label+percent', textfont: { size: 11.5, color: '#0B172F' },
      hovertemplate: '%{label}<br>\u00a3%{value:,.0f}<extra></extra>'
    }], { margin: { l: 6, r: 6, t: 6, b: 6 } });
    clickHandler(root.querySelector('#lv-rv-class'), 'ticket_class', null, 'revenue');

    var w4 = where(['journey_route']);
    var rt = rows('SELECT journey_route k, SUM(price) v FROM v WHERE ' + w4.sql + ' GROUP BY 1 ORDER BY v DESC LIMIT 10', w4.args);
    rt.reverse();
    plot(root.querySelector('#lv-rv-route'), [{
      type: 'bar', orientation: 'h', x: rt.map(function (x) { return x.v; }),
      y: rt.map(function (x) { return String(x.k).replace(' -> ', ' \u2192 '); }),
      customdata: rt.map(function (x) { return [x.k]; }),
      marker: { color: C.sky }, hovertemplate: '%{y}<br>\u00a3%{x:,.0f}<extra></extra>'
    }], { margin: { l: 8, r: 14, t: 8, b: 8 }, xaxis: { tickprefix: '\u00a3', tickformat: ',.0f' } });
    clickHandler(root.querySelector('#lv-rv-route'), 'journey_route', null, 'revenue');
  }

  function pageTickets(root) {
    var m = measures();
    var h = '<div class="lvrow">'
      + card('Total Tickets', n0(m.n), 'COUNTROWS(Fact_Rides)')
      + card('Avg Ticket Price', money(m.rev / m.n), 'Total Revenue / Total Rides')
      + card('Online Share %', pct(m.onl / m.n), 'Online Rides / Total Rides')
      + card('Railcard Usage %', pct(m.rlc / m.n), 'Railcard Rides / Total Rides')
      + '</div>';
    h += slicerHTML('ticket_type', 'Ticket Type');
    h += '<div class="lvrow2">' + box('Tickets sold and average price by ticket type', 'click a column to filter', 'lv-tk-combo', 'wide') + '</div>';
    h += '<div class="lvrow3">'
      + box('Average ticket price by railcard type', 'click a bar to filter', 'lv-tk-rail')
      + box('Total rides by departure hour', 'click a bar to filter', 'lv-tk-hour')
      + box('Total rides by purchase type', 'click a slice to filter', 'lv-tk-purchase')
      + '</div>';
    root.innerHTML = h;
    wireSlicers(root, 'tickets');

    var w = where(['ticket_type']);
    var tt = rows('SELECT ticket_type k, COUNT(*) n, AVG(price) a FROM v WHERE ' + w.sql + ' GROUP BY 1 ORDER BY n DESC', w.args);
    plot(root.querySelector('#lv-tk-combo'), [
      { type: 'bar', name: 'Total Rides', x: tt.map(function (x) { return x.k; }), y: tt.map(function (x) { return x.n; }),
        customdata: tt.map(function (x) { return [x.k]; }), marker: { color: C.orange },
        hovertemplate: '%{x}<br>Total Rides %{y:,}<extra></extra>' },
      { type: 'scatter', mode: 'lines+markers', name: 'Avg Ticket Price', x: tt.map(function (x) { return x.k; }),
        y: tt.map(function (x) { return x.a; }), yaxis: 'y2', line: { color: C.sky, width: 2 },
        marker: { size: 8, color: C.sky }, hovertemplate: '%{x}<br>Avg Ticket Price \u00a3%{y:,.2f}<extra></extra>' }
    ], {
      showlegend: true, legend: { orientation: 'h', y: 1.14, x: 0, font: { size: 10.5, color: '#9FB4CE' } },
      margin: { l: 8, r: 42, t: 26, b: 8 },
      yaxis: { title: { text: 'Total Rides', font: { size: 10 } }, tickformat: ',.0f' },
      yaxis2: { overlaying: 'y', side: 'right', showgrid: false, tickprefix: '\u00a3', tickformat: ',.0f', tickfont: { size: 10.5 }, automargin: true }
    });
    clickHandler(root.querySelector('#lv-tk-combo'), 'ticket_type', null, 'tickets');

    var w2 = where(['railcard']);
    var rc = rows('SELECT railcard k, AVG(price) a, COUNT(*) n FROM v WHERE ' + w2.sql + ' GROUP BY 1 ORDER BY a DESC', w2.args);
    rc.reverse();
    plot(root.querySelector('#lv-tk-rail'), [{
      type: 'bar', orientation: 'h', x: rc.map(function (x) { return x.a; }), y: rc.map(function (x) { return x.k; }),
      customdata: rc.map(function (x) { return [x.k]; }), marker: { color: C.violet },
      hovertemplate: '%{y}<br>Avg Ticket Price \u00a3%{x:,.2f}<extra></extra>'
    }], { xaxis: { tickprefix: '\u00a3', tickformat: ',.0f' } });
    clickHandler(root.querySelector('#lv-tk-rail'), 'railcard', null, 'tickets');

    var w3 = where(['dep_hour']);
    var hr = rows('SELECT dep_hour k, COUNT(*) n FROM v WHERE ' + w3.sql + ' GROUP BY 1 ORDER BY n DESC', w3.args);
    plot(root.querySelector('#lv-tk-hour'), [{
      type: 'bar', x: hr.map(function (x) { return String(x.k); }), y: hr.map(function (x) { return x.n; }),
      customdata: hr.map(function (x) { return [x.k]; }), marker: { color: C.teal },
      hovertemplate: '%{x}:00<br>Total Rides %{y:,}<extra></extra>'
    }], { xaxis: { type: 'category', title: { text: 'Departure hour', font: { size: 10 } }, tickfont: { size: 9.5 } }, yaxis: { tickformat: ',.0f' } });
    clickHandler(root.querySelector('#lv-tk-hour'), 'dep_hour', null, 'tickets');

    var w4 = where(['purchase_type']);
    var pt = rows('SELECT purchase_type k, COUNT(*) n FROM v WHERE ' + w4.sql + ' GROUP BY 1 ORDER BY n DESC', w4.args);
    plot(root.querySelector('#lv-tk-purchase'), [{
      type: 'pie', hole: .55, labels: pt.map(function (x) { return x.k; }), values: pt.map(function (x) { return x.n; }),
      customdata: pt.map(function (x) { return [x.k]; }),
      marker: { colors: [C.orange, C.sky], line: { color: '#0B172F', width: 2 } },
      textinfo: 'label+percent', textfont: { size: 11.5, color: '#0B172F' },
      hovertemplate: '%{label}<br>Total Rides %{value:,}<extra></extra>'
    }], { margin: { l: 6, r: 6, t: 6, b: 6 } });
    clickHandler(root.querySelector('#lv-tk-purchase'), 'purchase_type', null, 'tickets');
  }

  function pagePerformance(root) {
    var m = measures();
    var h = '<div class="lvrow">'
      + card('On Time %', pct(m.ontime / m.n), 'On Time Rides / Total Rides')
      + card('Cancelled %', pct(m.cx / m.n), 'Cancelled Rides / Total Rides')
      + card('Delayed %', pct(m.dl / m.n), 'Delayed Rides / Total Rides')
      + card('Refund Rate (disrupted)', pct(m.rfd / (m.disrupted || 1)), 'refunds on delayed + cancelled / disrupted')
      + '</div>';
    h += slicerHTML('reason_for_delay', 'Reason for Delay') + slicerHTML('month_name', 'Month');
    h += '<div class="lvrow2">' + box('Delayed %, Cancelled % and On Time % by month', 'click a month to filter', 'lv-pf-month', 'wide') + '</div>';
    h += '<div class="lvrow3">'
      + box('Monthly journey status breakdown', 'click a slice to filter', 'lv-pf-status')
      + box('Refund rate: cancelled vs. delayed rides', 'click a bar to filter', 'lv-pf-refund')
      + box('Disruptions by reason: delayed vs. cancelled', 'click a bar to filter', 'lv-pf-reason')
      + '</div>';
    h += '<div class="lvrow2">' + box('Disruption rate across top routes', 'click a bar to filter', 'lv-pf-route', 'wide') + '</div>';
    h += '<div class="lvrow2">' + box('Delayed rides by duration range', 'click a bar to filter', 'lv-pf-bucket', 'wide') + '</div>';
    root.innerHTML = h;
    wireSlicers(root, 'performance');

    var w = where(['month_name']);
    var mo = rows('SELECT month_name k, month_no o, COUNT(*) n,' +
      ' SUM(CASE WHEN journey_status = \'On Time\' THEN 1 ELSE 0 END) ot,' +
      ' SUM(is_delayed) dl, SUM(is_cancelled) cx' +
      ' FROM v WHERE ' + w.sql + ' GROUP BY 1,2 ORDER BY (1.0 * SUM(is_delayed) / COUNT(*)) DESC', w.args);
    plot(root.querySelector('#lv-pf-month'), [
      { type: 'bar', name: 'Delayed %', x: mo.map(function (x) { return x.k; }), y: mo.map(function (x) { return x.dl / x.n; }),
        customdata: mo.map(function (x) { return [x.k]; }), marker: { color: C.orange },
        hovertemplate: '%{x}<br>Delayed %{y:.2%}<extra></extra>' },
      { type: 'bar', name: 'Cancelled %', x: mo.map(function (x) { return x.k; }), y: mo.map(function (x) { return x.cx / x.n; }),
        marker: { color: C.violet }, hovertemplate: '%{x}<br>Cancelled %{y:.2%}<extra></extra>' },
      { type: 'bar', name: 'On Time %', x: mo.map(function (x) { return x.k; }), y: mo.map(function (x) { return x.ot / x.n; }),
        marker: { color: C.teal }, hovertemplate: '%{x}<br>On Time %{y:.2%}<extra></extra>' }
    ], {
      barmode: 'stack', showlegend: true, legend: { orientation: 'h', y: 1.14, x: 0, font: { size: 10.5, color: '#9FB4CE' } },
      margin: { l: 8, r: 8, t: 26, b: 8 }, yaxis: { tickformat: '.0%' }
    });
    clickHandler(root.querySelector('#lv-pf-month'), 'month_name', null, 'performance');

    var w2 = where(['journey_status']);
    var st = rows('SELECT journey_status k, COUNT(*) n FROM v WHERE ' + w2.sql + ' GROUP BY 1 ORDER BY n DESC', w2.args);
    plot(root.querySelector('#lv-pf-status'), [{
      type: 'pie', hole: .55, labels: st.map(function (x) { return x.k; }), values: st.map(function (x) { return x.n; }),
      customdata: st.map(function (x) { return [x.k]; }),
      marker: { colors: [C.teal, C.orange, C.violet], line: { color: '#0B172F', width: 2 } },
      textinfo: 'label+percent', textfont: { size: 11.5, color: '#0B172F' },
      hovertemplate: '%{label}<br>Total Rides %{value:,}<extra></extra>'
    }], { margin: { l: 6, r: 6, t: 6, b: 6 } });
    clickHandler(root.querySelector('#lv-pf-status'), 'journey_status', null, 'performance');

    var w2b = where(['journey_status']);
    var rr = rows('SELECT journey_status k, COUNT(*) n,' +
      ' SUM(CASE WHEN refund_request = \'Yes\' THEN 1 ELSE 0 END) rf FROM v WHERE ' + w2b.sql +
      ' GROUP BY 1 ORDER BY 1', w2b.args);
    plot(root.querySelector('#lv-pf-refund'), [{
      type: 'bar', x: rr.map(function (x) { return x.k; }), y: rr.map(function (x) { return x.rf / x.n; }),
      customdata: rr.map(function (x) { return [x.k]; }), marker: { color: C.sky },
      hovertemplate: '%{x}<br>Refund Rate %{y:.2%}<extra></extra>'
    }], { yaxis: { tickformat: '.0%' } });
    clickHandler(root.querySelector('#lv-pf-refund'), 'journey_status', null, 'performance');

    var w3 = where(['reason_for_delay']);
    var rs = rows('SELECT reason_for_delay k, SUM(is_delayed) dl, SUM(is_cancelled) cx FROM v WHERE ' + w3.sql +
      ' GROUP BY 1 ORDER BY SUM(is_delayed) DESC', w3.args);
    rs.reverse();
    plot(root.querySelector('#lv-pf-reason'), [
      { type: 'bar', orientation: 'h', name: 'Delayed Rides', x: rs.map(function (x) { return x.dl; }), y: rs.map(function (x) { return x.k; }),
        customdata: rs.map(function (x) { return [x.k]; }), marker: { color: C.orange },
        hovertemplate: '%{y}<br>Delayed Rides %{x:,}<extra></extra>' },
      { type: 'bar', orientation: 'h', name: 'Cancelled Rides', x: rs.map(function (x) { return x.cx; }), y: rs.map(function (x) { return x.k; }),
        marker: { color: C.violet }, hovertemplate: '%{y}<br>Cancelled Rides %{x:,}<extra></extra>' }
    ], {
      barmode: 'group', showlegend: true, legend: { orientation: 'h', y: 1.14, x: 0, font: { size: 10.5, color: '#9FB4CE' } },
      margin: { l: 8, r: 8, t: 26, b: 8 }, xaxis: { tickformat: ',.0f' }
    });
    clickHandler(root.querySelector('#lv-pf-reason'), 'reason_for_delay', null, 'performance');

    var w4 = where(['route_short']);
    var rt = rows('SELECT route_short k, COUNT(*) n, SUM(is_delayed) + SUM(is_cancelled) d FROM v WHERE ' + w4.sql +
      ' GROUP BY 1 ORDER BY (1.0 * (SUM(is_delayed) + SUM(is_cancelled)) / COUNT(*)) DESC LIMIT 6', w4.args);
    rt.reverse();
    plot(root.querySelector('#lv-pf-route'), [{
      type: 'bar', orientation: 'h', x: rt.map(function (x) { return x.d / x.n; }), y: rt.map(function (x) { return x.k; }),
      customdata: rt.map(function (x) { return [x.k]; }), marker: { color: C.amber },
      hovertemplate: '%{y}<br>Disrupted %{x:.2%}<extra></extra>'
    }], { xaxis: { tickformat: '.0%' } });
    clickHandler(root.querySelector('#lv-pf-route'), 'route_short', null, 'performance');

    var w5 = where(['delay_bucket']);
    var bk = rows('SELECT delay_bucket k, COUNT(*) n FROM v WHERE ' + w5.sql +
      ' AND journey_status = \'Delayed\' AND delay_minutes > 0 GROUP BY 1 ORDER BY n DESC', w5.args);
    plot(root.querySelector('#lv-pf-bucket'), [{
      type: 'bar', x: bk.map(function (x) { return x.k; }), y: bk.map(function (x) { return x.n; }),
      customdata: bk.map(function (x) { return [x.k]; }), marker: { color: C.orange },
      hovertemplate: '%{x}<br>Delay Bucket Rides %{y:,}<extra></extra>'
    }], { yaxis: { tickformat: ',.0f' } });
    clickHandler(root.querySelector('#lv-pf-bucket'), 'delay_bucket', null, 'performance');
  }

  /* ---------- slicers ---------- */
  function slicerHTML(dim, label) {
    var vals = rows('SELECT DISTINCT ' + DIM[dim] + ' k FROM v WHERE ' + DIM[dim] + ' IS NOT NULL ORDER BY 1').map(function (x) { return x.k; });
    if (dim === 'month_name') {
      vals = rows('SELECT month_name k, MIN(month_no) o FROM v GROUP BY 1 ORDER BY o').map(function (x) { return x.k; });
    }
    var on = S.filters[dim];
    return '<div class="lvsl" data-dim="' + dim + '"><span class="lvsl-h">' + esc(label) + '</span>'
      + vals.map(function (v) {
        return '<button class="lvsl-b' + (on === v ? ' on' : '') + '" type="button" data-v="' + esc(v) + '">' + esc(v) + '</button>';
      }).join('')
      + (on ? '<button class="lvsl-x" type="button" data-clear="1">clear</button>' : '')
      + '</div>';
  }
  function wireSlicers(root, page) {
    root.querySelectorAll('.lvsl').forEach(function (box) {
      box.addEventListener('click', function (e) {
        var b = e.target.closest('button');
        if (!b) return;
        var dim = box.getAttribute('data-dim');
        if (b.hasAttribute('data-clear')) delete S.filters[dim];
        else {
          var v = b.getAttribute('data-v');
          if (S.filters[dim] === v) delete S.filters[dim];
          else S.filters[dim] = v;
        }
        S.highlight = null;
        render(page);
      });
    });
  }

  /* ---------- shell ---------- */
  var HOST = null;

  function render(pageKey) {
    if (!HOST) return;
    S.page = pageKey || S.page;
    var root = HOST.querySelector('#lv-body');
    if (!root) return;
    var chips = Object.keys(S.filters).map(function (k) {
      return '<span class="lvchip">' + esc(LABEL[k]) + ': <b>' + esc(S.filters[k]) + '</b>'
        + '<button type="button" data-clr="' + k + '" aria-label="clear">\u00d7</button></span>';
    }).join('');
    HOST.querySelector('#lv-tabs').querySelectorAll('button').forEach(function (b) {
      b.classList.toggle('on', b.getAttribute('data-page') === S.page);
    });
    var bar = HOST.querySelector('#lv-filters');
    bar.innerHTML = chips || '<span class="lvchip quiet">no filter: showing the whole table</span>';
    bar.querySelectorAll('button[data-clr]').forEach(function (b) {
      b.addEventListener('click', function () { delete S.filters[b.getAttribute('data-clr')]; S.highlight = null; render(); });
    });
    if (S.page === 'overview') pageOverview(root);
    else if (S.page === 'revenue') pageRevenue(root);
    else if (S.page === 'tickets') pageTickets(root);
    else pagePerformance(root);
  }

  function build(panel) {
    if (panel.dataset.built) return;
    panel.dataset.built = '1';
    HOST = panel;
    panel.innerHTML = '<div class="lvwrap"><div class="lvnote">reading the warehouse in this browser\u2026</div></div>';
    boot().then(function () {
      panel.innerHTML =
        '<div class="lvwrap">'
        + '<div class="lvnote"><b>Live version, built by this site.</b> Not Power BI running here: these charts are drawn from the '
        + 'site\'s own warehouse with the same measures the file defines. The four page pictures above are the file\'s own pages.</div>'
        + '<div class="lv-tabs" id="lv-tabs">'
        + PAGES.map(function (p, i) { return '<button type="button" data-page="' + p.key + '"' + (i === 0 ? ' class="on"' : '') + '>' + esc(p.name) + '</button>'; }).join('')
        + '</div>'
        + '<div class="lv-filters" id="lv-filters"></div>'
        + '<div id="lv-body"></div>'
        + '<div class="lvfoot">Click any bar, slice or point to filter the other visuals on the page. The same click again, or the \u00d7 on the chip, clears it. '
        + 'Forecast has no charts in the file (text and buttons only), so it is not rebuilt here.</div>'
        + '</div>';
      panel.querySelectorAll('#lv-tabs button').forEach(function (b) {
        b.addEventListener('click', function () { S.filters = {}; S.highlight = null; render(b.getAttribute('data-page')); });
      });
      render('overview');
      if (window.Plotly && Plotly.Plots) { }
    }).catch(function (e) {
      panel.innerHTML = '<div class="lvwrap"><div class="lvnote bad">could not open the warehouse: ' + esc(e.message) + '</div></div>';
    });
  }

  window.PBILive = { build: build, q: function (sql, args) { return rows(sql, args); }, filters: function () { return S.filters; } };
})();

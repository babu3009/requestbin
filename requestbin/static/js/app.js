/* RequestBin UI. No framework; the inspector keeps its Outlook-style behaviour. */
function $one(sel, root) { return (root || document).querySelector(sel); }
function $all(sel, root) { return Array.from((root || document).querySelectorAll(sel)); }
function store(key, value) {
    try {
        if (value === undefined) { return localStorage.getItem(key); }
        localStorage.setItem(key, value);
    } catch (e) { return null; }
}

/* ---- Copying ---- */
function copyText(text, btn, input) {
    function done() {
        if (!btn || btn.dataset.busy) { return; }
        var html = btn.innerHTML;
        btn.dataset.busy = '1';
        btn.innerHTML = '<i class="icon-ok" aria-hidden="true"></i> Copied';
        btn.classList.add('btn-success');
        setTimeout(function () {
            btn.innerHTML = html;
            btn.classList.remove('btn-success');
            delete btn.dataset.busy;
        }, 1600);
    }
    function fallback() {
        // The Clipboard API is missing on plain http, so select the text instead.
        var el = input;
        if (!el) {
            el = document.createElement('textarea');
            el.value = text;
            document.body.appendChild(el);
        }
        el.select();
        var ok = document.execCommand('copy');
        if (!input) { el.remove(); }
        if (ok) { done(); }
    }
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(done, fallback);
    } else {
        fallback();
    }
}
function copyInput(id, btn) {
    var input = document.getElementById(id);
    if (input) { copyText(input.value, btn, input); }
}
function copyBinUrl() { copyInput('bin-url-input', window.event.target.closest('button')); }
function copyBinUrlLarge() { copyInput('bin-url-input-large', window.event.target.closest('button')); }

/* ---- JSON bodies ---- */
function highlightJson(pre, text) {
    var re = /("(?:\\.|[^"\\])*")(\s*:)?|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|\b(?:true|false|null)\b/g;
    var last = 0, m;
    pre.textContent = '';
    while ((m = re.exec(text))) {
        pre.append(text.slice(last, m.index));
        var span = document.createElement('span');
        span.className = m[1] ? (m[2] ? 'tok-key' : 'tok-str') : (/^[tfn]/.test(m[0]) ? 'tok-lit' : 'tok-num');
        span.textContent = m[1] || m[0];
        pre.append(span, m[2] || '');
        last = m.index + m[0].length;
    }
    pre.append(text.slice(last));
}
// Re-indents the text itself, so big numbers and duplicate keys stay exactly as sent.
function indentJson(src) {
    var out = '', depth = 0;
    function nl() { return '\n' + '  '.repeat(depth); }
    (src.match(/"(?:\\.|[^"\\])*"|[{}\[\],:]|[^\s{}\[\],:"]+/g) || []).forEach(function (t, i, all) {
        if (t === '{' || t === '[') {
            depth++;
            out += t + (/^[}\]]$/.test(all[i + 1]) ? '' : nl());
        } else if (t === '}' || t === ']') {
            depth--;
            out += (/^[{\[]$/.test(all[i - 1]) ? '' : nl()) + t;
        } else if (t === ',') {
            out += t + nl();
        } else if (t === ':') {
            out += ': ';
        } else {
            out += t;
        }
    });
    return out;
}
function prepareBody(detail) {
    var pre = $one('pre.body', detail);
    if (!pre || pre.dataset.ready) { return; }
    pre.dataset.ready = '1';
    var raw = pre.textContent;
    if (!/^\s*[{\[]/.test(raw)) { return; }
    try { JSON.parse(raw); } catch (e) { return; }
    var btn = $one('[data-format]', detail), pretty = indentJson(raw), shown = false;
    function toggle() {
        shown = !shown;
        if (shown) { highlightJson(pre, pretty); } else { pre.textContent = raw; }
        btn.textContent = shown ? 'Show as sent' : 'Format JSON';
    }
    pre.dataset.raw = raw;
    btn.hidden = false;
    btn.addEventListener('click', toggle);
    toggle();
}

/* ---- Inspector ---- */
var readIds = new Set();
function rowFor(id) { return document.getElementById('list-item-' + id); }
function saveRead() {
    var ids = $all('.request-list-item').map(function (r) { return r.dataset.id; });
    store('rb-read:' + window.binName, JSON.stringify(ids.filter(function (id) { return readIds.has(id); })));
}
// opts.keep: re-highlight without scrolling; opts.user: chosen by the user; opts.open: show the reading pane on phones
function showRequestDetail(id, opts) {
    opts = opts || {};
    var row = rowFor(id), detail = document.getElementById('detail-content-' + id);
    if (!row || !detail) { return; }
    $all('.request-list-item').forEach(function (r) {
        r.classList.toggle('active', r === row);
        r.setAttribute('aria-selected', r === row);
        r.tabIndex = r === row ? 0 : -1;
    });
    $all('.request-detail-content').forEach(function (d) { d.classList.toggle('active', d === detail); });
    prepareBody(detail);
    if (opts.keep) { return; }
    $one('.request-detail-panel').scrollTop = 0;
    readIds.add(id);
    row.classList.remove('unread');
    saveRead();
    if (opts.user) { history.replaceState(null, '', location.pathname + location.search + '#' + id); }
    if (opts.open) {
        $one('.split-view-container').classList.add('reading');
        var back = $one('.back-btn', detail);
        if (back.offsetParent) { back.focus(); }
    }
}
function closeReading() {
    $one('.split-view-container').classList.remove('reading');
    var row = $one('.request-list-item.active');
    if (row) { row.focus(); }
}
function applyFilter() {
    var words = document.getElementById('request-filter').value.toLowerCase().split(/\s+/).filter(Boolean);
    var rows = $all('.request-list-item'), shown = 0;
    rows.forEach(function (row) {
        var detail = document.getElementById('detail-content-' + row.dataset.id);
        var text = words.length ? (row.textContent + ' ' + (detail ? detail.textContent : '')).toLowerCase() : '';
        row.hidden = !words.every(function (w) { return text.indexOf(w) >= 0; });
        if (!row.hidden) { shown++; }
    });
    // Keep the list reachable by Tab when the selected row is filtered out.
    var active = $one('.request-list-item.active'), first = $one('.request-list-item:not([hidden])');
    if (first && active && active.hidden) { first.tabIndex = 0; }
    document.getElementById('no-matches').hidden = shown > 0;
    document.getElementById('request-count').textContent = words.length ? shown + ' of ' + rows.length : rows.length;
}
function markUnread() {
    $all('.request-list-item').forEach(function (r) { r.classList.toggle('unread', !readIds.has(r.dataset.id)); });
}
function selectFirst() {
    var first = $one('.request-list-item');
    if (first) { showRequestDetail(first.dataset.id); }
}
function setLive(state, text) {
    $all('.live').forEach(function (el) {
        el.dataset.state = state;
        el.title = text;
        $one('span', el).textContent = text;
    });
}
function mergeRequests(html) {
    var fresh = new DOMParser().parseFromString(html, 'text/html');
    var freshBody = $one('.request-list-body', fresh);
    if (!freshBody) { location.reload(); return; }
    var body = $one('.request-list-body'), panel = $one('.request-detail-panel');
    var active = $one('.request-list-item.active'), activeId = active && active.dataset.id;
    var hadFocus = body.contains(document.activeElement), top = body.scrollTop, added = 0;
    var old = new Set($all('.request-list-item').map(function (r) { return r.dataset.id; }));

    body.replaceChildren.apply(body, Array.from(freshBody.children));
    body.scrollTop = top;
    $all('.request-detail-content', fresh).forEach(function (d) {
        if (!document.getElementById(d.id)) { panel.append(d); }
    });
    $all('.request-detail-content').forEach(function (d) {
        if (!rowFor(d.dataset.id)) { d.remove(); }
    });
    $all('.request-list-item').forEach(function (r) {
        if (!old.has(r.dataset.id)) { r.classList.add('arrived'); added++; }
    });
    markUnread();
    if (activeId && rowFor(activeId)) { showRequestDetail(activeId, { keep: true }); } else { selectFirst(); }
    if (hadFocus) { $one('.request-list-item.active').focus({ preventScroll: true }); }
    applyFilter();
    var count = $one('.bin-rail a[aria-current] .count');
    if (count) { count.textContent = $all('.request-list-item').length; }
    if (added) { document.getElementById('announce').textContent = added + ' new request' + (added > 1 ? 's' : ''); }
}
// Merges the server's current list into this page, so the request being read stays put.
function refreshRequests() {
    var btn = $one('.refresh-btn');
    if (!btn) { location.reload(); return Promise.resolve(); }
    btn.disabled = true;
    return fetch(location.pathname + '?inspect', { headers: { 'X-Requested-With': 'fetch' }, cache: 'no-store' })
        .then(function (r) {
            if (r.redirected || r.status === 403 || r.status === 404) { location.reload(); return null; }
            if (!r.ok) { throw new Error('HTTP ' + r.status); }
            return r.text();
        })
        .then(function (html) { if (html) { mergeRequests(html); } })
        .catch(function () { setLive('off', 'Refresh failed'); })
        .finally(function () { btn.disabled = false; });
}
function initWebSocket() {
    if (!window.io) { setLive('off', 'Live updates unavailable'); return; }
    var socket = io({ transports: ['websocket', 'polling'] });
    var timer, running = false, again = false, seen = false;
    function update() {
        if (running) { again = true; return; }
        running = true;
        refreshRequests().finally(function () {
            running = false;
            if (again) { again = false; queue(); }
        });
    }
    function queue() { clearTimeout(timer); timer = setTimeout(update, 250); }
    socket.on('connect', function () {
        socket.emit('join', { bin_name: window.binName });
        setLive('on', 'Live');
        if (seen) { queue(); }  // catch up after a dropped connection
        seen = true;
    });
    socket.on('disconnect', function () { setLive('off', 'Reconnecting'); });
    socket.on('connect_error', function () { setLive('off', 'Reconnecting'); });
    socket.on('bin_updated', function (data) {
        if (data.bin_name !== window.binName) { return; }
        setLive('on', 'Live');
        queue();
    });
}
function initInspector() {
    var body = $one('.request-list-body'), split = $one('.split-view-container');
    if (!body) { return; }
    try { readIds = new Set(JSON.parse(store('rb-read:' + window.binName) || '[]')); } catch (e) { /* start fresh */ }
    markUnread();
    var wanted = location.hash.slice(1);
    if (wanted && rowFor(wanted)) {
        showRequestDetail(wanted);
        rowFor(wanted).scrollIntoView({ block: 'nearest' });
        split.classList.add('reading');
    } else {
        selectFirst();
    }

    body.addEventListener('click', function (e) {
        var row = e.target.closest('.request-list-item');
        if (row) { row.focus({ preventScroll: true }); showRequestDetail(row.dataset.id, { user: true, open: true }); }
    });
    body.addEventListener('keydown', function (e) {
        var row = e.target.closest('.request-list-item');
        if (!row) { return; }
        var rows = $all('.request-list-item:not([hidden])'), i = rows.indexOf(row), next;
        if (e.key === 'ArrowDown') { next = rows[i + 1]; }
        else if (e.key === 'ArrowUp') { next = rows[i - 1]; }
        else if (e.key === 'Home') { next = rows[0]; }
        else if (e.key === 'End') { next = rows[rows.length - 1]; }
        else if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            showRequestDetail(row.dataset.id, { user: true, open: true });
            return;
        } else { return; }
        e.preventDefault();
        if (next) { next.focus(); showRequestDetail(next.dataset.id, { user: true }); }
    });
    document.getElementById('request-filter').addEventListener('input', applyFilter);

    var bar = $one('.pane-resizer'), list = $one('.request-list-panel');
    function setWidth(pct) {
        pct = Math.min(72, Math.max(25, pct));
        split.style.setProperty('--list-w', pct + '%');
        bar.setAttribute('aria-valuenow', Math.round(pct));
        store('rb-list-w', pct);
    }
    var saved = parseFloat(store('rb-list-w'));
    if (saved) { setWidth(saved); }
    bar.addEventListener('pointerdown', function (e) { e.preventDefault(); bar.setPointerCapture(e.pointerId); });
    bar.addEventListener('pointermove', function (e) {
        if (bar.hasPointerCapture(e.pointerId)) {
            setWidth((e.clientX - split.getBoundingClientRect().left) / split.clientWidth * 100);
        }
    });
    bar.addEventListener('keydown', function (e) {
        var d = { ArrowLeft: -2, ArrowRight: 2 }[e.key];
        if (d) { e.preventDefault(); setWidth(list.offsetWidth / split.clientWidth * 100 + d); }
    });
}
function sendTestRequest(btn) {
    btn.disabled = true;
    fetch('/' + window.binName, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: 'Hello from RequestBin', sent_at: new Date().toISOString() })
    }).then(function (r) {
        if (!r.ok) { throw new Error('HTTP ' + r.status); }
        location.reload();
    }).catch(function () {
        btn.disabled = false;
        btn.textContent = 'Could not send. Try again';
    });
}

/* ---- Home: create a bin ---- */
function createBin(e) {
    e.preventDefault();
    var form = e.target, btn = $one('button[type=submit]', form), err = document.getElementById('create-error');
    function fail(msg) {
        err.textContent = msg;
        err.hidden = false;
        btn.disabled = false;
        btn.textContent = 'Create bin';
    }
    err.hidden = true;
    btn.disabled = true;
    btn.textContent = 'Creating...';
    fetch('/api/v1/bins', {
        method: 'POST',
        body: new URLSearchParams({
            'private': form.elements['private'].checked,
            custom_name: form.elements.custom_name.value.trim()
        })
    }).then(function (r) {
        if (r.redirected || r.status === 401) { location.href = '/login'; return; }
        if (r.status === 403) { fail('Your account is waiting for an administrator to approve it.'); return; }
        return r.json().then(function (data) {
            if (!r.ok) { fail(data.error || 'The bin could not be created.'); return; }
            location.href = '/' + data.name + '?inspect';
        });
    }).catch(function () { fail('The bin could not be created. Check your connection and try again.'); });
}

/* ---- Shared page behaviour ---- */
document.addEventListener('DOMContentLoaded', function () {
    function closeMenus() {
        $all('.dropdown.open').forEach(function (d) {
            d.classList.remove('open');
            $one('.dropdown-toggle', d).setAttribute('aria-expanded', 'false');
        });
    }
    document.addEventListener('click', function (e) {
        var toggle = e.target.closest('.dropdown-toggle');
        var opening = toggle && !toggle.parentNode.classList.contains('open');
        closeMenus();
        if (opening) { toggle.parentNode.classList.add('open'); toggle.setAttribute('aria-expanded', 'true'); }

        var close = e.target.closest('.alert .close');
        if (close) { close.parentNode.remove(); }

        var copy = e.target.closest('[data-copy]');
        if (copy) {
            var src = $one(copy.dataset.copy, copy.closest('[data-copy-scope]'));
            if (src) { copyText(src.dataset.raw || src.textContent, copy); }
        }
        if (e.target.closest('.back-btn')) { closeReading(); }

        var pw = e.target.closest('.password-toggle');
        if (pw) {
            var input = $one('input', pw.parentNode), show = input.type === 'password';
            input.type = show ? 'text' : 'password';
            pw.textContent = show ? 'Hide' : 'Show';
            pw.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
        }
        if (e.target.closest('#theme-toggle')) {
            var root = document.documentElement;
            var dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
            root.dataset.theme = dark ? 'light' : 'dark';
            store('rb-theme', root.dataset.theme);
        }
    });
    document.addEventListener('keydown', function (e) {
        var d = $one('.dropdown.open');
        if (e.key === 'Escape' && d) { closeMenus(); $one('.dropdown-toggle', d).focus(); }
    });
    document.addEventListener('submit', function (e) {
        var msg = e.target.dataset.confirm;
        if (msg && !confirm(msg)) { e.preventDefault(); }
    });
    // Good news clears itself; everything else waits to be read.
    $all('.alert-success').forEach(function (a) { setTimeout(function () { a.remove(); }, 7000); });

    $all('[role=tablist]').forEach(function (list) {
        var tabs = $all('[role=tab]', list);
        function pick(tab) {
            tabs.forEach(function (t) {
                t.setAttribute('aria-selected', t === tab);
                t.tabIndex = t === tab ? 0 : -1;
                document.getElementById(t.getAttribute('aria-controls')).hidden = t !== tab;
            });
        }
        list.addEventListener('click', function (e) {
            var t = e.target.closest('[role=tab]');
            if (t) { pick(t); }
        });
        list.addEventListener('keydown', function (e) {
            var d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
            if (!d) { return; }
            var t = tabs[(tabs.indexOf(document.activeElement) + d + tabs.length) % tabs.length];
            pick(t);
            t.focus();
        });
    });

    var prefix = $one('.name-input span');
    if (prefix && innerWidth > 560) { prefix.textContent = location.host + '/'; }

    var otp = document.getElementById('otp');
    if (otp) {
        otp.addEventListener('input', function () {
            otp.value = otp.value.replace(/\D/g, '').slice(0, 6);
            if (otp.value.length === 6 && otp.dataset.autosubmit) { otp.form.requestSubmit(); }
        });
    }
    var users = document.getElementById('user-filter');
    if (users) {
        users.addEventListener('input', function () {
            var q = users.value.toLowerCase(), any = false;
            $all('#all-users tr[data-user]').forEach(function (tr) {
                tr.hidden = tr.dataset.user.toLowerCase().indexOf(q) < 0;
                any = any || !tr.hidden;
            });
            document.getElementById('no-users').hidden = any;
        });
    }
    var toc = $one('.about-toc');
    if (toc) {
        $all('.about-content h2').forEach(function (h, i) {
            h.id = 's' + i;
            var a = document.createElement('a');
            a.href = '#s' + i;
            a.textContent = h.textContent;
            toc.append(a);
        });
    }
    if (window.binName) { initInspector(); initWebSocket(); }
});

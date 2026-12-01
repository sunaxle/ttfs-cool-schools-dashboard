/**
 * Cool Schools Shared Page & Site Improvement Board (site_feedback.js)
 * Texas Trees Foundation (TTFS) × UTRGV Project Cool Schools
 *
 * Architecture:
 * - Strict ES6 IIFE wrapper (zero global namespace pollution)
 * - Live Cloud Firestore sync (ttfs-cool-schools-hub, Dallas us-south1) via Modular Web SDK v11
 * - Automatic offline localStorage queue & replay for rural schoolyard tablets
 * - COPPA / FERPA Zero-PII enforcement (client pre-check + server Firestore Rules)
 * - Auto-hidden during 8.5" x 11" @media print output
 */

(function () {
  'use strict';

  var OFFLINE_QUEUE_KEY = 'ttfs_coolschools_feedback_queue_v1';
  var LOCAL_CACHE_KEY = 'ttfs_coolschools_feedback_cache_v1';

  var DEFAULT_FIREBASE_CONFIG = {
    apiKey: 'AIzaSyD2TTvRAcAA7Cs6fYr6lcrLifU1R6QHYZQ',
    authDomain: 'ttfs-cool-schools-hub.firebaseapp.com',
    projectId: 'ttfs-cool-schools-hub',
    storageBucket: 'ttfs-cool-schools-hub.firebasestorage.app',
    messagingSenderId: '273767283305',
    appId: '1:273767283305:web:0f8a503c07fbd2089f00f8'
  };

  var CATEGORY_META = {
    improvement: { label: '💡 Improvement Idea' },
    content_addition: { label: '➕ Add Data / Resource' },
    bug_fix: { label: '🛠️ Fix / Clarity Tweak' },
    question: { label: '❓ Partner / Teacher Question' },
    praise_note: { label: '🌟 Working Well!' }
  };

  var EMAIL_RE = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/;
  var SSN_RE = /\b\d{3}-\d{2}-\d{4}\b/;
  var PHONE_RE = /\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b/;
  var STUDENT_ID_RE = /student[_\s]?id/i;

  function detectPagePath() {
    var raw = window.location.pathname || '';
    var parts = raw.split('/').filter(Boolean);
    var last = parts.length ? parts[parts.length - 1] : 'index.html';
    if (last.indexOf('.html') === -1) {
      return 'index.html';
    }
    return last.slice(0, 120);
  }

  function detectPageTitle(pagePath) {
    var rawTitle = (document.title || pagePath || 'Cool Schools Page').trim();
    var cleaned = rawTitle.replace(/\s+/g, ' ').slice(0, 155);
    return cleaned || 'Cool Schools Dashboard';
  }

  function findPiiIssue(text) {
    if (!text) return null;
    if (EMAIL_RE.test(text)) {
      return 'For COPPA/FERPA student privacy, please remove email addresses from public notes.';
    }
    if (SSN_RE.test(text) || PHONE_RE.test(text)) {
      return 'For privacy safety, please remove phone numbers or ID numbers from public notes.';
    }
    if (STUDENT_ID_RE.test(text)) {
      return 'Student IDs are strictly prohibited on Cool Schools (Zero-PII policy).';
    }
    return null;
  }

  function loadJsonStorage(key, fallback) {
    try {
      var raw = window.localStorage.getItem(key);
      if (!raw) return fallback;
      var parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : fallback;
    } catch (e) {
      return fallback;
    }
  }

  function saveJsonStorage(key, val) {
    try {
      window.localStorage.setItem(key, JSON.stringify(val));
    } catch (e) {
      // Ignore private browsing quota errors
    }
  }

  function formatTimestamp(ms) {
    if (!ms) return 'Just now';
    var d = new Date(ms);
    if (isNaN(d.getTime())) return 'Recently';
    return d.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    }) + ' • ' + d.toLocaleTimeString('en-US', {
      hour: 'numeric',
      minute: '2-digit'
    });
  }

  function ensureMountElement() {
    var existing = document.getElementById('cs-feedback-mount');
    if (existing) return existing;

    var section = document.createElement('section');
    section.id = 'cs-feedback-mount';
    section.className = 'cs-feedback-host';
    section.setAttribute('aria-label', 'Page and Site Improvement Feedback');

    var cleanMain = document.querySelector('.rb-main-area main');
    if (cleanMain) {
      cleanMain.appendChild(section);
      return section;
    }

    var firstBodyScript = document.body ? document.body.querySelector('script') : null;
    if (firstBodyScript && firstBodyScript.parentNode === document.body) {
      document.body.insertBefore(section, firstBodyScript);
    } else if (document.body) {
      document.body.appendChild(section);
    }
    return section;
  }

  function buildFeedbackDom(mountEl, pagePath, pageTitle) {
    mountEl.innerHTML = '';

    var dock = document.createElement('div');
    dock.className = 'cs-feedback-dock';

    dock.innerHTML = [
      '<div class="cs-fb-top-bar">',
      '  <div class="cs-fb-title-cluster">',
      '    <h2>💬 Page &amp; Site Improvement Feedback</h2>',
      '    <p>Spot something to improve, clarify, or add on this page—or across the Cool Schools website? Leave a shared note below for the UTRGV &amp; Texas Trees Foundation team.</p>',
      '  </div>',
      '  <div class="cs-fb-status-cluster">',
      '    <span class="cs-fb-page-pill" id="csFbPageBadge"></span>',
      '    <span class="cs-fb-sync-pill" id="csFbSyncPill">🔄 Connecting Live Board...</span>',
      '  </div>',
      '</div>',
      '<div class="cs-fb-split-grid">',
      '  <form class="cs-fb-form-card" id="csFbForm" novalidate>',
      '    <div class="cs-fb-form-row">',
      '      <span class="cs-fb-label">1. What is your note about?</span>',
      '      <div class="cs-fb-scope-group" role="group" aria-label="Feedback target scope">',
      '        <button type="button" class="cs-fb-scope-btn active" data-scope="this_page">📄 Improve This Page</button>',
      '        <button type="button" class="cs-fb-scope-btn" data-scope="site_wide">🌐 Site-Wide Suggestion</button>',
      '      </div>',
      '    </div>',
      '    <div class="cs-fb-form-row cs-fb-grid-2">',
      '      <div>',
      '        <label class="cs-fb-label" for="csFbRoleSelect">2. Your Role (Zero-PII)</label>',
      '        <select class="cs-fb-select" id="csFbRoleSelect">',
      '          <option value="TTFS Team">TTFS Team</option>',
      '          <option value="Donna ISD Educator">Donna ISD Educator</option>',
      '          <option value="Mercedes ISD Educator">Mercedes ISD Educator</option>',
      '          <option value="District Administrator">District Administrator</option>',
      '          <option value="UTRGV Research Team">UTRGV Research Team</option>',
      '          <option value="Community / Family Member">Community / Family Member</option>',
      '        </select>',
      '      </div>',
      '      <div>',
      '        <label class="cs-fb-label" for="csFbCategorySelect">3. Feedback Type</label>',
      '        <select class="cs-fb-select" id="csFbCategorySelect">',
      '          <option value="improvement">💡 Improvement Idea</option>',
      '          <option value="content_addition">➕ Add Data / Resource</option>',
      '          <option value="bug_fix">🛠️ Fix / Clarity Tweak</option>',
      '          <option value="question">❓ Partner / Teacher Question</option>',
      '          <option value="praise_note">🌟 Working Well!</option>',
      '        </select>',
      '      </div>',
      '    </div>',
      '    <div class="cs-fb-form-row">',
      '      <label class="cs-fb-label" for="csFbTeamInput">4. Optional Team / Campus Label (No Personal Names or Emails)</label>',
      '      <input type="text" class="cs-fb-input" id="csFbTeamInput" maxlength="50" placeholder="e.g., TTFS Operations, 4th Grade Science, M. Rivas Primary" />',
      '    </div>',
      '    <div class="cs-fb-form-row">',
      '      <label class="cs-fb-label" for="csFbMessageInput">5. Your Suggestion or Comment *</label>',
      '      <textarea class="cs-fb-textarea" id="csFbMessageInput" maxlength="1200" required placeholder="Share what could make this page clearer, more helpful in the classroom/field, or better for families..."></textarea>',
      '      <div class="cs-fb-char-row">',
      '        <span>🔒 COPPA/FERPA Safe: No student names, emails, or phone #s</span>',
      '        <span id="csFbCharCount">0 / 1200</span>',
      '      </div>',
      '    </div>',
      '    <button type="submit" class="cs-fb-submit-btn" id="csFbSubmitBtn">📌 Post Improvement Note to Shared Board</button>',
      '    <div class="cs-fb-alert" id="csFbAlertBox" role="alert"></div>',
      '  </form>',
      '  <div class="cs-fb-feed-card">',
      '    <div class="cs-fb-feed-toolbar">',
      '      <div class="cs-fb-tab-group" role="tablist" aria-label="Filter feedback comments">',
      '        <button type="button" class="cs-fb-tab-btn active" id="csFbTabPage" data-tab="page">📄 This Page (0)</button>',
      '        <button type="button" class="cs-fb-tab-btn" id="csFbTabAll" data-tab="all">🌐 All Pages Site-Wide</button>',
      '      </div>',
      '      <div class="cs-fb-util-btns">',
      '        <button type="button" class="cs-fb-util-btn" id="csFbExportCsvBtn" title="Download visible notes as CSV">📥 Export CSV</button>',
      '        <button type="button" class="cs-fb-util-btn" id="csFbModBtn" title="UTRGV / TTFS Moderator Sign-In">🔑 Moderator</button>',
      '      </div>',
      '    </div>',
      '    <div class="cs-fb-list" id="csFbListContainer" aria-live="polite"></div>',
      '  </div>',
      '</div>'
    ].join('\n');

    mountEl.appendChild(dock);

    var pageBadge = document.getElementById('csFbPageBadge');
    if (pageBadge) {
      pageBadge.textContent = '📍 Page: ' + pagePath;
      pageBadge.title = pageTitle;
    }
  }

  function initFeedbackController() {
    if (!document.body) return;

    var currentPagePath = detectPagePath();
    var currentPageTitle = detectPageTitle(currentPagePath);
    var mountEl = ensureMountElement();
    buildFeedbackDom(mountEl, currentPagePath, currentPageTitle);

    var selectedScope = 'this_page';
    var activeTab = 'page';
    var cloudComments = [];
    var offlineQueue = loadJsonStorage(OFFLINE_QUEUE_KEY, []);
    var cachedComments = loadJsonStorage(LOCAL_CACHE_KEY, []);

    var fbSdk = null;
    var db = null;
    var auth = null;
    var currentUser = null;
    var isModerator = false;
    var unsubscribeSnapshot = null;
    var isCloudConnected = false;

    var syncPill = document.getElementById('csFbSyncPill');
    var formEl = document.getElementById('csFbForm');
    var roleSelect = document.getElementById('csFbRoleSelect');
    var catSelect = document.getElementById('csFbCategorySelect');
    var teamInput = document.getElementById('csFbTeamInput');
    var msgInput = document.getElementById('csFbMessageInput');
    var charCount = document.getElementById('csFbCharCount');
    var submitBtn = document.getElementById('csFbSubmitBtn');
    var alertBox = document.getElementById('csFbAlertBox');
    var listContainer = document.getElementById('csFbListContainer');
    var tabPageBtn = document.getElementById('csFbTabPage');
    var tabAllBtn = document.getElementById('csFbTabAll');
    var exportBtn = document.getElementById('csFbExportCsvBtn');
    var modBtn = document.getElementById('csFbModBtn');

    function setAlert(type, text) {
      if (!alertBox) return;
      if (!text) {
        alertBox.className = 'cs-fb-alert';
        alertBox.textContent = '';
        return;
      }
      alertBox.className = 'cs-fb-alert ' + type;
      alertBox.textContent = text;
    }

    function updateSyncPill(onlineState, label) {
      if (!syncPill) return;
      if (onlineState) {
        syncPill.className = 'cs-fb-sync-pill';
        syncPill.textContent = label || '🟢 Live Shared Board (Dallas Cloud)';
      } else {
        syncPill.className = 'cs-fb-sync-pill offline';
        syncPill.textContent = label || '🟠 Offline Queue Mode (Auto-Syncs Online)';
      }
    }

    function getVisibleItems() {
      var source = isCloudConnected ? cloudComments : cachedComments;
      var combined = offlineQueue.concat(source);

      if (activeTab === 'page') {
        combined = combined.filter(function (item) {
          return item.pagePath === currentPagePath || item.scope === 'site_wide';
        });
      }

      combined.sort(function (a, b) {
        return (b.createdAtMs || 0) - (a.createdAtMs || 0);
      });

      return combined;
    }

    function renderCommentsList() {
      if (!listContainer) return;
      var items = getVisibleItems();

      if (tabPageBtn && activeTab === 'page') {
        tabPageBtn.textContent = '📄 This Page (' + items.length + ')';
      } else if (tabAllBtn && activeTab === 'all') {
        tabAllBtn.textContent = '🌐 All Pages (' + items.length + ')';
      }

      listContainer.innerHTML = '';

      if (items.length === 0) {
        var emptyDiv = document.createElement('div');
        emptyDiv.className = 'cs-fb-empty';
        emptyDiv.textContent = activeTab === 'page'
          ? 'No improvement notes logged for ' + currentPagePath + ' yet. Be the first to share an idea or tweak!'
          : 'No comments logged across the site yet. Share the first suggestion on the left!';
        listContainer.appendChild(emptyDiv);
        return;
      }

      items.forEach(function (item) {
        var card = document.createElement('article');
        var cls = 'cs-fb-item';
        if (item.scope === 'site_wide') cls += ' scope-site';
        if (item.status === 'resolved') cls += ' is-resolved';
        card.className = cls;

        var metaRow = document.createElement('div');
        metaRow.className = 'cs-fb-item-meta';

        var leftBadges = document.createElement('div');
        leftBadges.className = 'cs-fb-badges-left';

        var roleSpan = document.createElement('span');
        roleSpan.className = 'cs-fb-role-pill';
        roleSpan.textContent = item.authorRole + (item.authorTeamTag ? ' • ' + item.authorTeamTag : '');
        leftBadges.appendChild(roleSpan);

        var catMeta = CATEGORY_META[item.category] || { label: '💬 Feedback' };
        var catSpan = document.createElement('span');
        catSpan.className = 'cs-fb-cat-pill';
        catSpan.textContent = catMeta.label + (item.scope === 'site_wide' ? ' (Site-Wide)' : '');
        leftBadges.appendChild(catSpan);

        if (activeTab === 'all' || item.pagePath !== currentPagePath) {
          var pageLink = document.createElement('a');
          pageLink.className = 'cs-fb-page-link';
          pageLink.href = item.pagePath;
          pageLink.textContent = '📄 ' + item.pagePath;
          leftBadges.appendChild(pageLink);
        }

        if (item.status === 'resolved') {
          var resSpan = document.createElement('span');
          resSpan.className = 'cs-fb-cat-pill';
          resSpan.style.background = '#DCFCE7';
          resSpan.style.color = '#166534';
          resSpan.textContent = '✅ Resolved';
          leftBadges.appendChild(resSpan);
        } else if (item.isOfflineQueued) {
          var offSpan = document.createElement('span');
          offSpan.className = 'cs-fb-cat-pill';
          offSpan.style.background = '#FEF3C7';
          offSpan.style.color = '#92400E';
          offSpan.textContent = '⏳ Queued Offline';
          leftBadges.appendChild(offSpan);
        }

        var timeSpan = document.createElement('span');
        timeSpan.className = 'cs-fb-time';
        timeSpan.textContent = formatTimestamp(item.createdAtMs);

        metaRow.appendChild(leftBadges);
        metaRow.appendChild(timeSpan);

        var msgP = document.createElement('p');
        msgP.className = 'cs-fb-message';
        msgP.textContent = item.message;

        card.appendChild(metaRow);
        card.appendChild(msgP);

        var canDeleteOwn = Boolean(
          currentUser &&
          item.posterUid &&
          currentUser.uid === item.posterUid &&
          !item.isOfflineQueued
        );

        if (isModerator || canDeleteOwn || item.isOfflineQueued) {
          var actionsRow = document.createElement('div');
          actionsRow.className = 'cs-fb-item-actions';

          if (isModerator && !item.isOfflineQueued && item.id) {
            var toggleBtn = document.createElement('button');
            toggleBtn.type = 'button';
            toggleBtn.className = 'cs-fb-mod-btn';
            toggleBtn.textContent = item.status === 'resolved' ? '↩ Reopen' : '✅ Mark Resolved';
            toggleBtn.addEventListener('click', function () {
              handleToggleStatus(item);
            });
            actionsRow.appendChild(toggleBtn);
          }

          var delBtn = document.createElement('button');
          delBtn.type = 'button';
          delBtn.className = 'cs-fb-mod-btn danger';
          delBtn.textContent = item.isOfflineQueued ? '🗑️ Remove Queued' : '🗑️ Delete';
          delBtn.addEventListener('click', function () {
            handleDeleteComment(item);
          });
          actionsRow.appendChild(delBtn);

          card.appendChild(actionsRow);
        }

        listContainer.appendChild(card);
      });
    }

    async function handleToggleStatus(item) {
      if (!fbSdk || !db || !item.id) return;
      try {
        var nextStatus = item.status === 'resolved' ? 'open' : 'resolved';
        await fbSdk.updateDoc(fbSdk.doc(db, 'page_feedback', item.id), {
          status: nextStatus
        });
      } catch (err) {
        setAlert('error', 'Moderator update requires verified UTRGV or Texas Trees Foundation sign-in.');
      }
    }

    async function handleDeleteComment(item) {
      if (item.isOfflineQueued) {
        offlineQueue = offlineQueue.filter(function (q) {
          return q.localId !== item.localId;
        });
        saveJsonStorage(OFFLINE_QUEUE_KEY, offlineQueue);
        renderCommentsList();
        return;
      }
      if (!fbSdk || !db || !item.id) return;
      try {
        await fbSdk.deleteDoc(fbSdk.doc(db, 'page_feedback', item.id));
      } catch (err) {
        setAlert('error', 'Only the original session poster or a verified project moderator can delete this note.');
      }
    }

    async function flushOfflineQueue() {
      if (!isCloudConnected || !fbSdk || !db || offlineQueue.length === 0) return;
      var remaining = [];
      for (var i = 0; i < offlineQueue.length; i++) {
        var queued = offlineQueue[i];
        try {
          await fbSdk.addDoc(fbSdk.collection(db, 'page_feedback'), {
            pagePath: queued.pagePath,
            pageTitle: queued.pageTitle,
            scope: queued.scope,
            category: queued.category,
            authorRole: queued.authorRole,
            authorTeamTag: queued.authorTeamTag || '',
            message: queued.message,
            status: 'open',
            createdAt: fbSdk.serverTimestamp(),
            posterUid: currentUser ? currentUser.uid : ''
          });
        } catch (e) {
          remaining.push(queued);
        }
      }
      offlineQueue = remaining;
      saveJsonStorage(OFFLINE_QUEUE_KEY, offlineQueue);
      renderCommentsList();
    }

    function subscribeToLiveFeed() {
      if (!fbSdk || !db) return;
      if (unsubscribeSnapshot) {
        unsubscribeSnapshot();
        unsubscribeSnapshot = null;
      }

      var colRef = fbSdk.collection(db, 'page_feedback');
      var q = fbSdk.query(colRef, fbSdk.orderBy('createdAt', 'desc'), fbSdk.limit(100));

      unsubscribeSnapshot = fbSdk.onSnapshot(
        q,
        function (snapshot) {
          isCloudConnected = true;
          updateSyncPill(true, '🟢 Live Shared Board (Dallas Cloud)');
          var docs = [];
          snapshot.forEach(function (docSnap) {
            var d = docSnap.data() || {};
            var tsMs = Date.now();
            if (d.createdAt && typeof d.createdAt.toMillis === 'function') {
              tsMs = d.createdAt.toMillis();
            }
            docs.push({
              id: docSnap.id,
              pagePath: d.pagePath || 'index.html',
              pageTitle: d.pageTitle || 'Cool Schools',
              scope: d.scope || 'this_page',
              category: d.category || 'improvement',
              authorRole: d.authorRole || 'Community / Family Member',
              authorTeamTag: d.authorTeamTag || '',
              message: d.message || '',
              status: d.status || 'open',
              createdAtMs: tsMs,
              posterUid: d.posterUid || ''
            });
          });
          cloudComments = docs;
          saveJsonStorage(LOCAL_CACHE_KEY, docs.slice(0, 60));
          renderCommentsList();
          flushOfflineQueue();
        },
        function () {
          isCloudConnected = false;
          updateSyncPill(false, '🟠 Offline Local View');
          renderCommentsList();
        }
      );
    }

    async function connectFirebase() {
      if (!navigator.onLine) {
        updateSyncPill(false, '🟠 Offline Tablet Mode');
        renderCommentsList();
        return;
      }

      try {
        var cfg = (window.APP_CONFIG &&
          window.APP_CONFIG.firebaseFeedback &&
          window.APP_CONFIG.firebaseFeedback.firebaseConfig) ||
          DEFAULT_FIREBASE_CONFIG;

        var appMod = await import('https://www.gstatic.com/firebasejs/11.1.0/firebase-app.js');
        var fsMod = await import('https://www.gstatic.com/firebasejs/11.1.0/firebase-firestore.js');
        var authMod = await import('https://www.gstatic.com/firebasejs/11.1.0/firebase-auth.js');

        fbSdk = {
          collection: fsMod.collection,
          addDoc: fsMod.addDoc,
          query: fsMod.query,
          orderBy: fsMod.orderBy,
          limit: fsMod.limit,
          onSnapshot: fsMod.onSnapshot,
          serverTimestamp: fsMod.serverTimestamp,
          doc: fsMod.doc,
          deleteDoc: fsMod.deleteDoc,
          updateDoc: fsMod.updateDoc,
          GoogleAuthProvider: authMod.GoogleAuthProvider,
          signInWithPopup: authMod.signInWithPopup,
          signOut: authMod.signOut
        };

        var existingApps = appMod.getApps();
        var app = existingApps.length ? existingApps[0] : appMod.initializeApp(cfg);
        db = fsMod.getFirestore(app);
        auth = authMod.getAuth(app);

        authMod.onAuthStateChanged(auth, function (user) {
          currentUser = user || null;
          var email = (user && user.email ? user.email.toLowerCase() : '');
          isModerator = Boolean(
            user &&
            user.emailVerified &&
            (email.slice(-10) === '@utrgv.edu' || email.slice(-15) === '@texastrees.org')
          );
          if (modBtn) {
            modBtn.textContent = isModerator ? '🔓 Moderator Active (Sign Out)' : '🔑 Moderator';
          }
          renderCommentsList();
        });

        try {
          if (!auth.currentUser) {
            await authMod.signInAnonymously(auth);
          }
        } catch (anonErr) {
          // Anonymous auth is optional; unauthenticated reads & validated creates still work seamlessly
        }

        subscribeToLiveFeed();
      } catch (err) {
        isCloudConnected = false;
        updateSyncPill(false, '🟠 Offline Local Mode');
        renderCommentsList();
      }
    }

    // Bind UI Controls
    var scopeBtns = mountEl.querySelectorAll('.cs-fb-scope-btn');
    for (var i = 0; i < scopeBtns.length; i++) {
      scopeBtns[i].addEventListener('click', function () {
        selectedScope = this.getAttribute('data-scope') || 'this_page';
        for (var j = 0; j < scopeBtns.length; j++) {
          scopeBtns[j].classList.remove('active');
        }
        this.classList.add('active');
      });
    }

    if (msgInput && charCount) {
      msgInput.addEventListener('input', function () {
        charCount.textContent = (this.value || '').length + ' / 1200';
      });
    }

    if (tabPageBtn && tabAllBtn) {
      tabPageBtn.addEventListener('click', function () {
        activeTab = 'page';
        tabPageBtn.classList.add('active');
        tabAllBtn.classList.remove('active');
        renderCommentsList();
      });

      tabAllBtn.addEventListener('click', function () {
        activeTab = 'all';
        tabAllBtn.classList.add('active');
        tabPageBtn.classList.remove('active');
        renderCommentsList();
      });
    }

    if (exportBtn) {
      exportBtn.addEventListener('click', function () {
        var rows = getVisibleItems();
        if (!rows.length) {
          setAlert('error', 'No comments available to export yet.');
          return;
        }
        var header = ['Timestamp', 'Page', 'Scope', 'Role', 'Team_Label', 'Category', 'Status', 'Message'];
        var lines = [header.join(',')];
        rows.forEach(function (r) {
          var cols = [
            new Date(r.createdAtMs || Date.now()).toISOString(),
            r.pagePath,
            r.scope,
            r.authorRole,
            r.authorTeamTag || '',
            r.category,
            r.status,
            (r.message || '').replace(/\r?\n/g, ' ')
          ].map(function (val) {
            return '"' + String(val).replace(/"/g, '""') + '"';
          });
          lines.push(cols.join(','));
        });
        var blob = new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8;' });
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = 'cool_schools_feedback_' + new Date().toISOString().slice(0, 10) + '.csv';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      });
    }

    if (modBtn) {
      modBtn.addEventListener('click', async function () {
        if (!fbSdk || !auth) {
          setAlert('error', 'Live cloud connection is required for Moderator sign-in.');
          return;
        }
        if (isModerator) {
          await fbSdk.signOut(auth);
          setAlert('success', 'Signed out of Moderator session.');
          return;
        }
        try {
          var provider = new fbSdk.GoogleAuthProvider();
          await fbSdk.signInWithPopup(auth, provider);
          setAlert('success', 'Signed in! Verified UTRGV and Texas Trees Foundation accounts can resolve or delete notes.');
        } catch (e) {
          setAlert('error', 'Moderator Google Sign-In was cancelled or is not yet enabled in Firebase Auth console.');
        }
      });
    }

    if (formEl) {
      formEl.addEventListener('submit', async function (ev) {
        ev.preventDefault();
        setAlert('', '');

        var rawTeam = ((teamInput && teamInput.value) || '').trim().slice(0, 50);
        var rawMsg = ((msgInput && msgInput.value) || '').trim();
        var roleVal = (roleSelect && roleSelect.value) || 'TTFS Team';
        var catVal = (catSelect && catSelect.value) || 'improvement';

        if (rawMsg.length < 3) {
          setAlert('error', 'Please enter at least a few words describing your suggestion or note.');
          return;
        }

        var piiErr = findPiiIssue(rawMsg) || findPiiIssue(rawTeam);
        if (piiErr) {
          setAlert('error', piiErr);
          return;
        }

        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.textContent = 'Posting to Shared Board...';
        }

        var payload = {
          pagePath: currentPagePath,
          pageTitle: currentPageTitle,
          scope: selectedScope,
          category: catVal,
          authorRole: roleVal,
          authorTeamTag: rawTeam,
          message: rawMsg.slice(0, 1200)
        };

        if (isCloudConnected && fbSdk && db) {
          try {
            await fbSdk.addDoc(fbSdk.collection(db, 'page_feedback'), {
              pagePath: payload.pagePath,
              pageTitle: payload.pageTitle,
              scope: payload.scope,
              category: payload.category,
              authorRole: payload.authorRole,
              authorTeamTag: payload.authorTeamTag,
              message: payload.message,
              status: 'open',
              createdAt: fbSdk.serverTimestamp(),
              posterUid: currentUser ? currentUser.uid : ''
            });
            if (msgInput) msgInput.value = '';
            if (charCount) charCount.textContent = '0 / 1200';
            setAlert('success', '✅ Thank you! Your note is now live on the shared Cool Schools feedback board.');
          } catch (cloudErr) {
            offlineQueue.unshift({
              localId: 'local_' + Date.now(),
              pagePath: payload.pagePath,
              pageTitle: payload.pageTitle,
              scope: payload.scope,
              category: payload.category,
              authorRole: payload.authorRole,
              authorTeamTag: payload.authorTeamTag,
              message: payload.message,
              status: 'open',
              createdAtMs: Date.now(),
              isOfflineQueued: true
            });
            saveJsonStorage(OFFLINE_QUEUE_KEY, offlineQueue);
            if (msgInput) msgInput.value = '';
            if (charCount) charCount.textContent = '0 / 1200';
            setAlert('success', '⏳ Saved locally and queued to sync automatically when cloud connection resumes.');
            renderCommentsList();
          }
        } else {
          offlineQueue.unshift({
            localId: 'local_' + Date.now(),
            pagePath: payload.pagePath,
            pageTitle: payload.pageTitle,
            scope: payload.scope,
            category: payload.category,
            authorRole: payload.authorRole,
            authorTeamTag: payload.authorTeamTag,
            message: payload.message,
            status: 'open',
            createdAtMs: Date.now(),
            isOfflineQueued: true
          });
          saveJsonStorage(OFFLINE_QUEUE_KEY, offlineQueue);
          if (msgInput) msgInput.value = '';
          if (charCount) charCount.textContent = '0 / 1200';
          setAlert('success', '⏳ Device is offline—your note is saved locally and will sync automatically when back online.');
          renderCommentsList();
        }

        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.textContent = '📌 Post Improvement Note to Shared Board';
        }
      });
    }

    window.addEventListener('online', function () {
      if (!isCloudConnected) {
        connectFirebase();
      } else {
        flushOfflineQueue();
      }
    });

    renderCommentsList();
    connectFirebase();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initFeedbackController);
  } else {
    initFeedbackController();
  }
})();

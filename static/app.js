const CITIES = [
  "İstanbul", "Ankara", "İzmir", "Bursa", "Antalya", "Adana", "Konya", "Gaziantep", "Şanlıurfa", "Kocaeli",
  "Mersin", "Diyarbakır", "Hatay", "Manisa", "Kayseri", "Samsun", "Balıkesir", "Kahramanmaraş", "Van", "Aydın",
  "Denizli", "Sakarya", "Tekirdağ", "Muğla", "Eskişehir", "Mardin", "Malatya", "Trabzon", "Erzurum", "Ordu",
  "Afyonkarahisar", "Sivas", "Adıyaman", "Tokat", "Zonguldak", "Elazığ", "Kütahya", "Batman", "Çanakkale", "Osmaniye",
  "Çorum", "Şırnak", "Giresun", "Isparta", "Ağrı", "Yozgat", "Muş", "Edirne", "Aksaray", "Kastamonu",
  "Uşak", "Düzce", "Kırklareli", "Niğde", "Bitlis", "Rize", "Amasya", "Siirt", "Bolu", "Nevşehir",
  "Yalova", "Bingöl", "Kırıkkale", "Hakkari", "Burdur", "Kars", "Karaman", "Karabük", "Kırşehir", "Erzincan",
  "Bilecik", "Sinop", "Iğdır", "Bartın", "Çankırı", "Artvin", "Gümüşhane", "Kilis", "Ardahan", "Tunceli", "Bayburt",
  "London", "New York", "Tokyo", "Berlin", "Paris", "Amsterdam", "Zurich", "Seoul", "Singapore", "Toronto", "Sydney", "Diğer"
];

const SESSION_KEY = "psymetrics_session_v2";
const LETTERS = ["A", "B", "C", "D", "E", "F"];

const state = {
  user: null,
  token: null,
  tests: [],
  classificationTable: [],
  cognitiveTable: [],
  selectedTestMeta: null,
  activeTest: null,
  currentIndex: 0,
  answers: {},
  psiInputMode: "keyboard",
  timerInterval: null,
  remainingSeconds: 0,
  startedAtMs: 0,
  lastViewBeforeBoard: "view-onboarding",
  lastAttemptId: null,
  lastResultData: null,
  reviewFilter: "all",
  optionDisplayMap: {}, // qid -> { origKey: displayLetter }
};

const $ = (id) => document.getElementById(id);

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function getClientId() {
  const k = "psymetrics_cid_v2";
  try {
    let cid = localStorage.getItem(k);
    if (!cid) {
      cid = "c_" + Math.random().toString(36).slice(2, 10) + Date.now().toString(36);
      localStorage.setItem(k, cid);
    }
    return cid;
  } catch (_) {
    return "c_" + Math.random().toString(36).slice(2, 10);
  }
}
const CLIENT_ID = getClientId();

function authHeaders(extra = {}) {
  const h = { "X-Client-Id": CLIENT_ID, ...extra };
  if (state.token) h["Authorization"] = `Bearer ${state.token}`;
  return h;
}

async function refreshOnlineCount() {
  if (document.visibilityState && document.visibilityState !== "visible") return;
  try {
    const r = await fetch(`/api/online?cid=${encodeURIComponent(CLIENT_ID)}`, { headers: { "X-Client-Id": CLIENT_ID } });
    if (!r.ok) return;
    const d = await r.json();
    const el = $("online-count");
    if (el && typeof d.online === "number") el.textContent = String(d.online);
  } catch (_) {}
}

let activeModuleCleanup = null;
function clearActiveModule() {
  if (typeof activeModuleCleanup === "function") {
    activeModuleCleanup();
    activeModuleCleanup = null;
  }
}

let authMode = "register";

function saveSession(user, token) {
  try { localStorage.setItem(SESSION_KEY, JSON.stringify({ user, token })); } catch (_) {}
}

function clearSession() {
  try {
    localStorage.removeItem(SESSION_KEY);
    localStorage.removeItem("psymetrics_user_v1");
  } catch (_) {}
}

function applyLoggedInUser(user, token) {
  state.user = user;
  if (token) state.token = token;
  saveSession(state.user, state.token);
  $("user-pill").textContent = `👤 ${user.username}`;
  $("user-pill").classList.remove("hidden");
  $("btn-settings").classList.remove("hidden");
  $("btn-logout").classList.remove("hidden");
}

async function logoutUser() {
  clearActiveModule();
  clearInterval(state.timerInterval);
  state.timerInterval = null;
  if (state.token) {
    fetch("/api/logout", { method: "POST", headers: authHeaders() }).catch(() => {});
  }
  state.user = null;
  state.token = null;
  clearSession();
  $("user-pill").classList.add("hidden");
  $("btn-settings").classList.add("hidden");
  $("btn-logout").classList.add("hidden");
  closeModals();
  showView("view-onboarding");
}

function showView(viewId, pushHistory = true) {
  if (viewId !== "view-quiz") clearActiveModule();
  document.body.classList.toggle("in-quiz", viewId === "view-quiz");
  document.querySelectorAll(".view").forEach((v) => v.classList.add("hidden"));
  $(viewId).classList.remove("hidden");
  window.scrollTo({ top: 0, behavior: "instant" });
  if (pushHistory) {
    try {
      const curState = history.state;
      if (!curState || curState.view !== viewId) {
        history.pushState({ view: viewId }, "", `#${viewId.replace("view-", "")}`);
      }
    } catch (_) {}
  }
}

window.addEventListener("popstate", (e) => {
  const targetView = (e.state && e.state.view) || (state.user ? "view-tests" : "view-onboarding");
  if (state.timerInterval) {
    const leave = confirm("Test devam ediyor. Çıkmak istediğinize emin misiniz?");
    if (!leave) {
      history.pushState({ view: "view-quiz" }, "", "#quiz");
      return;
    }
    clearInterval(state.timerInterval);
    state.timerInterval = null;
    clearActiveModule();
  }
  if (targetView === "view-quiz" || (targetView === "view-briefing" && !state.selectedTestMeta)) {
    showView(state.user ? "view-tests" : "view-onboarding", false);
    return;
  }
  if (targetView === "view-tests" && !state.user) {
    showView("view-onboarding", false);
    return;
  }
  showView(targetView, false);
});

function formatTime(sec) {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

function shuffleArray(arr) {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

// ---------------- SVG RENDERERS ----------------
let svgUid = 0;

function renderCellSVG(cell, size = 86) {
  if (!cell) return `<div class="missing">?</div>`;
  const uid = ++svgUid;
  const c = cell.color || "#38bdf8";

  if (cell.grid3) {
    let rects = "";
    const pad = 10, gap = 4, cellSz = (size - pad * 2 - gap * 2) / 3;
    for (let i = 0; i < 9; i++) {
      const r = Math.floor(i / 3), col = i % 3;
      const x = pad + col * (cellSz + gap);
      const y = pad + r * (cellSz + gap);
      const on = cell.grid3[i] === 1;
      rects += `<rect x="${x}" y="${y}" width="${cellSz}" height="${cellSz}" rx="3" fill="${on ? c : "rgba(148,163,184,0.12)"}" stroke="rgba(148,163,184,0.28)" stroke-width="1"/>`;
    }
    return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">${rects}</svg>`;
  }

  if (cell.segments) {
    const m = 16, e = size - 16, mid = size / 2;
    const map = {
      top:    `<line x1="${m}" y1="${m}" x2="${e}" y2="${m}" />`,
      bottom: `<line x1="${m}" y1="${e}" x2="${e}" y2="${e}" />`,
      left:   `<line x1="${m}" y1="${m}" x2="${m}" y2="${e}" />`,
      right:  `<line x1="${e}" y1="${m}" x2="${e}" y2="${e}" />`,
      diag1:  `<line x1="${m}" y1="${m}" x2="${e}" y2="${e}" />`,
      diag2:  `<line x1="${e}" y1="${m}" x2="${m}" y2="${e}" />`,
      crossH: `<line x1="${m}" y1="${mid}" x2="${e}" y2="${mid}" />`,
      crossV: `<line x1="${mid}" y1="${m}" x2="${mid}" y2="${e}" />`,
    };
    const lines = cell.segments.map((s) => map[s] || "").join("");
    return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
      <rect x="${m}" y="${m}" width="${e - m}" height="${e - m}" fill="none" stroke="rgba(148,163,184,0.12)" stroke-dasharray="3 3"/>
      <g stroke="${c}" stroke-width="4" stroke-linecap="round">${lines}</g>
    </svg>`;
  }

  if (cell.shape === "arrow") {
    const mid = size / 2;
    const rot = cell.rot || 0;
    const dotsCount = cell.dots || 0;
    let dotsSvg = "";
    const startX = mid - ((dotsCount - 1) * 9) / 2;
    for (let i = 0; i < dotsCount; i++) {
      dotsSvg += `<circle cx="${startX + i * 9}" cy="${size - 10}" r="3" fill="${c}"/>`;
    }
    return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
      <g transform="rotate(${rot} ${mid} ${mid - 6})">
        <line x1="${mid}" y1="${mid + 14}" x2="${mid}" y2="${mid - 20}" stroke="${c}" stroke-width="4.2" stroke-linecap="round"/>
        <polyline points="${mid - 11},${mid - 9} ${mid},${mid - 22} ${mid + 11},${mid - 9}" fill="none" stroke="${c}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
      </g>
      ${dotsSvg}
    </svg>`;
  }

  const defs = cell.fill === "striped"
    ? `<defs><pattern id="st_${uid}" width="6" height="6" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="6" stroke="${c}" stroke-width="2.5"/></pattern></defs>`
    : "";
  const fillAttr = cell.fill === "outline" ? "none" : (cell.fill === "striped" ? `url(#st_${uid})` : c);

  const drawShape = (shape, cx, cy, r, fill, stroke) => {
    if (shape === "circle") return `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="3"/>`;
    if (shape === "square") return `<rect x="${cx - r}" y="${cy - r}" width="${r * 2}" height="${r * 2}" rx="3" fill="${fill}" stroke="${stroke}" stroke-width="3"/>`;
    if (shape === "triangle") return `<polygon points="${cx},${cy - r} ${cx + r},${cy + r} ${cx - r},${cy + r}" fill="${fill}" stroke="${stroke}" stroke-width="3" stroke-linejoin="round"/>`;
    if (shape === "diamond") return `<polygon points="${cx},${cy - r} ${cx + r},${cy} ${cx},${cy + r} ${cx - r},${cy}" fill="${fill}" stroke="${stroke}" stroke-width="3" stroke-linejoin="round"/>`;
    return "";
  };

  const count = cell.count || 1;
  let body = "";
  const mid = size / 2;
  if (count === 1) {
    body += drawShape(cell.shape, mid, mid, size * 0.27, fillAttr, c);
    if (cell.inner) {
      body += drawShape(cell.inner, mid, mid, size * 0.11, cell.innerColor || "#f59e0b", cell.innerColor || "#f59e0b");
    }
  } else if (count === 2) {
    body += drawShape(cell.shape, mid - size * 0.2, mid, size * 0.145, fillAttr, c);
    body += drawShape(cell.shape, mid + size * 0.2, mid, size * 0.145, fillAttr, c);
  } else if (count === 3) {
    body += drawShape(cell.shape, mid, mid - size * 0.18, size * 0.125, fillAttr, c);
    body += drawShape(cell.shape, mid - size * 0.2, mid + size * 0.16, size * 0.125, fillAttr, c);
    body += drawShape(cell.shape, mid + size * 0.2, mid + size * 0.16, size * 0.125, fillAttr, c);
  }

  return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">${defs}${body}</svg>`;
}

function renderFaceSymbol(sym, cx, cy) {
  const s = 11;
  switch (sym) {
    case "circle":   return `<circle cx="${cx}" cy="${cy}" r="${s}" fill="#38bdf8"/>`;
    case "square":   return `<rect x="${cx-s}" y="${cy-s}" width="${s*2}" height="${s*2}" fill="#10b981"/>`;
    case "triangle": return `<polygon points="${cx},${cy-s} ${cx+s},${cy+s} ${cx-s},${cy+s}" fill="#f59e0b"/>`;
    case "diamond":  return `<polygon points="${cx},${cy-s} ${cx+s},${cy} ${cx},${cy+s} ${cx-s},${cy}" fill="#a855f7"/>`;
    case "cross":    return `<g stroke="#ef4444" stroke-width="4" stroke-linecap="round"><line x1="${cx-s}" y1="${cy}" x2="${cx+s}" y2="${cy}"/><line x1="${cx}" y1="${cy-s}" x2="${cx}" y2="${cy+s}"/></g>`;
    case "star":     return `<polygon points="${cx},${cy-12} ${cx+3.5},${cy-3.5} ${cx+12},${cy-3.5} ${cx+5},${cy+2} ${cx+7.5},${cy+11} ${cx},${cy+6} ${cx-7.5},${cy+11} ${cx-5},${cy+2} ${cx-12},${cy-3.5} ${cx-3.5},${cy-3.5}" fill="#facc15"/>`;
    case "hex":      return `<polygon points="${cx},${cy-12} ${cx+10},${cy-6} ${cx+10},${cy+6} ${cx},${cy+12} ${cx-10},${cy+6} ${cx-10},${cy-6}" fill="#ec4899"/>`;
    case "ring":     return `<circle cx="${cx}" cy="${cy}" r="10" fill="none" stroke="#22d3ee" stroke-width="4"/>`;
    case "dot3":     return `<g fill="#fb923c"><circle cx="${cx-7}" cy="${cy+5}" r="3.5"/><circle cx="${cx+7}" cy="${cy+5}" r="3.5"/><circle cx="${cx}" cy="${cy-6}" r="3.5"/></g>`;
    default: return "";
  }
}

function renderCubeSVG(cube, size = 110) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 120 120">
    <polygon points="60,12 106,36 60,60 14,36" fill="#1e293b" stroke="#64748b" stroke-width="2"/>
    <polygon points="14,36 60,60 60,108 14,84" fill="#0f172a" stroke="#64748b" stroke-width="2"/>
    <polygon points="106,36 60,60 60,108 106,84" fill="#162033" stroke="#64748b" stroke-width="2"/>
    ${renderFaceSymbol(cube.top, 60, 36)}
    ${renderFaceSymbol(cube.left, 37, 72)}
    ${renderFaceSymbol(cube.right, 83, 72)}
  </svg>`;
}

function renderVisualBlock(visual, compact = false) {
  if (!visual || visual.type === "none" || visual.type === "odd_one_out") return "";
  const cellSz = compact ? 64 : 84;
  if (visual.type === "matrix3x3") {
    const cellsHtml = visual.cells.map((cell) =>
      `<div class="matrix-cell${cell === null ? " missing" : ""}">${cell === null ? "?" : renderCellSVG(cell, cellSz)}</div>`
    ).join("");
    return `<div class="matrix-grid">${cellsHtml}</div>`;
  }
  if (visual.type === "cube3d") {
    const sz = compact ? 96 : (window.innerWidth <= 640 ? 112 : 140);
    return `<div style="text-align:center;">
      <div class="muted small" style="margin-bottom:4px;">Referans Küp</div>
      ${renderCubeSVG(visual.ref, sz)}
    </div>`;
  }
  if (visual.type === "analogy") {
    const sz = compact ? 54 : 68;
    return `<div class="analogy-box">
      <div class="analogy-pair">
        <div class="analogy-cell">${renderCellSVG(visual.a, sz)}</div>
        <span class="analogy-arrow">→</span>
        <div class="analogy-cell">${renderCellSVG(visual.b, sz)}</div>
      </div>
      <span class="analogy-sep">ise</span>
      <div class="analogy-pair">
        <div class="analogy-cell">${renderCellSVG(visual.c, sz)}</div>
        <span class="analogy-arrow">→</span>
        <div class="analogy-cell missing">?</div>
      </div>
    </div>`;
  }
  if (visual.type === "sequence_visual") {
    const sz = compact ? 48 : 58;
    const itemsHtml = visual.items.map((cell) => `<div class="seq-cell">${renderCellSVG(cell, sz)}</div>`).join("");
    return `<div class="seq-row">${itemsHtml}<div class="seq-cell missing">?</div></div>`;
  }
  if (visual.type === "numgrid") {
    const cellsHtml = visual.cells.map((v) =>
      `<div class="num-cell${v === "?" ? " missing" : ""}">${escapeHtml(v)}</div>`
    ).join("");
    return `<div class="num-grid">${cellsHtml}</div>`;
  }
  return "";
}

function renderBellCurveSVG(iq) {
  const w = 440, h = 124, padX = 24, baseY = 98;
  const minIQ = 55, maxIQ = 145;
  const xOf = (val) => padX + ((val - minIQ) / (maxIQ - minIQ)) * (w - padX * 2);
  const yOf = (val) => {
    const z = (val - 100) / 15;
    return baseY - Math.exp(-0.5 * z * z) * 72;
  };
  let pts = [];
  for (let v = minIQ; v <= maxIQ; v += 1) pts.push(`${xOf(v).toFixed(1)},${yOf(v).toFixed(1)}`);
  const pathD = `M ${xOf(minIQ)},${baseY} L ${pts.join(" L ")} L ${xOf(maxIQ)},${baseY} Z`;
  const clampedIQ = Math.max(minIQ, Math.min(maxIQ, iq));
  const ux = xOf(clampedIQ), uy = yOf(clampedIQ);
  const ticks = [70, 85, 100, 115, 130, 145].map((t) =>
    `<text x="${xOf(t)}" y="${baseY + 18}" fill="#94a3b8" font-size="11" text-anchor="middle">${t}</text>`
  ).join("");
  const gradId = `bellGrad_${++svgUid}`;
  const labelX = Math.max(padX + 28, Math.min(w - padX - 28, ux));
  return `<svg width="100%" viewBox="0 0 ${w} ${h}">
    <defs>
      <linearGradient id="${gradId}" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.18"/>
        <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.34"/>
        <stop offset="100%" stop-color="#a855f7" stop-opacity="0.45"/>
      </linearGradient>
    </defs>
    <path d="${pathD}" fill="url(#${gradId})" stroke="#38bdf8" stroke-width="2"/>
    <line x1="${padX}" y1="${baseY}" x2="${w - padX}" y2="${baseY}" stroke="rgba(148,163,184,0.35)"/>
    <line x1="${ux}" y1="${uy}" x2="${ux}" y2="${baseY}" stroke="#a855f7" stroke-width="2.5" stroke-dasharray="4 3"/>
    <circle cx="${ux}" cy="${uy}" r="5.5" fill="#a855f7" stroke="#fff" stroke-width="2"/>
    <text x="${labelX}" y="${Math.max(14, uy - 10)}" fill="#f8fafc" font-size="12" font-weight="700" text-anchor="middle">Siz (${iq})</text>
    ${ticks}
  </svg>`;
}

// ---------------- INIT & ONBOARDING ----------------
let isSubmittingTest = false;
let boardReqSeq = 0;

function getCurrentVisibleViewId() {
  const active = document.querySelector(".view:not(.hidden)");
  return active ? active.id : (state.user ? "view-tests" : "view-onboarding");
}

async function init() {
  const citySelect = $("input-city");
  CITIES.forEach((c) => {
    const opt = document.createElement("option");
    opt.value = c;
    opt.textContent = c;
    citySelect.appendChild(opt);
  });

  try {
    const res = await fetch("/api/tests");
    if (!res.ok) throw new Error("Testler yüklenemedi.");
    const data = await res.json();
    state.tests = data.tests || [];
    state.classificationTable = data.classification_table || [];
    state.cognitiveTable = data.cognitive_table || [];
    renderTestsGrid();
  } catch (_) {
    const errBox = $("onboarding-error");
    errBox.textContent = "Sunucuya bağlanılamadı. Lütfen sayfayı yenileyin.";
    errBox.classList.remove("hidden");
  }

  const setAuthMode = (mode) => {
    authMode = mode;
    const isReg = mode === "register";
    $("tab-register").classList.toggle("active", isReg);
    $("tab-login").classList.toggle("active", !isReg);
    $("register-only-fields").classList.toggle("hidden", !isReg);
    $("input-city").required = isReg;
    $("input-age").required = isReg;
    $("btn-continue").textContent = isReg ? "Hesap Aç ve Başla →" : "Giriş Yap →";
    $("username-status").textContent = isReg ? "Sıralamada görünecek takma adınız." : "Kayıtlı kullanıcı adınızı girin.";
    $("username-status").className = "field-hint";
    $("onboarding-error").classList.add("hidden");
  };
  $("tab-register").addEventListener("click", () => setAuthMode("register"));
  $("tab-login").addEventListener("click", () => setAuthMode("login"));
  $("btn-logout").addEventListener("click", () => logoutUser());
  $("btn-settings").addEventListener("click", () => openSettingsModal());
  $("btn-close-settings").addEventListener("click", () => closeModals());
  $("btn-save-settings").addEventListener("click", () => savePrivacySettings());
  $("btn-delete-account").addEventListener("click", () => handleDeleteAccount());
  $("btn-open-kvkk").addEventListener("click", () => openKvkkModal());
  $("btn-onboarding-kvkk").addEventListener("click", () => openKvkkModal());
  $("btn-close-kvkk").addEventListener("click", () => closeModals());
  $("btn-ok-kvkk").addEventListener("click", () => closeModals());
  ["modal-settings", "modal-kvkk"].forEach((mid) => {
    $(mid).addEventListener("click", (e) => { if (e.target === $(mid)) closeModals(); });
  });
  $("btn-exit-quiz").addEventListener("click", () => {
    if (confirm("Testten çıkmak istediğinize emin misiniz? İlerlemeniz kaydedilmeyecek.")) {
      clearInterval(state.timerInterval);
      state.timerInterval = null;
      clearActiveModule();
      showView("view-tests");
    }
  });

  // Restore token-authenticated session (never wipe session on temporary 502/503 wake-up!)
  try {
    const savedRaw = localStorage.getItem(SESSION_KEY);
    if (savedRaw) {
      const saved = JSON.parse(savedRaw);
      if (saved && saved.token) {
        state.token = saved.token;
        let meRes = await fetch("/api/me", { headers: authHeaders() });
        if (meRes.status === 502 || meRes.status === 503 || meRes.status === 504) {
          await new Promise((r) => setTimeout(r, 1200));
          meRes = await fetch("/api/me", { headers: authHeaders() });
        }
        if (meRes.ok) {
          const meData = await meRes.json();
          if (meData.user) {
            applyLoggedInUser(meData.user, saved.token);
            history.replaceState({ view: "view-tests" }, "", "#tests");
            showView("view-tests", false);
          }
        } else if (meRes.status === 401) {
          state.token = null;
          clearSession();
        } else if (saved.user) {
          // Keep cached user view if DB is momentarily waking up
          applyLoggedInUser(saved.user, saved.token);
          history.replaceState({ view: "view-tests" }, "", "#tests");
          showView("view-tests", false);
        }
      }
    } else {
      history.replaceState({ view: "view-onboarding" }, "", "#onboarding");
    }
  } catch (_) {}

  refreshOnlineCount();

  // Live username check
  let checkTimer = null;
  $("input-username").addEventListener("input", (e) => {
    const val = e.target.value.trim();
    const hint = $("username-status");
    clearTimeout(checkTimer);
    if (authMode !== "register") {
      hint.textContent = "Kayıtlı kullanıcı adınızı girin.";
      hint.className = "field-hint";
      return;
    }
    if (val.length < 2) {
      hint.textContent = "En az 2 karakter olmalıdır.";
      hint.className = "field-hint";
      return;
    }
    const reqVal = val;
    checkTimer = setTimeout(async () => {
      try {
        const r = await fetch(`/api/check-username?username=${encodeURIComponent(reqVal)}`);
        if (!r.ok) return;
        const d = await r.json();
        if ($("input-username").value.trim() !== reqVal || authMode !== "register") return;
        if (d.available) {
          hint.textContent = "✓ Bu kullanıcı adı kullanılabilir.";
          hint.className = "field-hint ok";
        } else {
          hint.textContent = d.reason ? `✗ ${d.reason}` : "✗ Bu kullanıcı adı alınmış (sizinse 'Giriş Yap' sekmesini kullanın).";
          hint.className = "field-hint bad";
        }
      } catch (_) {}
    }, 280);
  });

  $("onboarding-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = $("btn-continue");
    if (btn.disabled) return;
    const username = $("input-username").value.trim();
    const password = $("input-password").value;
    const city = $("input-city").value.trim();
    const age = parseInt($("input-age").value, 10);
    const errBox = $("onboarding-error");
    errBox.classList.add("hidden");

    btn.disabled = true;
    try {
      const endpoint = authMode === "login" ? "/api/login" : "/api/register";
      const payload = authMode === "login" ? { username, password } : { username, password, city, age };
      const r = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const d = await r.json();
      if (!r.ok) {
        errBox.textContent = d.error || "İşlem başarısız.";
        errBox.classList.remove("hidden");
        return;
      }
      applyLoggedInUser(d.user, d.token);
      showView("view-tests");
    } catch (_) {
      errBox.textContent = "Sunucuya bağlanılamadı. Lütfen tekrar deneyin.";
      errBox.classList.remove("hidden");
    } finally {
      btn.disabled = false;
    }
  });

  // Nav & actions
  $("brand-home").addEventListener("click", () => {
    if (state.timerInterval) return;
    showView(state.user ? "view-tests" : "view-onboarding");
  });
  $("btn-nav-exam-calc").addEventListener("click", () => {
    if (state.timerInterval) return;
    const cur = getCurrentVisibleViewId();
    if (cur !== "view-exam-calc" && cur !== "view-leaderboard") state.lastViewBeforeBoard = cur;
    showView("view-exam-calc");
  });
  $("btn-exam-back").addEventListener("click", () => showView(state.lastViewBeforeBoard || (state.user ? "view-tests" : "view-onboarding")));
  $("btn-calc-exam-iq").addEventListener("click", () => calculateExamIQ());
  $("btn-clear-exam-iq").addEventListener("click", () => {
    ["exam-cci", "exam-gf24", "exam-icar", "exam-mars"].forEach((id) => { $(id).value = ""; });
    $("exam-error").classList.add("hidden");
    $("exam-res-body").classList.add("hidden");
    $("exam-res-empty").classList.remove("hidden");
  });
  $("btn-nav-leaderboard").addEventListener("click", () => {
    if (state.timerInterval) return;
    openLeaderboard();
  });
  $("btn-hero-leaderboard").addEventListener("click", () => openLeaderboard());
  $("btn-back-to-tests").addEventListener("click", () => showView("view-tests"));
  $("btn-start-test").addEventListener("click", () => startActiveTest());
  $("btn-prev-q").addEventListener("click", () => { if (state.currentIndex > 0) { state.currentIndex--; renderQuestion(); } });
  $("btn-next-q").addEventListener("click", () => { if (state.currentIndex < state.activeTest.questions.length - 1) { state.currentIndex++; renderQuestion(); } });
  $("btn-finish-q").addEventListener("click", () => submitTest(false));
  $("btn-result-board").addEventListener("click", () => openLeaderboard(state.activeTest ? state.activeTest.id : "all", "world"));
  $("btn-result-another").addEventListener("click", () => showView("view-tests"));
  $("btn-board-back").addEventListener("click", () => showView(state.lastViewBeforeBoard || (state.user ? "view-tests" : "view-onboarding")));

  // Certificate download & PDF print
  $("btn-download-cert").addEventListener("click", () => downloadCertificatePNG());
  $("btn-print-cert").addEventListener("click", () => printCertificatePDF());

  // Review filters
  document.querySelectorAll(".review-filters .filter-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".review-filters .filter-chip").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.reviewFilter = btn.dataset.filter;
      if (state.lastResultData) renderReviewList(state.lastResultData.review || []);
    });
  });

  $("filter-test").addEventListener("change", () => loadLeaderboard());
  $("filter-scope").addEventListener("change", () => {
    const isCity = $("filter-scope").value === "city";
    $("filter-city-wrap").classList.toggle("hidden", !isCity);
    loadLeaderboard();
  });
  $("filter-city").addEventListener("change", () => loadLeaderboard());
}

// ---------------- TEST SELECTION & BRIEFING ----------------
function renderTestsGrid() {
  const grid = $("tests-grid");
  grid.innerHTML = "";
  const mainTests = state.tests.filter((t) => t.is_full_iq);
  const subTests = state.tests.filter((t) => !t.is_full_iq);

  const buildCard = (t, featured = false) => {
    const card = document.createElement("div");
    card.className = "test-card" + (featured ? " featured-card" : "");
    card.innerHTML = `
      <div>
        <span class="badge ${featured ? "" : "open"}">${featured ? "⭐ ÖNERİLEN ANA TEST · TAHMİNİ IQ" : escapeHtml(t.badge)}</span>
        <h3>${escapeHtml(t.title)}</h3>
        <p class="muted small" style="margin-top:8px;">${escapeHtml(t.short_desc)}</p>
      </div>
      <div>
        <div class="test-meta">
          <span>📝 ${t.question_count} Soru/Bölüm</span>
          <span>⏱️ ${t.duration_minutes} dk</span>
          <span>📊 ${featured ? "IQ + Belge" : escapeHtml(t.metric_name)}</span>
          <span>✅ ${t.completed_count || 0} kez yapıldı</span>
        </div>
        <button class="btn ${featured ? "btn-primary btn-lg" : "btn-outline"} btn-full" style="margin-top:12px;">Seç ve Başla →</button>
      </div>
    `;
    card.querySelector("button").addEventListener("click", () => openBriefing(t));
    return card;
  };

  if (mainTests.length) {
    const sec1 = document.createElement("div");
    sec1.className = "tests-section-label";
    sec1.innerHTML = `<strong>1. Genel IQ Ölçümü</strong> — 4 temel zihinsel alanı birlikte ölçer`;
    grid.appendChild(sec1);
    mainTests.forEach((t) => grid.appendChild(buildCard(t, true)));
  }

  if (subTests.length) {
    const sec2 = document.createElement("div");
    sec2.className = "tests-section-label";
    sec2.innerHTML = `<strong>2. Özel Yetenek Testleri (0–100)</strong> — Tek alanda pratik ve değerlendirme`;
    grid.appendChild(sec2);
    subTests.forEach((t) => grid.appendChild(buildCard(t, false)));
  }
}

function openBriefing(testMeta) {
  state.selectedTestMeta = testMeta;
  const isFSIQ = testMeta.is_full_iq;
  $("briefing-badge").textContent = testMeta.badge;
  $("briefing-badge").className = `badge ${isFSIQ ? "" : "open"}`;
  $("briefing-title").textContent = testMeta.title;
  $("briefing-institution").textContent = testMeta.institution;
  $("briefing-what").innerHTML = testMeta.what_it_measures;
  $("briefing-meta").innerHTML = `
    <span class="meta-chip">📝 ${testMeta.question_count} Bölüm</span>
    <span class="meta-chip">⏱️ ${testMeta.duration_minutes} Dakika</span>
    <span class="meta-chip">📊 ${escapeHtml(testMeta.metric_name)}</span>
    <span class="meta-chip">✅ ${testMeta.completed_count || 0} kez yapıldı</span>
  `;
  $("briefing-rules").innerHTML = testMeta.rules.map((r) => `<li>${escapeHtml(r)}</li>`).join("");

  if (isFSIQ) {
    $("briefing-table-title").textContent = "IQ Düzey Tablosu (SD=15)";
    $("briefing-table-sub").textContent = "Ortalama = 100, Standart Sapma = 15 çan eğrisi.";
    $("briefing-col-range").textContent = "IQ";
    $("briefing-iq-table").innerHTML = state.classificationTable.map((row) => `
      <tr>
        <td><span class="iq-dot" style="background:${row.color}"></span><strong>${row.min >= 140 ? "140+" : (row.min <= 69 ? "≤ 69" : `${row.min}–${row.max}`)}</strong></td>
        <td>${escapeHtml(row.label)}</td>
        <td>${escapeHtml(row.percentile)}</td>
        <td class="muted">${escapeHtml(row.rarity)}</td>
      </tr>
    `).join("");
  } else {
    $("briefing-table-title").textContent = `${testMeta.metric_name} Tablosu`;
    $("briefing-table-sub").textContent = "0–100 standart ölçek değerlendirmesi.";
    $("briefing-col-range").textContent = "Puan";
    $("briefing-iq-table").innerHTML = state.cognitiveTable.map((row) => `
      <tr>
        <td><span class="iq-dot" style="background:${row.color}"></span><strong>${row.min}–${row.max}</strong></td>
        <td>${escapeHtml(row.label)}</td>
        <td>${escapeHtml(row.percentile)}</td>
        <td class="muted">${escapeHtml(row.rarity)}</td>
      </tr>
    `).join("");
  }
  showView("view-briefing");
}

// ---------------- ACTIVE QUIZ (SHUFFLED OPTIONS + FOCUS MODE) ----------------
async function startActiveTest() {
  const btn = $("btn-start-test");
  if (btn.disabled || !state.selectedTestMeta) return;
  btn.disabled = true;
  try {
    const res = await fetch(`/api/tests/${state.selectedTestMeta.id}`);
    if (!res.ok) throw new Error("Test yüklenemedi.");
    const rawTest = await res.json();

    // Shuffle options per attempt so no letter (A/B/C/D) is ever biased
    state.optionDisplayMap = {};
    rawTest.questions.forEach((q) => {
      if (q.type === "mcq" && Array.isArray(q.options) && q.options.length > 1) {
        const shuffled = shuffleArray(q.options);
        const map = {};
        q.options = shuffled.map((opt, idx) => {
          const disp = LETTERS[idx] || opt.key;
          map[opt.key] = disp;
          return { ...opt, origKey: opt.key, displayKey: disp };
        });
        state.optionDisplayMap[q.id] = map;
      }
    });

    state.activeTest = rawTest;
    state.currentIndex = 0;
    state.answers = {};
    state.psiInputMode = ("ontouchstart" in window || navigator.maxTouchPoints > 0) ? "touch" : "keyboard";
    state.startedAtMs = Date.now();
    const endTimeMs = state.startedAtMs + state.activeTest.duration_minutes * 60 * 1000;
    state.remainingSeconds = state.activeTest.duration_minutes * 60;

    updateTimerUI();
    clearInterval(state.timerInterval);
    state.timerInterval = setInterval(() => {
      state.remainingSeconds = Math.max(0, Math.ceil((endTimeMs - Date.now()) / 1000));
      updateTimerUI();
      if (state.remainingSeconds <= 0) {
        clearInterval(state.timerInterval);
        state.timerInterval = null;
        submitTest(true);
      }
    }, 500);

    renderQuestion();
    showView("view-quiz");
  } catch (err) {
    alert(err.message || "Test başlatılamadı.");
  } finally {
    btn.disabled = false;
  }
}

function updateTimerUI() {
  const el = $("quiz-timer");
  el.textContent = formatTime(Math.max(0, state.remainingSeconds));
  el.classList.toggle("warn", state.remainingSeconds <= 120);
}

function renderQuestion() {
  clearActiveModule();
  const qs = state.activeTest.questions;
  const q = qs[state.currentIndex];
  $("quiz-progress-text").textContent = `${state.currentIndex + 1} / ${qs.length}`;
  $("quiz-domain-tag").textContent = q.domain;
  $("quiz-progress-bar").style.width = `${((state.currentIndex + 1) / qs.length) * 100}%`;
  $("quiz-prompt").textContent = q.prompt;

  const vis = $("quiz-visual");
  const optsWrap = $("quiz-options");
  vis.innerHTML = "";
  optsWrap.innerHTML = "";

  if (q.type === "digit_span") {
    renderDigitSpanModule(q, vis);
  } else if (q.type === "symbol_coding") {
    renderSymbolCodingModule(q, vis);
  } else {
    vis.innerHTML = renderVisualBlock(q.visual, false);

    const hasVisualOpts = q.options.some((o) => o.cell || o.cube);
    optsWrap.className = "quiz-options" + (hasVisualOpts ? "" : " text-mode");

    q.options.forEach((opt) => {
      const origKey = opt.origKey || opt.key;
      const dispKey = opt.displayKey || opt.key;
      const btn = document.createElement("button");
      const isSel = state.answers[q.id] === origKey;
      btn.className = "opt-btn" + (hasVisualOpts ? " visual-opt" : "") + (isSel ? " selected" : "");
      if (opt.cell) {
        btn.innerHTML = `<span class="opt-key">${dispKey}</span>${renderCellSVG(opt.cell, 76)}`;
      } else if (opt.cube) {
        btn.innerHTML = `<span class="opt-key">${dispKey}</span>${renderCubeSVG(opt.cube, 86)}`;
      } else {
        btn.innerHTML = `<span class="opt-key">${dispKey}</span><span>${escapeHtml(opt.text)}</span>`;
      }
      btn.addEventListener("click", () => {
        state.answers[q.id] = origKey;
        renderQuestion();
      });
      optsWrap.appendChild(btn);
    });
  }

  const dots = $("quiz-dots");
  dots.innerHTML = "";
  qs.forEach((item, idx) => {
    const dot = document.createElement("div");
    dot.className = "q-dot" + (idx === state.currentIndex ? " current" : "") + (state.answers[item.id] ? " answered" : "");
    dot.title = `Soru ${idx + 1}`;
    dot.addEventListener("click", () => { state.currentIndex = idx; renderQuestion(); });
    dots.appendChild(dot);
  });

  $("btn-prev-q").style.visibility = state.currentIndex === 0 ? "hidden" : "visible";
  const isLast = state.currentIndex === qs.length - 1;
  $("btn-next-q").classList.toggle("hidden", isLast);
  $("btn-finish-q").classList.toggle("hidden", !isLast);
}

function renderDigitSpanModule(q, container) {
  const existing = state.answers[q.id];
  if (existing && existing.done) {
    container.innerHTML = `<div class="interactive-box">
      <h3 style="color:var(--success);">✓ Hafıza Bölümü Tamamlandı</h3>
      <p class="muted small" style="margin-top:6px;">Yanıtlarınız kaydedildi. Sonraki bölüme geçebilirsiniz.</p>
    </div>`;
    return;
  }

  let trialIdx = existing && typeof existing.trialIdx === "number" ? existing.trialIdx : 0;
  let passed = existing && typeof existing.passed === "number" ? existing.passed : 0;
  const box = document.createElement("div");
  box.className = "interactive-box";
  container.appendChild(box);

  const saveProgress = (done) => {
    state.answers[q.id] = { trialIdx, passed, total: q.trials.length, done };
  };

  function showStartTrial() {
    if (trialIdx >= q.trials.length) {
      saveProgress(true);
      renderQuestion();
      return;
    }
    const tr = q.trials[trialIdx];
    box.innerHTML = `
      <div class="pill-tag">${escapeHtml(tr.label)}</div>
      <div class="digit-flash" id="ds-flash">Hazır</div>
      <button class="btn btn-primary" id="ds-start-btn">Sayıları Göster</button>
    `;
    box.querySelector("#ds-start-btn").addEventListener("click", () => runFlash(tr));
  }

  function runFlash(tr) {
    box.innerHTML = `
      <div class="pill-tag">${escapeHtml(tr.label)}</div>
      <div class="digit-flash" id="ds-flash">•</div>
      <div class="muted small">Dikkatle izleyin...</div>
    `;
    const flashEl = box.querySelector("#ds-flash");
    const digits = tr.digits.split("");
    let i = 0;
    let clearDigitTimer = null;
    const iv = setInterval(() => {
      if (i < digits.length) {
        flashEl.textContent = digits[i];
        clearDigitTimer = setTimeout(() => { if (flashEl) flashEl.textContent = ""; }, 700);
        i++;
      } else {
        clearInterval(iv);
        activeModuleCleanup = null;
        askInput(tr);
      }
    }, 950);
    activeModuleCleanup = () => {
      clearInterval(iv);
      if (clearDigitTimer) clearTimeout(clearDigitTimer);
    };
  }

  function askInput(tr) {
    const dirText = tr.mode === "backward" ? "TERSTEN (sondan başa)" : "DÜZDEN (sırasıyla)";
    box.innerHTML = `
      <div class="pill-tag">${escapeHtml(tr.label)}</div>
      <p style="margin:12px 0 8px; font-size:14px;">Rakamları <strong>${dirText}</strong> yazın:</p>
      <input type="text" id="ds-input" inputmode="numeric" autocomplete="off" style="max-width:220px; text-align:center; font-size:22px; letter-spacing:4px; margin:0 auto 12px; display:block;" />
      <button class="btn btn-primary" id="ds-submit">Onayla</button>
    `;
    const inp = box.querySelector("#ds-input");
    inp.focus();
    const check = () => {
      const val = inp.value.replace(/\D/g, "");
      if (!val) return;
      const expected = tr.mode === "backward" ? tr.digits.split("").reverse().join("") : tr.digits;
      if (val === expected) passed++;
      trialIdx++;
      saveProgress(trialIdx >= q.trials.length);
      showStartTrial();
    };
    box.querySelector("#ds-submit").addEventListener("click", check);
    inp.addEventListener("keydown", (e) => { if (e.key === "Enter") check(); });
  }

  showStartTrial();
}

function renderSymbolCodingModule(q, container) {
  const existing = state.answers[q.id];
  if (existing && existing.done) {
    container.innerHTML = `<div class="interactive-box">
      <h3 style="color:var(--success);">✓ İşlem Hızı Bölümü Tamamlandı</h3>
      <p class="muted small" style="margin-top:6px;">Tüm yanıtlarınız kaydedildi. "Bitir ✓" butonuna basarak sonucunuzu görebilirsiniz.</p>
    </div>`;
    return;
  }

  const box = document.createElement("div");
  box.className = "interactive-box";
  container.appendChild(box);

  const keyHtml = q.key_map.map((k) => `
    <div class="coding-key-item">
      <div class="coding-key-sym">${k.symbol}</div>
      <div class="coding-key-dig">${k.digit}</div>
    </div>
  `).join("");

  box.innerHTML = `
    <div class="coding-key-bar">${keyHtml}</div>
    <p class="muted small" style="margin-bottom:14px;">60 saniye boyunca çıkan sembolün karşılık geldiği rakama hızla basın.</p>
    <button class="btn btn-primary btn-lg" id="psi-start-btn">60 Saniyeyi Başlat</button>
  `;

  box.querySelector("#psi-start-btn").addEventListener("click", () => {
    const durationSec = q.duration_sec || 60;
    const endTimeMs = Date.now() + durationSec * 1000;
    let secLeft = durationSec;
    let correct = 0;
    let wrong = 0;
    let keyHits = 0;
    let tapHits = 0;
    const validDigits = new Set(q.key_map.map((k) => k.digit));
    let currentTarget = q.key_map[Math.floor(Math.random() * q.key_map.length)];

    box.innerHTML = `
      <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:13px;">
        <span>Kalan: <strong id="psi-sec" style="color:var(--primary);">${secLeft}s</strong></span>
        <span>İşlenen: <strong id="psi-total">0</strong></span>
      </div>
      <div class="coding-key-bar">${keyHtml}</div>
      <div class="coding-target" id="psi-target">${currentTarget.symbol}</div>
      <div class="coding-pad">
        ${q.key_map.map((k) => `<button type="button" class="coding-btn" data-d="${k.digit}">${k.digit}</button>`).join("")}
      </div>
    `;

    const nextSym = () => {
      const pool = q.key_map.filter((k) => k.digit !== currentTarget.digit);
      currentTarget = pool[Math.floor(Math.random() * pool.length)];
      const tEl = box.querySelector("#psi-target");
      if (tEl) tEl.textContent = currentTarget.symbol;
    };

    const handlePick = (digit, source) => {
      if (secLeft <= 0) return;
      if (source === "keyboard") keyHits++; else tapHits++;
      state.psiInputMode = keyHits >= tapHits ? "keyboard" : "touch";
      if (digit === currentTarget.digit) correct++; else wrong++;
      const totEl = box.querySelector("#psi-total");
      if (totEl) totEl.textContent = correct + wrong;
      state.answers[q.id] = { correct, wrong, done: false, input_mode: state.psiInputMode };
      nextSym();
    };

    box.querySelectorAll(".coding-btn").forEach((b) => {
      b.addEventListener("click", () => { b.blur(); handlePick(b.dataset.d, "touch"); });
    });

    const onKey = (e) => {
      if (e.repeat) return;
      if (validDigits.has(e.key)) handlePick(e.key, "keyboard");
    };
    window.addEventListener("keydown", onKey);

    const iv = setInterval(() => {
      secLeft = Math.max(0, Math.ceil((endTimeMs - Date.now()) / 1000));
      const secEl = box.querySelector("#psi-sec");
      if (secEl) secEl.textContent = `${secLeft}s`;
      if (secLeft <= 0) {
        clearInterval(iv);
        window.removeEventListener("keydown", onKey);
        activeModuleCleanup = null;
        state.answers[q.id] = { correct, wrong, done: true, input_mode: state.psiInputMode };
        renderQuestion();
      }
    }, 250);
    activeModuleCleanup = () => {
      clearInterval(iv);
      window.removeEventListener("keydown", onKey);
      if (correct > 0 || wrong > 0) {
        state.answers[q.id] = { correct, wrong, done: true, input_mode: state.psiInputMode };
      }
    };
  });
}

async function submitTest(autoExpired = false) {
  if (isSubmittingTest || !state.user || !state.activeTest) return;
  if (!autoExpired) {
    const missingCount = state.activeTest.questions.filter((q) => {
      const a = state.answers[q.id];
      if (q.type === "digit_span" || q.type === "symbol_coding") return !(a && a.done);
      return !a;
    }).length;
    if (missingCount > 0) {
      const ok = confirm(`Henüz tamamlanmamış ${missingCount} soru/bölüm var. Yine de testi bitirip hesaplamak istiyor musunuz?`);
      if (!ok) return;
    }
  }
  isSubmittingTest = true;
  clearActiveModule();
  const durationSeconds = Math.max(1, Math.round((Date.now() - state.startedAtMs) / 1000));
  const finishBtn = $("btn-finish-q");
  const prevLabel = finishBtn ? finishBtn.textContent : "Bitir ✓";
  if (finishBtn) {
    finishBtn.disabled = true;
    finishBtn.textContent = "Kaydediliyor...";
  }

  const payload = JSON.stringify({
    test_id: state.activeTest.id,
    answers: state.answers,
    duration_seconds: durationSeconds,
    psi_input_mode: state.psiInputMode,
  });

  try {
    let lastErrorMsg = "Sunucuya bağlanılamadı. Lütfen tekrar deneyin.";
    for (let attempt = 0; attempt < 3; attempt++) {
      try {
        const res = await fetch("/api/submit", {
          method: "POST",
          headers: authHeaders({ "Content-Type": "application/json" }),
          body: payload,
        });
        let data = {};
        try { data = await res.json(); } catch (_) {}

        if (res.ok) {
          clearInterval(state.timerInterval);
          state.timerInterval = null;
          state.lastAttemptId = data.attempt_id;
          state.lastResultData = data;
          const finishedMeta = state.tests.find((t) => t.id === state.activeTest.id);
          if (finishedMeta) {
            finishedMeta.completed_count = (finishedMeta.completed_count || 0) + 1;
            renderTestsGrid();
          }
          state.reviewFilter = "all";
          document.querySelectorAll(".review-filters .filter-chip").forEach((b) => b.classList.toggle("active", b.dataset.filter === "all"));
          renderResult(data);
          showView("view-result");
          return;
        }
        if (res.status === 401) {
          alert("Oturumunuzun süresi dolmuş. Lütfen tekrar giriş yapın.");
          logoutUser();
          return;
        }
        lastErrorMsg = data.error || "Sonuç kaydedilirken bir hata oluştu.";
        if (attempt < 2 && (res.status === 502 || res.status === 503 || res.status === 504)) {
          await new Promise((r) => setTimeout(r, 1400 * (attempt + 1)));
          continue;
        }
        break;
      } catch (_) {
        if (attempt < 2) {
          await new Promise((r) => setTimeout(r, 1400 * (attempt + 1)));
          continue;
        }
      }
    }
    alert(lastErrorMsg);
  } finally {
    isSubmittingTest = false;
    if (finishBtn) {
      finishBtn.disabled = false;
      finishBtn.textContent = prevLabel;
    }
  }
}

// ---------------- RESULT, REVIEW & CERTIFICATE ----------------
function renderResult(data) {
  const r = data.result;
  const rk = data.rankings;

  const warnBox = $("res-validity-warn");
  if (r.validity_warning) {
    warnBox.textContent = "⚠️ " + r.validity_warning;
    warnBox.classList.remove("hidden");
  } else {
    warnBox.classList.add("hidden");
  }

  $("res-score-tag").textContent = r.score_label.toUpperCase();
  $("res-test-name").textContent = data.test_name;
  $("res-iq").textContent = r.is_full_iq ? r.primary_score : `${r.primary_score}/100`;

  const ciEl = $("res-ci");
  if (r.is_full_iq && r.ci_low && r.ci_high) {
    ciEl.textContent = `Güven Aralığı: ${r.ci_low} – ${r.ci_high} (±${r.ci_margin} puan)`;
    ciEl.classList.remove("hidden");
  } else {
    ciEl.classList.add("hidden");
  }

  $("res-class").textContent = r.classification;
  $("res-class").style.color = r.classification_color;
  const normNote = r.norm_info ? `<br/><span class="muted">${escapeHtml(r.norm_info)}</span>` : "";
  $("res-what-info").innerHTML = `${data.what_it_measures || ""}${normNote}`;

  const idxWrap = $("res-indices");
  if (r.is_full_iq && r.index_scores) {
    idxWrap.classList.remove("hidden");
    idxWrap.innerHTML = Object.entries(r.index_scores).map(([name, val]) => `
      <div class="index-chip"><span>${escapeHtml(name)}</span><strong>${val}</strong></div>
    `).join("");
    $("res-bell-curve").innerHTML = renderBellCurveSVG(r.primary_score);
  } else {
    idxWrap.classList.add("hidden");
    $("res-bell-curve").innerHTML = "";
  }

  $("res-percentile").textContent = `%${r.percentile}`;
  $("res-raw").textContent = `${r.raw_score} / ${r.total_questions}`;
  $("res-duration").textContent = formatTime(r.duration_seconds);

  $("res-world-rank").textContent = `#${rk.world_rank}`;
  $("res-world-total").textContent = `${rk.world_total} katılımcı`;
  $("res-city-label").textContent = `📍 ${rk.city.toLocaleUpperCase("tr")}`;
  $("res-city-rank").textContent = `#${rk.city_rank}`;
  $("res-city-total").textContent = `${rk.city_total} katılımcı`;

  const domWrap = $("res-domains");
  domWrap.innerHTML = "";
  Object.entries(r.domain_breakdown).forEach(([dom, st]) => {
    const pct = st.total > 0 ? Math.round((st.correct / st.total) * 100) : 0;
    domWrap.innerHTML += `
      <div class="domain-row">
        <div class="domain-head"><span>${escapeHtml(dom)}</span><strong>${st.correct}/${st.total} (%${pct})</strong></div>
        <div class="domain-bar-bg"><div class="domain-bar-fill" style="width:${pct}%"></div></div>
      </div>
    `;
  });

  renderReviewList(data.review || []);
}

function renderOptionPreview(opt, dispLetter) {
  if (!opt) return `<span class="muted">Boş bırakıldı</span>`;
  if (opt.cell) {
    return `<div style="display:flex; align-items:center; gap:8px;"><strong>${dispLetter})</strong>${renderCellSVG(opt.cell, 54)}</div>`;
  }
  if (opt.cube) {
    return `<div style="display:flex; align-items:center; gap:8px;"><strong>${dispLetter})</strong>${renderCubeSVG(opt.cube, 64)}</div>`;
  }
  return `<span><strong>${dispLetter})</strong> ${escapeHtml(opt.text)}</span>`;
}

function renderReviewList(reviewItems) {
  const wrap = $("res-review-list");
  const filter = state.reviewFilter;
  const filtered = reviewItems.filter((it) => {
    if (filter === "wrong") return !it.is_correct;
    if (filter === "correct") return it.is_correct;
    return true;
  });

  if (!filtered.length) {
    wrap.innerHTML = `<div class="muted small" style="text-align:center; padding:18px;">Bu filtrede gösterilecek soru yok.</div>`;
    return;
  }

  wrap.innerHTML = filtered.map((it) => {
    const okCls = it.is_correct ? "ok" : "bad";
    const statusText = it.is_correct ? "✓ Doğru" : (it.type === "mcq" && !it.user_answer ? "— Boş" : "✗ Yanlış");

    if (it.type !== "mcq") {
      return `
        <div class="review-item ${okCls}">
          <div class="review-item-head">
            <strong>Bölüm ${it.index} · ${escapeHtml(it.domain)}</strong>
            <span class="review-status ${okCls}">${statusText}</span>
          </div>
          <div class="review-exp">${escapeHtml(it.explanation)}</div>
        </div>
      `;
    }

    const dispMap = state.optionDisplayMap[it.id] || {};
    const userOpt = it.options.find((o) => o.key === it.user_answer) || null;
    const corrOpt = it.options.find((o) => o.key === it.correct_answer) || null;
    const userDisp = it.user_answer ? (dispMap[it.user_answer] || it.user_answer) : "";
    const corrDisp = dispMap[it.correct_answer] || it.correct_answer;
    const visHtml = renderVisualBlock(it.visual, true);

    return `
      <div class="review-item ${okCls}">
        <div class="review-item-head">
          <strong>Soru ${it.index} · ${escapeHtml(it.domain)}</strong>
          <span class="review-status ${okCls}">${statusText}</span>
        </div>
        <div class="review-prompt">${escapeHtml(it.prompt)}</div>
        ${visHtml ? `<div class="quiz-visual" style="margin:8px 0;">${visHtml}</div>` : ""}
        <div class="review-compare">
          <div class="review-pick ${it.is_correct ? "right" : "wrong"}">
            <span class="review-pick-lbl">Senin Cevabın</span>
            ${renderOptionPreview(userOpt, userDisp)}
          </div>
          <div class="review-pick right">
            <span class="review-pick-lbl">Doğru Cevap</span>
            ${renderOptionPreview(corrOpt, corrDisp)}
          </div>
        </div>
        ${it.explanation ? `<div class="review-exp"><strong>Çözüm:</strong> ${escapeHtml(it.explanation)}</div>` : ""}
      </div>
    `;
  }).join("");
}

// ---------------- DOWNLOADABLE RESULT CERTIFICATE (PNG + PRINT PDF) ----------------
function downloadCertificatePNG() {
  const d = state.lastResultData;
  if (!d) return;
  const r = d.result;
  const u = d.user;
  const rk = d.rankings;

  const W = 1200, H = 1600;
  const canvas = document.createElement("canvas");
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext("2d");

  // Background
  const bgGrad = ctx.createLinearGradient(0, 0, W, H);
  bgGrad.addColorStop(0, "#0b1120");
  bgGrad.addColorStop(1, "#111b33");
  ctx.fillStyle = bgGrad;
  ctx.fillRect(0, 0, W, H);

  // Subtle decorative border
  ctx.strokeStyle = "#38bdf8";
  ctx.lineWidth = 4;
  ctx.strokeRect(36, 36, W - 72, H - 72);
  ctx.strokeStyle = "rgba(168, 85, 247, 0.45)";
  ctx.lineWidth = 1.5;
  ctx.strokeRect(50, 50, W - 100, H - 100);

  // Header brand
  ctx.fillStyle = "#38bdf8";
  ctx.font = "bold 46px 'Segoe UI', Arial, sans-serif";
  ctx.fillText("Ψ  PsyMetrics", 90, 130);

  ctx.fillStyle = "#94a3b8";
  ctx.font = "600 20px 'Segoe UI', Arial, sans-serif";
  ctx.fillText("PSİKOMETRİK DEĞERLENDİRME SONUÇ BELGESİ", 90, 166);

  const dateStr = new Date(d.completed_at || Date.now()).toLocaleDateString("tr-TR", {
    day: "2-digit", month: "long", year: "numeric"
  });
  ctx.textAlign = "right";
  ctx.fillStyle = "#cbd5e1";
  ctx.font = "600 20px 'Segoe UI', Arial, sans-serif";
  ctx.fillText(`Belge No: ${d.certificate_id || "PM-0000"}`, W - 90, 126);
  ctx.fillStyle = "#94a3b8";
  ctx.font = "18px 'Segoe UI', Arial, sans-serif";
  ctx.fillText(`Tarih: ${dateStr}`, W - 90, 160);
  ctx.textAlign = "left";

  // Divider
  ctx.strokeStyle = "rgba(148,163,184,0.25)";
  ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(90, 195); ctx.lineTo(W - 90, 195); ctx.stroke();

  // Participant info box
  ctx.fillStyle = "rgba(24, 34, 53, 0.9)";
  ctx.fillRect(90, 225, W - 180, 120);
  ctx.strokeStyle = "rgba(56, 189, 248, 0.35)";
  ctx.strokeRect(90, 225, W - 180, 120);

  ctx.fillStyle = "#94a3b8";
  ctx.font = "600 17px 'Segoe UI', Arial, sans-serif";
  ctx.fillText("KATILIMCI", 122, 264);
  ctx.fillText("ŞEHİR / YAŞ GRUBU", 560, 264);
  ctx.fillText("UYGULANAN TEST", 122, 326);

  ctx.fillStyle = "#f8fafc";
  ctx.font = "bold 28px 'Segoe UI', Arial, sans-serif";
  ctx.fillText(u.username, 122, 298, 410);
  ctx.font = "600 24px 'Segoe UI', Arial, sans-serif";
  ctx.fillText(`${u.city}  ·  ${u.age_group} Yaş`, 560, 298);
  ctx.fillStyle = "#38bdf8";
  ctx.font = "600 21px 'Segoe UI', Arial, sans-serif";
  ctx.fillText(d.test_name, 310, 326, 780);

  // Main Score Card
  ctx.fillStyle = "rgba(15, 23, 42, 0.95)";
  ctx.fillRect(90, 375, W - 180, 320);
  ctx.strokeStyle = "rgba(168, 85, 247, 0.5)";
  ctx.lineWidth = 2;
  ctx.strokeRect(90, 375, W - 180, 320);

  ctx.textAlign = "center";
  ctx.fillStyle = "#94a3b8";
  ctx.font = "700 20px 'Segoe UI', Arial, sans-serif";
  ctx.fillText(r.score_label.toUpperCase(), W / 2, 425);

  const scoreText = r.is_full_iq ? String(r.primary_score) : `${r.primary_score} / 100`;
  const scGrad = ctx.createLinearGradient(W / 2 - 140, 0, W / 2 + 140, 0);
  scGrad.addColorStop(0, "#38bdf8");
  scGrad.addColorStop(1, "#a855f7");
  ctx.fillStyle = scGrad;
  ctx.font = "800 124px 'Segoe UI', Arial, sans-serif";
  ctx.fillText(scoreText, W / 2, 558);

  ctx.fillStyle = r.classification_color || "#10b981";
  ctx.font = "bold 32px 'Segoe UI', Arial, sans-serif";
  ctx.fillText(r.classification, W / 2, 612);

  ctx.fillStyle = "#cbd5e1";
  ctx.font = "600 22px 'Segoe UI', Arial, sans-serif";
  const subLine = (r.is_full_iq && r.ci_low && r.ci_high)
    ? `Güven Aralığı: ${r.ci_low} – ${r.ci_high}   ·   Yüzdelik Dilim: %${r.percentile}   ·   Nadirlik: ${r.rarity}`
    : `Yüzdelik Dilim: %${r.percentile}   ·   Doğru: ${r.raw_score}/${r.total_questions}   ·   Süre: ${formatTime(r.duration_seconds)}`;
  ctx.fillText(subLine, W / 2, 658);
  ctx.textAlign = "left";

  // Draw Bell Curve (if full IQ) or Domain Bars
  let nextY = 735;
  if (r.is_full_iq) {
    // Bell Curve Box
    ctx.fillStyle = "rgba(24, 34, 53, 0.7)";
    ctx.fillRect(90, nextY, W - 180, 210);
    const bx = 140, bw = W - 280, by = nextY + 165, bh = 120;
    ctx.beginPath();
    ctx.moveTo(bx, by);
    for (let v = 55; v <= 145; v += 1) {
      const px = bx + ((v - 55) / 90) * bw;
      const z = (v - 100) / 15;
      const py = by - Math.exp(-0.5 * z * z) * bh;
      ctx.lineTo(px, py);
    }
    ctx.lineTo(bx + bw, by);
    ctx.closePath();
    ctx.fillStyle = "rgba(56, 189, 248, 0.22)";
    ctx.fill();
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 3;
    ctx.stroke();

    // User pin
    const clamped = Math.max(55, Math.min(145, r.primary_score));
    const ux = bx + ((clamped - 55) / 90) * bw;
    const uz = (clamped - 100) / 15;
    const uy = by - Math.exp(-0.5 * uz * uz) * bh;
    ctx.strokeStyle = "#a855f7";
    ctx.lineWidth = 3;
    ctx.setLineDash([6, 5]);
    ctx.beginPath(); ctx.moveTo(ux, uy); ctx.lineTo(ux, by); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "#a855f7";
    ctx.beginPath(); ctx.arc(ux, uy, 8, 0, Math.PI * 2); ctx.fill();

    ctx.fillStyle = "#94a3b8";
    ctx.font = "600 18px 'Segoe UI', Arial, sans-serif";
    ctx.textAlign = "center";
    [70, 85, 100, 115, 130, 145].forEach((t) => {
      ctx.fillText(String(t), bx + ((t - 55) / 90) * bw, by + 26);
    });
    ctx.textAlign = "left";
    nextY += 240;

    // 4 Sub-Index Bars
    ctx.fillStyle = "#f8fafc";
    ctx.font = "bold 24px 'Segoe UI', Arial, sans-serif";
    ctx.fillText("4 Alt-İndeks Dağılımı (Ortalama = 100)", 90, nextY);
    nextY += 22;

    Object.entries(r.index_scores || {}).forEach(([name, val]) => {
      ctx.fillStyle = "rgba(24, 34, 53, 0.85)";
      ctx.fillRect(90, nextY, W - 180, 56);
      ctx.fillStyle = "#e2e8f0";
      ctx.font = "600 20px 'Segoe UI', Arial, sans-serif";
      ctx.fillText(name, 114, nextY + 35);
      // Bar
      const barX = 480, barW = 470, barH = 16, barY = nextY + 20;
      ctx.fillStyle = "rgba(148,163,184,0.18)";
      ctx.fillRect(barX, barY, barW, barH);
      const ratio = Math.max(0.05, Math.min(1, (val - 55) / 90));
      ctx.fillStyle = "#38bdf8";
      ctx.fillRect(barX, barY, barW * ratio, barH);
      ctx.fillStyle = "#38bdf8";
      ctx.font = "bold 24px 'Segoe UI', Arial, sans-serif";
      ctx.textAlign = "right";
      ctx.fillText(String(val), W - 114, nextY + 36);
      ctx.textAlign = "left";
      nextY += 68;
    });
  } else {
    ctx.fillStyle = "#f8fafc";
    ctx.font = "bold 24px 'Segoe UI', Arial, sans-serif";
    ctx.fillText("Alan Bazlı Performans", 90, nextY);
    nextY += 24;
    Object.entries(r.domain_breakdown || {}).forEach(([dom, st]) => {
      const pct = st.total > 0 ? Math.round((st.correct / st.total) * 100) : 0;
      ctx.fillStyle = "rgba(24, 34, 53, 0.85)";
      ctx.fillRect(90, nextY, W - 180, 60);
      ctx.fillStyle = "#e2e8f0";
      ctx.font = "600 20px 'Segoe UI', Arial, sans-serif";
      ctx.fillText(dom, 114, nextY + 37);
      const barX = 480, barW = 450, barH = 16, barY = nextY + 22;
      ctx.fillStyle = "rgba(148,163,184,0.18)";
      ctx.fillRect(barX, barY, barW, barH);
      ctx.fillStyle = "#10b981";
      ctx.fillRect(barX, barY, barW * (pct / 100), barH);
      ctx.fillStyle = "#f8fafc";
      ctx.font = "bold 21px 'Segoe UI', Arial, sans-serif";
      ctx.textAlign = "right";
      ctx.fillText(`${st.correct}/${st.total} (%${pct})`, W - 114, nextY + 37);
      ctx.textAlign = "left";
      nextY += 74;
    });
  }

  // Rankings & Stats Footer Row
  const statY = Math.max(nextY + 24, 1300);
  const cards = [
    { lbl: "DÜNYA SIRASI", val: `#${rk.world_rank} / ${rk.world_total}` },
    { lbl: `${rk.city.toLocaleUpperCase("tr")} SIRASI`, val: `#${rk.city_rank} / ${rk.city_total}` },
    { lbl: "DOĞRU / SÜRE", val: `${r.raw_score}/${r.total_questions} · ${formatTime(r.duration_seconds)}` },
  ];
  const cw = (W - 180 - 32) / 3;
  cards.forEach((c, i) => {
    const cx = 90 + i * (cw + 16);
    ctx.fillStyle = "rgba(24, 34, 53, 0.9)";
    ctx.fillRect(cx, statY, cw, 110);
    ctx.strokeStyle = "rgba(148,163,184,0.22)";
    ctx.strokeRect(cx, statY, cw, 110);
    ctx.textAlign = "center";
    ctx.fillStyle = "#94a3b8";
    ctx.font = "700 16px 'Segoe UI', Arial, sans-serif";
    ctx.fillText(c.lbl, cx + cw / 2, statY + 38);
    ctx.fillStyle = "#38bdf8";
    ctx.font = "bold 28px 'Segoe UI', Arial, sans-serif";
    ctx.fillText(c.val, cx + cw / 2, statY + 82);
  });
  ctx.textAlign = "left";

  // Disclaimer
  ctx.fillStyle = "#64748b";
  ctx.font = "16px 'Segoe UI', Arial, sans-serif";
  ctx.fillText(
    "Not: Bu belge çevrimiçi 3PL-IRT psikometrik değerlendirme sonucudur; klinik veya tıbbi tanı yerine geçmez.",
    90,
    H - 72
  );

  // Trigger download
  const safeUser = (u.username || "katilimci").replace(/[^a-zA-Z0-9_-]/g, "_");
  const link = document.createElement("a");
  link.download = `PsyMetrics_Sonuc_Belgesi_${safeUser}.png`;
  link.href = canvas.toDataURL("image/png");
  link.click();
}

function printCertificatePDF() {
  const d = state.lastResultData;
  if (!d) return;
  const r = d.result;
  const u = d.user;
  const rk = d.rankings;
  const dateStr = new Date(d.completed_at || Date.now()).toLocaleDateString("tr-TR", {
    day: "2-digit", month: "long", year: "numeric"
  });
  const indicesHtml = r.is_full_iq && r.index_scores
    ? Object.entries(r.index_scores).map(([k, v]) => `<div class="pcert-cell"><strong>${escapeHtml(k)}:</strong> ${v}</div>`).join("")
    : Object.entries(r.domain_breakdown).map(([k, st]) => `<div class="pcert-cell"><strong>${escapeHtml(k)}:</strong> ${st.correct}/${st.total}</div>`).join("");

  $("print-certificate").innerHTML = `
    <div class="pcert-frame">
      <div class="pcert-head">
        <div>
          <div class="pcert-title">Ψ PsyMetrics — Sonuç Belgesi</div>
          <div class="pcert-sub">${escapeHtml(d.test_name)}</div>
        </div>
        <div style="text-align:right; font-size:12px;">
          <div><strong>Belge No:</strong> ${escapeHtml(d.certificate_id || "")}</div>
          <div><strong>Tarih:</strong> ${escapeHtml(dateStr)}</div>
        </div>
      </div>

      <div class="pcert-grid">
        <div class="pcert-cell"><strong>Katılımcı:</strong> ${escapeHtml(u.username)}</div>
        <div class="pcert-cell"><strong>Şehir / Yaş Grubu:</strong> ${escapeHtml(u.city)} · ${escapeHtml(u.age_group)}</div>
        <div class="pcert-cell"><strong>Dünya Sıralaması:</strong> #${rk.world_rank} / ${rk.world_total}</div>
        <div class="pcert-cell"><strong>${escapeHtml(rk.city)} Sıralaması:</strong> #${rk.city_rank} / ${rk.city_total}</div>
      </div>

      <div class="pcert-score-box">
        <div style="font-size:13px; color:#475569; font-weight:700;">${escapeHtml(r.score_label.toUpperCase())}</div>
        <div class="pcert-score">${r.is_full_iq ? r.primary_score : `${r.primary_score}/100`}</div>
        <div style="font-size:18px; font-weight:700; margin-top:6px;">${escapeHtml(r.classification)}</div>
        <div style="font-size:13px; color:#475569; margin-top:6px;">
          ${r.is_full_iq && r.ci_low ? `Güven Aralığı: ${r.ci_low} – ${r.ci_high} · ` : ""}
          Yüzdelik Dilim: %${r.percentile} · Doğru: ${r.raw_score}/${r.total_questions} · Süre: ${formatTime(r.duration_seconds)}
        </div>
      </div>

      <div style="font-weight:700; margin-top:16px; margin-bottom:6px;">Alt Alan / İndeks Detayları</div>
      <div class="pcert-grid">${indicesHtml}</div>

      <div class="pcert-foot">
        Bu belge PsyMetrics çevrimiçi psikometrik değerlendirme platformu tarafından otomatik oluşturulmuştur. Klinik veya tıbbi tanı yerine geçmez.
      </div>
    </div>
  `;
  window.print();
}

// ---------------- LEADERBOARD ----------------
async function openLeaderboard(defaultTestId = "all", defaultScope = "world") {
  const cur = getCurrentVisibleViewId();
  if (cur !== "view-leaderboard" && cur !== "view-exam-calc") state.lastViewBeforeBoard = cur;
  $("filter-test").value = defaultTestId;
  $("filter-scope").value = defaultScope;
  $("filter-city-wrap").classList.toggle("hidden", defaultScope !== "city");
  showView("view-leaderboard");
  await loadLeaderboard();
}

async function loadLeaderboard() {
  const reqId = ++boardReqSeq;
  const testId = $("filter-test").value;
  const scope = $("filter-scope").value;
  const citySel = $("filter-city");
  let city = scope === "city" ? (citySel.value || (state.user && state.user.city) || CITIES[0]) : "";

  const colEl = $("board-score-col");
  if (colEl) colEl.textContent = testId === "fsiq-4" ? "IQ" : (testId === "all" ? "Yüzdelik · Skor" : "Skor");

  let data;
  try {
    const res = await fetch(`/api/leaderboard?test_id=${encodeURIComponent(testId)}&city=${encodeURIComponent(city)}`);
    if (!res.ok) return;
    data = await res.json();
    if (reqId !== boardReqSeq) return;
  } catch (_) {
    return;
  }

  const prevCity = city || citySel.value || (state.user ? state.user.city : "");
  const cityMap = new Map();
  [...CITIES, ...(state.user && state.user.city ? [state.user.city] : []), ...(data.cities || [])].forEach((c) => {
    const k = String(c).trim().toLocaleLowerCase("tr");
    if (k && !cityMap.has(k)) cityMap.set(k, String(c).trim());
  });
  const mergedCities = Array.from(cityMap.values());
  citySel.innerHTML = "";
  mergedCities.forEach((c) => {
    const opt = document.createElement("option");
    opt.value = c;
    opt.textContent = c;
    citySel.appendChild(opt);
  });
  const matchKey = prevCity ? prevCity.trim().toLocaleLowerCase("tr") : "";
  if (matchKey && cityMap.has(matchKey)) citySel.value = cityMap.get(matchKey);
  else if (mergedCities.length) citySel.value = mergedCities[0];

  $("board-total-count").textContent = `${data.total_participants} katılımcı`;

  const tbody = $("board-tbody");
  if (!data.entries.length) {
    tbody.innerHTML = `<tr><td colspan="8" class="muted" style="text-align:center; padding:24px;">Henüz tamamlanmış sonuç yok.</td></tr>`;
    return;
  }

  tbody.innerHTML = data.entries.map((row, idx) => {
    const isMe = state.lastAttemptId && row.attempt_id === state.lastAttemptId;
    const displayTest = row.test_id === "fsiq-4" ? "CCI-4" : row.test_id.toUpperCase();
    const rawScoreLabel = row.test_id === "fsiq-4" ? `${row.iq_score}` : `${row.iq_score}/100`;
    const displayScore = testId === "all" ? `%${row.percentile} · ${rawScoreLabel}` : rawScoreLabel;
    return `
      <tr class="${isMe ? "highlight-row" : ""}">
        <td><strong>#${idx + 1}</strong></td>
        <td><strong>${escapeHtml(row.username)}</strong>${isMe ? ' <span class="pill-tag">SİZ</span>' : ""}</td>
        <td>${escapeHtml(row.city)}</td>
        <td class="muted">${escapeHtml(displayTest)}</td>
        <td><strong style="color:var(--primary);">${displayScore}</strong></td>
        <td>${escapeHtml(row.classification)}</td>
        <td>${row.raw_score}/${row.total_questions}</td>
        <td class="muted">${formatTime(row.duration_seconds)}</td>
      </tr>
    `;
  }).join("");
}

// ---------------- COMPOSITE IQ PANEL ----------------
function invNormalCDF(p) {
  const pp = Math.max(1e-5, Math.min(1 - 1e-5, p));
  const a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00];
  const b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01];
  const c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00];
  const d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00];
  const pLow = 0.02425, pHigh = 1 - pLow;
  let q, r;
  if (pp < pLow) {
    q = Math.sqrt(-2 * Math.log(pp));
    return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1);
  }
  if (pp <= pHigh) {
    q = pp - 0.5; r = q * q;
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1);
  }
  q = Math.sqrt(-2 * Math.log(1 - pp));
  return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1);
}

function calculateExamIQ() {
  const errBox = $("exam-error");
  errBox.classList.add("hidden");
  const defs = [
    { id: "exam-cci",  name: "CCI-4 (4 Alan)", min: 60, max: 145, r: 0.88, toIQ: (v) => v },
    { id: "exam-gf24", name: "Venox Gf-24",    min: 0,  max: 100, r: 0.80, toIQ: (v) => 100 + 0.80 * 15 * invNormalCDF(Math.min(0.995, Math.max(0.005, v / 100))) },
    { id: "exam-icar", name: "ICAR-16",        min: 0,  max: 100, r: 0.78, toIQ: (v) => 100 + 0.78 * 15 * invNormalCDF(Math.min(0.995, Math.max(0.005, v / 100))) },
    { id: "exam-mars", name: "MaRs-IB",        min: 0,  max: 100, r: 0.75, toIQ: (v) => 100 + 0.75 * 15 * invNormalCDF(Math.min(0.995, Math.max(0.005, v / 100))) },
  ];
  const items = [];
  for (const d of defs) {
    const el = $(d.id);
    if (el.validity && el.validity.badInput) {
      errBox.textContent = `${d.name} için geçerli sayı girin (${d.min}–${d.max}).`;
      errBox.classList.remove("hidden");
      return;
    }
    const raw = el.value.trim();
    if (!raw) continue;
    const val = parseFloat(raw);
    if (Number.isNaN(val) || val < d.min || val > d.max) {
      errBox.textContent = `${d.name} aralığı: ${d.min}–${d.max}.`;
      errBox.classList.remove("hidden");
      return;
    }
    const estIQ = Math.max(60, Math.min(148, Math.round(d.toIQ(val))));
    const sem = Math.round(15 * Math.sqrt(1 - d.r * d.r));
    items.push({ name: d.name, val, r: d.r, estIQ, sem });
  }
  if (!items.length) {
    errBox.textContent = "En az bir test puanı girin.";
    errBox.classList.remove("hidden");
    return;
  }
  let wSum = 0, iqSum = 0, r2Sum = 0;
  items.forEach((it) => { const w = it.r * it.r; wSum += w; iqSum += w * it.estIQ; r2Sum += w; });
  const finalIQ = Math.max(60, Math.min(148, Math.round(iqSum / wSum)));
  const maxR2 = Math.max(...items.map((it) => it.r * it.r));
  const avgR = Math.sqrt(Math.min(0.92, maxR2 + 0.07 * (r2Sum - maxR2)));
  const combinedSem = Math.max(3, Math.round(15 * Math.sqrt(1 - avgR * avgR)));
  $("exam-res-empty").classList.add("hidden");
  $("exam-res-body").classList.remove("hidden");
  $("exam-res-iq").textContent = finalIQ;
  $("exam-res-range").textContent = `Tahmini Aralık: ${finalIQ - combinedSem} – ${finalIQ + combinedSem} (±${combinedSem} puan)`;
  $("exam-res-bell").innerHTML = renderBellCurveSVG(finalIQ);
  $("exam-res-details").innerHTML = items.map((it) => `
    <div class="index-chip">
      <span><strong>${escapeHtml(it.name)}</strong> (${it.val})</span>
      <strong>~${it.estIQ} <span class="muted small">(±${it.sem})</span></strong>
    </div>
  `).join("");
}


// ---------------- SETTINGS & KVKK MODALS ----------------
function closeModals() {
  const ms = $("modal-settings");
  const mk = $("modal-kvkk");
  if (ms) ms.classList.add("hidden");
  if (mk) mk.classList.add("hidden");
}

function openKvkkModal() {
  closeModals();
  $("modal-kvkk").classList.remove("hidden");
}

function openSettingsModal() {
  if (!state.user || state.timerInterval) return;
  closeModals();
  const mode = state.user.leaderboard_mode || "public";
  document.querySelectorAll('input[name="lb-mode"]').forEach((el) => {
    el.checked = (el.value === mode);
  });
  $("settings-msg").textContent = "";
  $("settings-msg").className = "field-hint";
  $("input-delete-pw").value = "";
  $("delete-error").classList.add("hidden");
  $("modal-settings").classList.remove("hidden");
}

async function savePrivacySettings() {
  if (!state.user) return;
  const checked = document.querySelector('input[name="lb-mode"]:checked');
  const mode = checked ? checked.value : "public";
  const btn = $("btn-save-settings");
  const msg = $("settings-msg");
  btn.disabled = true;
  msg.textContent = "Kaydediliyor...";
  msg.className = "field-hint";
  try {
    const r = await fetch("/api/settings", {
      method: "POST",
      headers: authHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify({ leaderboard_mode: mode }),
    });
    const d = await r.json();
    if (!r.ok) {
      msg.textContent = d.error || "Ayar kaydedilemedi.";
      msg.className = "field-hint bad";
      return;
    }
    if (d.user) applyLoggedInUser(d.user, state.token);
    msg.textContent = "✓ Sıralama gizlilik ayarınız güncellendi.";
    msg.className = "field-hint ok";
    if (!$("view-leaderboard").classList.contains("hidden")) {
      loadLeaderboard();
    }
  } catch (_) {
    msg.textContent = "Sunucuya bağlanılamadı. Tekrar deneyin.";
    msg.className = "field-hint bad";
  } finally {
    btn.disabled = false;
  }
}

async function handleDeleteAccount() {
  if (!state.user) return;
  const pw = $("input-delete-pw").value;
  const errBox = $("delete-error");
  errBox.classList.add("hidden");
  if (!pw || pw.length < 4) {
    errBox.textContent = "Hesabınızı silmek için mevcut şifrenizi girin.";
    errBox.classList.remove("hidden");
    return;
  }
  const ok = confirm("Hesabınız, tüm test sonuçlarınız ve sıralama kayıtlarınız KALICI olarak silinecek. Emin misiniz?");
  if (!ok) return;

  const btn = $("btn-delete-account");
  btn.disabled = true;
  try {
    const r = await fetch("/api/delete-account", {
      method: "POST",
      headers: authHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify({ password: pw }),
    });
    const d = await r.json();
    if (!r.ok) {
      errBox.textContent = d.error || "Hesap silinemedi.";
      errBox.classList.remove("hidden");
      return;
    }
    closeModals();
    state.user = null;
    state.token = null;
    state.lastAttemptId = null;
    state.lastResultData = null;
    clearSession();
    $("user-pill").classList.add("hidden");
    $("btn-settings").classList.add("hidden");
    $("btn-logout").classList.add("hidden");
    alert("Hesabınız ve tüm verileriniz kalıcı olarak silindi.");
    showView("view-onboarding");
  } catch (_) {
    errBox.textContent = "Sunucuya bağlanılamadı. Tekrar deneyin.";
    errBox.classList.remove("hidden");
  } finally {
    btn.disabled = false;
  }
}

document.addEventListener("DOMContentLoaded", init);

// Live online user count (pure RAM on server, zero DB usage) every 30s while tab is visible
setInterval(() => {
  refreshOnlineCount();
}, 25000);
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible") refreshOnlineCount();
});

// Keep both Render server and Neon DB awake while user is actively taking a test (every 2 min)
setInterval(() => {
  if (state.timerInterval) {
    fetch(`/api/ping?cid=${encodeURIComponent(CLIENT_ID)}`, { headers: { "X-Client-Id": CLIENT_ID } })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        const el = $("online-count");
        if (d && el && typeof d.online === "number") el.textContent = String(d.online);
      })
      .catch(() => {});
  }
}, 120000);

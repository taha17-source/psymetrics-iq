const CITIES = [
  "İstanbul", "Ankara", "İzmir", "Bursa", "Antalya", "Adana", "Konya", "Gaziantep", "Şanlıurfa", "Kocaeli",
  "Mersin", "Diyarbakır", "Hatay", "Manisa", "Kayseri", "Samsun", "Balıkesir", "Kahramanmaraş", "Van", "Aydın",
  "Denizli", "Sakarya", "Tekirdağ", "Muğla", "Eskişehir", "Mardin", "Malatya", "Trabzon", "Erzurum", "Ordu",
  "Afyonkarahisar", "Sivas", "Adıyaman", "Tokat", "Zonguldak", "Elazığ", "Kütahya", "Batman", "Çanakkale", "Osmaniye",
  "Çorum", "Şırnak", "Giresun", "Isparta", "Ağrı", "Yozgat", "Muş", "Edirne", "Aksaray", "Kastamonu",
  "Uşak", "Düzce", "Kırklareli", "Niğde", "Bitlis", "Rize", "Amasya", "Siirt", "Bolu", "Nevşehir",
  "Yalova", "Bingöl", "Kırıkkale", "Hakkari", "Burdur", "Kars", "Karaman", "Karabük", "Kırşehir", "Erzincan",
  "Bilecik", "Sinop", "Iğdır", "Bartın", "Çankırı", "Artvin", "Gümüşhane", "Kilis", "Ardahan", "Tunceli", "Bayburt",
  "London", "New York", "Tokyo", "Berlin", "Paris", "Amsterdam", "Zurich", "Seoul", "Singapore", "Toronto", "Sydney"
];

const state = {
  user: null,
  tests: [],
  classificationTable: [],
  selectedTestMeta: null,
  activeTest: null,
  currentIndex: 0,
  answers: {},
  timerInterval: null,
  remainingSeconds: 0,
  startedAtMs: 0,
  lastViewBeforeBoard: "view-onboarding",
  lastAttemptId: null,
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

let activeModuleCleanup = null;
function clearActiveModule() {
  if (typeof activeModuleCleanup === "function") {
    activeModuleCleanup();
    activeModuleCleanup = null;
  }
}

let authMode = "register"; // "register" | "login"
const SESSION_KEY = "psymetrics_user_v1";

function saveSession(user) {
  try { localStorage.setItem(SESSION_KEY, JSON.stringify(user)); } catch (_) {}
}

function clearSession() {
  try { localStorage.removeItem(SESSION_KEY); } catch (_) {}
}

function applyLoggedInUser(user) {
  state.user = user;
  saveSession(user);
  $("user-pill").textContent = `👤 ${user.username} · 📍 ${user.city}`;
  $("user-pill").classList.remove("hidden");
  $("btn-logout").classList.remove("hidden");
}

function logoutUser() {
  clearActiveModule();
  clearInterval(state.timerInterval);
  state.timerInterval = null;
  state.user = null;
  clearSession();
  $("user-pill").classList.add("hidden");
  $("btn-logout").classList.add("hidden");
  showView("view-onboarding");
}

function showView(viewId, pushHistory = true) {
  if (viewId !== "view-quiz") clearActiveModule();
  document.querySelectorAll(".view").forEach((v) => v.classList.add("hidden"));
  $(viewId).classList.remove("hidden");
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (pushHistory) {
    try {
      const curState = history.state;
      if (!curState || curState.view !== viewId) {
        history.pushState({ view: viewId }, "", `#${viewId.replace("view-", "")}`);
      }
    } catch (_) {}
  }
}

// Handle mobile hardware/swipe Back button inside SPA instead of exiting site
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

// ---------------- SVG RENDERERS ----------------
let svgUid = 0;

function renderCellSVG(cell, size = 92) {
  if (!cell) return `<div class="missing">?</div>`;
  const uid = ++svgUid;
  const c = cell.color || "#38bdf8";

  // 1) 3x3 binary grid
  if (cell.grid3) {
    let rects = "";
    const pad = 12, gap = 4, cellSz = (size - pad * 2 - gap * 2) / 3;
    for (let i = 0; i < 9; i++) {
      const r = Math.floor(i / 3), col = i % 3;
      const x = pad + col * (cellSz + gap);
      const y = pad + r * (cellSz + gap);
      const on = cell.grid3[i] === 1;
      rects += `<rect x="${x}" y="${y}" width="${cellSz}" height="${cellSz}" rx="3" fill="${on ? c : "rgba(148,163,184,0.12)"}" stroke="rgba(148,163,184,0.28)" stroke-width="1"/>`;
    }
    return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">${rects}</svg>`;
  }

  // 2) Line segments (XOR / OR / AND)
  if (cell.segments) {
    const m = 18, e = size - 18, mid = size / 2;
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

  // 3) Arrow + rotation + dots
  if (cell.shape === "arrow") {
    const mid = size / 2;
    const rot = cell.rot || 0;
    const dotsCount = cell.dots || 0;
    let dotsSvg = "";
    const startX = mid - ((dotsCount - 1) * 10) / 2;
    for (let i = 0; i < dotsCount; i++) {
      dotsSvg += `<circle cx="${startX + i * 10}" cy="${size - 12}" r="3.2" fill="${c}"/>`;
    }
    return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
      <g transform="rotate(${rot} ${mid} ${mid - 6})">
        <line x1="${mid}" y1="${mid + 16}" x2="${mid}" y2="${mid - 22}" stroke="${c}" stroke-width="4.5" stroke-linecap="round"/>
        <polyline points="${mid - 12},${mid - 10} ${mid},${mid - 24} ${mid + 12},${mid - 10}" fill="none" stroke="${c}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
      </g>
      ${dotsSvg}
    </svg>`;
  }

  // 4) Standard geometric shapes (with optional count, fill, inner shape)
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
    body += drawShape(cell.shape, mid, mid, 24, fillAttr, c);
    if (cell.inner) {
      body += drawShape(cell.inner, mid, mid, 10, cell.innerColor || "#f59e0b", cell.innerColor || "#f59e0b");
    }
  } else if (count === 2) {
    body += drawShape(cell.shape, mid - 18, mid, 13, fillAttr, c);
    body += drawShape(cell.shape, mid + 18, mid, 13, fillAttr, c);
  } else if (count === 3) {
    body += drawShape(cell.shape, mid, mid - 16, 11, fillAttr, c);
    body += drawShape(cell.shape, mid - 18, mid + 15, 11, fillAttr, c);
    body += drawShape(cell.shape, mid + 18, mid + 15, 11, fillAttr, c);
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

function renderCubeSVG(cube, size = 120) {
  // Isometric cube centered in 120x120 viewBox
  return `<svg width="${size}" height="${size}" viewBox="0 0 120 120">
    <!-- Top face -->
    <polygon points="60,12 106,36 60,60 14,36" fill="#1e293b" stroke="#64748b" stroke-width="2"/>
    <!-- Left face -->
    <polygon points="14,36 60,60 60,108 14,84" fill="#0f172a" stroke="#64748b" stroke-width="2"/>
    <!-- Right face -->
    <polygon points="106,36 60,60 60,108 106,84" fill="#162033" stroke="#64748b" stroke-width="2"/>
    ${renderFaceSymbol(cube.top, 60, 36)}
    ${renderFaceSymbol(cube.left, 37, 72)}
    ${renderFaceSymbol(cube.right, 83, 72)}
  </svg>`;
}

function renderBellCurveSVG(iq) {
  const w = 440, h = 130, padX = 24, baseY = 104;
  const minIQ = 55, maxIQ = 145;
  const xOf = (val) => padX + ((val - minIQ) / (maxIQ - minIQ)) * (w - padX * 2);
  const yOf = (val) => {
    const z = (val - 100) / 15;
    const pdf = Math.exp(-0.5 * z * z);
    return baseY - pdf * 78;
  };

  let pts = [];
  for (let v = minIQ; v <= maxIQ; v += 1) {
    pts.push(`${xOf(v).toFixed(1)},${yOf(v).toFixed(1)}`);
  }
  const pathD = `M ${xOf(minIQ)},${baseY} L ${pts.join(" L ")} L ${xOf(maxIQ)},${baseY} Z`;
  const clampedIQ = Math.max(minIQ, Math.min(maxIQ, iq));
  const ux = xOf(clampedIQ);
  const uy = yOf(clampedIQ);

  const ticks = [70, 85, 100, 115, 130, 145].map((t) =>
    `<text x="${xOf(t)}" y="${baseY + 18}" fill="#94a3b8" font-size="11" text-anchor="middle">${t}</text>`
  ).join("");

  const gradId = `bellGrad_${++svgUid}`;
  const labelX = Math.max(padX + 26, Math.min(w - padX - 26, ux));
  return `<svg width="100%" viewBox="0 0 ${w} ${h}">
    <defs>
      <linearGradient id="${gradId}" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.18"/>
        <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.35"/>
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
  const dl = $("city-datalist");
  CITIES.forEach((c) => {
    const opt = document.createElement("option");
    opt.value = c;
    dl.appendChild(opt);
  });

  // Load tests metadata safely so listeners always attach even on transient error
  try {
    const res = await fetch("/api/tests");
    if (!res.ok) throw new Error("Testler yüklenemedi.");
    const data = await res.json();
    state.tests = data.tests || [];
    state.classificationTable = data.classification_table || [];
    state.cognitiveTable = data.cognitive_table || [];
    renderTestsGrid();
  } catch (err) {
    const errBox = $("onboarding-error");
    errBox.textContent = "Sunucuya bağlanılamadı. Lütfen sayfayı yenileyin.";
    errBox.classList.remove("hidden");
  }

  // Auth tab switching (Kayıt Ol / Giriş Yap)
  const setAuthMode = (mode) => {
    authMode = mode;
    const isReg = mode === "register";
    $("tab-register").classList.toggle("active", isReg);
    $("tab-login").classList.toggle("active", !isReg);
    $("register-only-fields").classList.toggle("hidden", !isReg);
    $("input-city").required = isReg;
    $("input-age").required = isReg;
    $("btn-continue").textContent = isReg ? "Hesap Aç ve Devam Et →" : "Giriş Yap ve Devam Et →";
    $("username-status").textContent = isReg ? "Herkeste farklı olmalıdır." : "Daha önce açtığınız kullanıcı adını girin.";
    $("username-status").className = "field-hint";
    $("onboarding-error").classList.add("hidden");
  };
  $("tab-register").addEventListener("click", () => setAuthMode("register"));
  $("tab-login").addEventListener("click", () => setAuthMode("login"));
  $("btn-logout").addEventListener("click", () => logoutUser());
  $("btn-exit-quiz").addEventListener("click", () => {
    if (confirm("Testten çıkmak istediğinize emin misiniz? Mevcut ilerlemeniz kaydedilmeyecek.")) {
      clearInterval(state.timerInterval);
      state.timerInterval = null;
      clearActiveModule();
      showView("view-tests");
    }
  });

  // Auto-restore saved account from localStorage if still valid on server
  try {
    const savedRaw = localStorage.getItem(SESSION_KEY);
    if (savedRaw) {
      const saved = JSON.parse(savedRaw);
      if (saved && saved.id) {
        const meRes = await fetch(`/api/me?user_id=${encodeURIComponent(saved.id)}`);
        if (meRes.ok) {
          const meData = await meRes.json();
          if (meData.user) {
            applyLoggedInUser(meData.user);
            history.replaceState({ view: "view-tests" }, "", "#tests");
            showView("view-tests", false);
          }
        } else {
          clearSession();
        }
      }
    } else {
      history.replaceState({ view: "view-onboarding" }, "", "#onboarding");
    }
  } catch (_) {}

  // Username live uniqueness check (only in register mode)
  let checkTimer = null;
  $("input-username").addEventListener("input", (e) => {
    const val = e.target.value.trim();
    const hint = $("username-status");
    clearTimeout(checkTimer);
    if (authMode !== "register") {
      hint.textContent = "Daha önce açtığınız kullanıcı adını girin.";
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
          hint.textContent = "✗ Bu kullanıcı adı alınmış (sizinse 'Mevcut Hesaba Giriş' sekmesini kullanın).";
          hint.className = "field-hint bad";
        }
      } catch (_) {}
    }, 250);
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
      applyLoggedInUser(d.user);
      showView("view-tests");
    } catch (_) {
      errBox.textContent = "Bağlantı hatası oluştu. Lütfen tekrar deneyin.";
      errBox.classList.remove("hidden");
    } finally {
      btn.disabled = false;
    }
  });

  // Navigation buttons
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
    if (state.timerInterval) return; // do not escape active quiz
    openLeaderboard();
  });
  $("btn-hero-leaderboard").addEventListener("click", () => openLeaderboard());
  $("btn-open-board-from-tests").addEventListener("click", () => openLeaderboard());
  $("btn-back-to-tests").addEventListener("click", () => showView("view-tests"));
  $("btn-start-test").addEventListener("click", () => startActiveTest());
  $("btn-prev-q").addEventListener("click", () => { if (state.currentIndex > 0) { state.currentIndex--; renderQuestion(); } });
  $("btn-next-q").addEventListener("click", () => { if (state.currentIndex < state.activeTest.questions.length - 1) { state.currentIndex++; renderQuestion(); } });
  $("btn-finish-q").addEventListener("click", () => submitTest());
  $("btn-result-board").addEventListener("click", () => openLeaderboard(state.activeTest ? state.activeTest.id : "all", "world"));
  $("btn-result-another").addEventListener("click", () => showView("view-tests"));
  $("btn-board-back").addEventListener("click", () => showView(state.lastViewBeforeBoard || (state.user ? "view-tests" : "view-onboarding")));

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
        <span class="badge ${featured ? "" : "open"}">${featured ? "⭐ ÖNERİLEN ANA TEST · TAHMİNİ IQ (SD=15)" : t.badge}</span>
        <h3>${t.title}</h3>
        <div class="test-inst">${t.institution}</div>
        <p class="muted small" style="margin-top:10px; line-height:1.6;">${t.short_desc}</p>
      </div>
      <div>
        <div class="test-meta">
          <span>📝 ${t.question_count} Bölüm/Soru</span>
          <span>⏱️ ${t.duration_minutes} dk</span>
          <span>📊 ${featured ? "Tahmini IQ (60–145)" : t.metric_name}</span>
        </div>
        <button class="btn ${featured ? "btn-primary btn-lg" : "btn-outline"}" style="width:100%; margin-top:14px;">İncele ve Başla →</button>
      </div>
    `;
    card.querySelector("button").addEventListener("click", () => openBriefing(t));
    return card;
  };

  if (mainTests.length) {
    const sec1 = document.createElement("div");
    sec1.className = "tests-section-label";
    sec1.innerHTML = `<strong>1. Genel IQ Ölçümü (4 İndeksli)</strong> <span class="muted small">— Hafıza, işlem hızı, sözel mantık ve görsel zekâyı birlikte ölçer</span>`;
    grid.appendChild(sec1);
    mainTests.forEach((t) => grid.appendChild(buildCard(t, true)));
  }

  if (subTests.length) {
    const sec2 = document.createElement("div");
    sec2.className = "tests-section-label";
    sec2.innerHTML = `<strong>2. Özel Bilişsel Yetenek Testleri (0–100 Skoru)</strong> <span class="muted small">— Doğrudan IQ vermez; saf mantık veya g-faktörünü ölçer</span>`;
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
  $("briefing-what").innerHTML = `<strong>Bu Test Neyi Ölçer?</strong><br/>${testMeta.what_it_measures}`;

  $("briefing-meta").innerHTML = `
    <span class="meta-chip">📝 ${testMeta.question_count} Soru/Modül</span>
    <span class="meta-chip">⏱️ ${testMeta.duration_minutes} Dakika</span>
    <span class="meta-chip">📊 ${testMeta.metric_name}</span>
  `;

  $("briefing-rules").innerHTML = testMeta.rules.map((r) => `<li>${r}</li>`).join("");

  if (isFSIQ) {
    $("briefing-table-title").textContent = "IQ Sınıflandırma Tablosu (Wechsler / Mensa · SD=15)";
    $("briefing-table-sub").textContent = "Bileşik Bilişsel Endeks (CCI — Tahmini Tam Ölçek IQ) puanı Ortalama = 100, SD = 15 çan eğrisine göre hesaplanır.";
    $("briefing-col-range").textContent = "IQ Aralığı";
    $("briefing-iq-table").innerHTML = state.classificationTable.map((row) => `
      <tr>
        <td><span class="iq-dot" style="background:${row.color}"></span><strong>${row.min >= 145 ? "145+" : (row.min <= 69 ? "≤ 69" : `${row.min}–${row.max}`)}</strong></td>
        <td>${row.label}</td>
        <td>${row.percentile}</td>
        <td class="muted">${row.rarity}</td>
      </tr>
    `).join("");
  } else {
    $("briefing-table-title").textContent = `${testMeta.metric_name} — Düzey Tablosu`;
    $("briefing-table-sub").textContent = "Bu test doğrudan klinik IQ vermez; ölçtüğü bilişsel kapasiteyi 0–100 standart ölçekte raporlar.";
    $("briefing-col-range").textContent = "Puan (0–100)";
    $("briefing-iq-table").innerHTML = state.cognitiveTable.map((row) => `
      <tr>
        <td><span class="iq-dot" style="background:${row.color}"></span><strong>${row.min}–${row.max}</strong></td>
        <td>${row.label}</td>
        <td>${row.percentile}</td>
        <td class="muted">${row.rarity}</td>
      </tr>
    `).join("");
  }

  showView("view-briefing");
}

// ---------------- ACTIVE QUIZ ----------------
async function startActiveTest() {
  const btn = $("btn-start-test");
  if (btn.disabled || !state.selectedTestMeta) return;
  btn.disabled = true;
  try {
    const res = await fetch(`/api/tests/${state.selectedTestMeta.id}`);
    if (!res.ok) throw new Error("Test yüklenemedi.");
    state.activeTest = await res.json();
    state.currentIndex = 0;
    state.answers = {};
    state.startedAtMs = Date.now();
    const endTimeMs = state.startedAtMs + state.activeTest.duration_minutes * 60 * 1000;
    state.remainingSeconds = state.activeTest.duration_minutes * 60;

    $("quiz-test-title").textContent = state.activeTest.title;
    updateTimerUI();
    clearInterval(state.timerInterval);
    state.timerInterval = setInterval(() => {
      state.remainingSeconds = Math.max(0, Math.ceil((endTimeMs - Date.now()) / 1000));
      updateTimerUI();
      if (state.remainingSeconds <= 0) {
        clearInterval(state.timerInterval);
        state.timerInterval = null;
        submitTest();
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
  $("quiz-progress-text").textContent = `Soru ${state.currentIndex + 1} / ${qs.length}`;
  $("quiz-domain-tag").textContent = q.domain;
  $("quiz-diff-tag").textContent = q.difficulty_label;
  $("quiz-progress-bar").style.width = `${((state.currentIndex + 1) / qs.length) * 100}%`;

  const srcBadge = $("quiz-source-badge");
  srcBadge.textContent = q.source_label || "";
  srcBadge.className = "source-badge" + ((q.source_label || "").includes("Açık Kaynak") ? " academic" : "");

  $("quiz-prompt").textContent = q.prompt;

  // Visual & Interactive modules
  const vis = $("quiz-visual");
  const optsWrap = $("quiz-options");
  vis.innerHTML = "";
  optsWrap.innerHTML = "";

  if (q.type === "digit_span") {
    renderDigitSpanModule(q, vis);
  } else if (q.type === "symbol_coding") {
    renderSymbolCodingModule(q, vis);
  } else {
    if (q.visual.type === "matrix3x3") {
      const grid = document.createElement("div");
      grid.className = "matrix-grid";
      q.visual.cells.forEach((cell) => {
        const d = document.createElement("div");
        d.className = "matrix-cell" + (cell === null ? " missing" : "");
        d.innerHTML = cell === null ? "?" : renderCellSVG(cell, 92);
        grid.appendChild(d);
      });
      vis.appendChild(grid);
    } else if (q.visual.type === "cube3d") {
      vis.innerHTML = `<div style="text-align:center;">
        <div class="muted small" style="margin-bottom:6px;">Referans Küp</div>
        ${renderCubeSVG(q.visual.ref, 148)}
      </div>`;
    }

    const isTextOnly = q.visual.type === "none";
    optsWrap.className = "quiz-options" + (isTextOnly ? " text-mode" : "");

    q.options.forEach((opt) => {
      const btn = document.createElement("button");
      const isSel = state.answers[q.id] === opt.key;
      btn.className = "opt-btn" + (isTextOnly ? "" : " visual-opt") + (isSel ? " selected" : "");
      if (opt.cell) {
        btn.innerHTML = `<span class="opt-key">${opt.key}</span>${renderCellSVG(opt.cell, 84)}`;
      } else if (opt.cube) {
        btn.innerHTML = `<span class="opt-key">${opt.key}</span>${renderCubeSVG(opt.cube, 108)}`;
      } else {
        btn.innerHTML = `<span class="opt-key">${opt.key}</span><span>${opt.text}</span>`;
      }
      btn.addEventListener("click", () => {
        state.answers[q.id] = opt.key;
        renderQuestion();
      });
      optsWrap.appendChild(btn);
    });
  }

  // Dots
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
      <h3 style="color:var(--success);">✓ Çalışma Belleği Modülü Tamamlandı</h3>
      <p class="muted small" style="margin-top:8px;">Yanıtlarınız kaydedildi; sonuçlar test bitiminde hesaplanacak. Sonraki bölüme geçebilirsiniz.</p>
    </div>`;
    return;
  }

  let trialIdx = existing && typeof existing.trialIdx === "number" ? existing.trialIdx : 0;
  let passed = existing && typeof existing.passed === "number" ? existing.passed : 0;
  const box = document.createElement("div");
  box.className = "interactive-box";
  container.appendChild(box);

  function saveProgress(done) {
    state.answers[q.id] = { trialIdx, passed, total: q.trials.length, done };
  }

  function showStartTrial() {
    if (trialIdx >= q.trials.length) {
      saveProgress(true);
      renderQuestion();
      return;
    }
    const tr = q.trials[trialIdx];
    box.innerHTML = `
      <div class="pill-tag">${tr.label}</div>
      <div class="digit-flash" id="ds-flash">Hazır</div>
      <button class="btn btn-primary" id="ds-start-btn">Sayıları Göster</button>
    `;
    box.querySelector("#ds-start-btn").addEventListener("click", () => runFlash(tr));
  }

  function runFlash(tr) {
    box.innerHTML = `
      <div class="pill-tag">${tr.label}</div>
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
      <div class="pill-tag">${tr.label}</div>
      <p style="margin:14px 0 10px;">Gördüğünüz rakamları <strong>${dirText}</strong> yazın:</p>
      <input type="text" id="ds-input" inputmode="numeric" autocomplete="off" style="max-width:240px; text-align:center; font-size:22px; letter-spacing:4px; margin:0 auto 14px; display:block;" />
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
      <h3 style="color:var(--success);">✓ İşlem Hızı Modülü Tamamlandı</h3>
      <p class="muted small" style="margin-top:8px;">Yanıtlarınız kaydedildi; tüm sonuçlar test bitiminde hesaplanacak. "Testi Bitir ve Hesapla" butonuna basabilirsiniz.</p>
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
    <p class="muted small" style="margin-bottom:16px;">60 saniye boyunca ekranda çıkan sembolün karşılık geldiği rakama hızla basın.</p>
    <button class="btn btn-primary btn-lg" id="psi-start-btn">60 Saniyelik Testi Başlat</button>
  `;

  box.querySelector("#psi-start-btn").addEventListener("click", () => {
    const durationSec = q.duration_sec || 60;
    const endTimeMs = Date.now() + durationSec * 1000;
    let secLeft = durationSec;
    let correct = 0;
    let wrong = 0;
    const validDigits = new Set(q.key_map.map((k) => k.digit));
    let currentTarget = q.key_map[Math.floor(Math.random() * q.key_map.length)];

    box.innerHTML = `
      <div style="display:flex; justify-content:space-between; margin-bottom:10px; font-size:13px;">
        <span>Kalan: <strong id="psi-sec" style="color:var(--primary);">${secLeft}s</strong></span>
        <span>İşlenen: <strong id="psi-total" style="color:var(--text);">0</strong></span>
      </div>
      <div class="coding-key-bar">${keyHtml}</div>
      <div class="coding-target" id="psi-target">${currentTarget.symbol}</div>
      <div class="coding-pad">
        ${q.key_map.map((k) => `<button class="coding-btn" data-d="${k.digit}">${k.digit}</button>`).join("")}
      </div>
    `;

    const nextSym = () => {
      const pool = q.key_map.filter((k) => k.digit !== currentTarget.digit);
      currentTarget = pool[Math.floor(Math.random() * pool.length)];
      const tEl = box.querySelector("#psi-target");
      if (tEl) tEl.textContent = currentTarget.symbol;
    };

    const handlePick = (digit) => {
      if (secLeft <= 0) return;
      if (digit === currentTarget.digit) {
        correct++;
      } else {
        wrong++;
      }
      const totEl = box.querySelector("#psi-total");
      if (totEl) totEl.textContent = correct + wrong;
      state.answers[q.id] = { correct, wrong, done: false };
      nextSym();
    };

    box.querySelectorAll(".coding-btn").forEach((b) => {
      b.addEventListener("click", () => handlePick(b.dataset.d));
    });

    const onKey = (e) => {
      if (e.repeat) return;
      if (validDigits.has(e.key)) handlePick(e.key);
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
        state.answers[q.id] = { correct, wrong, done: true };
        renderQuestion();
      }
    }, 250);
    activeModuleCleanup = () => {
      clearInterval(iv);
      window.removeEventListener("keydown", onKey);
      if (correct > 0 || wrong > 0) {
        state.answers[q.id] = { correct, wrong, done: true };
      }
    };
  });
}

async function submitTest() {
  if (isSubmittingTest || !state.user || !state.activeTest) return;
  isSubmittingTest = true;
  clearActiveModule();
  const durationSeconds = Math.max(1, Math.round((Date.now() - state.startedAtMs) / 1000));
  const finishBtn = $("btn-finish-q");
  if (finishBtn) finishBtn.disabled = true;

  try {
    const res = await fetch("/api/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: state.user.id,
        test_id: state.activeTest.id,
        answers: state.answers,
        duration_seconds: durationSeconds,
      }),
    });
    const data = await res.json();
    if (!res.ok) {
      alert(data.error || "Sonuç kaydedilirken bir hata oluştu.");
      return;
    }
    clearInterval(state.timerInterval);
    state.timerInterval = null;
    state.lastAttemptId = data.attempt_id;
    renderResult(data);
    showView("view-result");
  } catch (_) {
    alert("Sunucuya bağlanılamadı. Lütfen tekrar deneyin.");
  } finally {
    isSubmittingTest = false;
    if (finishBtn) finishBtn.disabled = false;
  }
}

function renderResult(data) {
  const r = data.result;
  const rk = data.rankings;
  $("res-score-tag").textContent = r.score_label.toUpperCase();
  $("res-test-name").textContent = data.test_name;
  $("res-iq").textContent = r.is_full_iq ? r.primary_score : `${r.primary_score}/100`;
  $("res-class").textContent = r.classification;
  $("res-class").style.color = r.classification_color;
  const normNote = r.norm_info ? `<br/><span class="muted">${r.norm_info}</span>` : "";
  $("res-what-info").innerHTML = `<strong>Ölçüm Hakkında:</strong> ${data.what_it_measures || ""}${normNote}`;

  const idxWrap = $("res-indices");
  if (r.is_full_iq && r.index_scores) {
    idxWrap.classList.remove("hidden");
    idxWrap.innerHTML = Object.entries(r.index_scores).map(([name, val]) => `
      <div class="index-chip"><span>${name}</span><strong>${val}</strong></div>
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
  $("res-world-total").textContent = `Toplam ${rk.world_total} katılımcı`;
  $("res-city-label").textContent = `📍 ${rk.city.toLocaleUpperCase("tr")} GENELİ`;
  $("res-city-rank").textContent = `#${rk.city_rank}`;
  $("res-city-total").textContent = `Toplam ${rk.city_total} katılımcı`;

  const domWrap = $("res-domains");
  domWrap.innerHTML = "";
  Object.entries(r.domain_breakdown).forEach(([dom, st]) => {
    const pct = st.total > 0 ? Math.round((st.correct / st.total) * 100) : 0;
    domWrap.innerHTML += `
      <div class="domain-row">
        <div class="domain-head"><span>${dom}</span><strong>${st.correct}/${st.total} (%${pct})</strong></div>
        <div class="domain-bar-bg"><div class="domain-bar-fill" style="width:${pct}%"></div></div>
      </div>
    `;
  });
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
  if (colEl) {
    colEl.textContent = testId === "fsiq-4" ? "CCI (SD=15)" : (testId === "all" ? "Yüzdelik · Skor" : "Skor (0–100)");
  }

  let data;
  try {
    const res = await fetch(`/api/leaderboard?test_id=${encodeURIComponent(testId)}&city=${encodeURIComponent(city)}`);
    if (!res.ok) return;
    data = await res.json();
    if (reqId !== boardReqSeq) return;
  } catch (_) {
    return;
  }

  // Case-insensitive Turkish deduplication of cities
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
  if (matchKey && cityMap.has(matchKey)) {
    citySel.value = cityMap.get(matchKey);
  } else if (mergedCities.length) {
    citySel.value = mergedCities[0];
  }

  $("board-total-count").textContent = `Toplam ${data.total_participants} katılımcı`;

  const tbody = $("board-tbody");
  if (!data.entries.length) {
    tbody.innerHTML = `<tr><td colspan="8" class="muted" style="text-align:center; padding:28px;">Bu filtrede henüz tamamlanmış test sonucu yok. İlk katılımcı siz olun!</td></tr>`;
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
        <td><strong style="color:var(--primary); font-size:15px;">${displayScore}</strong></td>
        <td>${escapeHtml(row.classification)}</td>
        <td>${row.raw_score}/${row.total_questions}</td>
        <td class="muted">${formatTime(row.duration_seconds)}</td>
      </tr>
    `;
  }).join("");
}

document.addEventListener("DOMContentLoaded", init);

// ---------------- EXAM SCORE TO ESTIMATED IQ PANEL ----------------
function invNormalCDF(p) {
  // Acklam's rational approximation for standard normal inverse CDF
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

  // Our own 4 platform tests: g-loading weights & exact percentile -> SD=15 mapping
  const defs = [
    { id: "exam-cci",  name: "CCI-4 (4 İndeks)",    min: 60, max: 145, r: 0.88, toIQ: (v) => v },
    { id: "exam-gf24", name: "Venox Gf-24",         min: 0,  max: 100, r: 0.80, toIQ: (v) => 100 + 0.80 * 15 * invNormalCDF(Math.min(0.995, Math.max(0.005, v / 100))) },
    { id: "exam-icar", name: "ICAR-16",             min: 0,  max: 100, r: 0.78, toIQ: (v) => 100 + 0.78 * 15 * invNormalCDF(Math.min(0.995, Math.max(0.005, v / 100))) },
    { id: "exam-mars", name: "MaRs-IB (UCL)",       min: 0,  max: 100, r: 0.75, toIQ: (v) => 100 + 0.75 * 15 * invNormalCDF(Math.min(0.995, Math.max(0.005, v / 100))) },
  ];

  const items = [];
  for (const d of defs) {
    const el = $(d.id);
    if (el.validity && el.validity.badInput) {
      errBox.textContent = `${d.name} için geçerli bir sayı girin (${d.min} – ${d.max}).`;
      errBox.classList.remove("hidden");
      return;
    }
    const raw = el.value.trim();
    if (!raw) continue;
    const val = parseFloat(raw);
    if (Number.isNaN(val) || val < d.min || val > d.max) {
      errBox.textContent = `${d.name} için geçerli aralık: ${d.min} – ${d.max}.`;
      errBox.classList.remove("hidden");
      return;
    }
    const estIQ = Math.max(60, Math.min(148, Math.round(d.toIQ(val))));
    const sem = Math.round(15 * Math.sqrt(1 - d.r * d.r));
    items.push({ name: d.name, val, r: d.r, estIQ, sem });
  }

  if (!items.length) {
    errBox.textContent = "Lütfen çözdüğünüz testlerden en az birinin puanını girin.";
    errBox.classList.remove("hidden");
    return;
  }

  // r^2-weighted composite estimate; anchor on strongest test's r^2 so adding tests strictly reduces SEM
  let wSum = 0, iqSum = 0, r2Sum = 0;
  items.forEach((it) => {
    const w = it.r * it.r;
    wSum += w;
    iqSum += w * it.estIQ;
    r2Sum += w;
  });
  const finalIQ = Math.max(60, Math.min(148, Math.round(iqSum / wSum)));
  const maxR2 = Math.max(...items.map((it) => it.r * it.r));
  const extraR2 = r2Sum - maxR2;
  const avgR = Math.sqrt(Math.min(0.92, maxR2 + 0.07 * extraR2));
  const combinedSem = Math.max(3, Math.round(15 * Math.sqrt(1 - avgR * avgR)));
  const low = Math.max(60, finalIQ - combinedSem);
  const high = Math.min(150, finalIQ + combinedSem);

  $("exam-res-empty").classList.add("hidden");
  $("exam-res-body").classList.remove("hidden");
  $("exam-res-iq").textContent = finalIQ;
  $("exam-res-range").textContent = `Tahmini Aralık: ${low} – ${high} (±${combinedSem} puan)`;
  $("exam-res-bell").innerHTML = renderBellCurveSVG(finalIQ);
  $("exam-res-details").innerHTML = items.map((it) => `
    <div class="index-chip">
      <span><strong>${it.name}</strong> (Skor: ${it.val} · <em>g-yükü r=${it.r}</em>)</span>
      <strong>~${it.estIQ} <span class="muted small">(±${it.sem})</span></strong>
    </div>
  `).join("");
}

// Keep Render Free server awake while user is actively taking a test (every 2 min)
setInterval(() => {
  if (state.timerInterval) {
    fetch("/api/tests").catch(() => {});
  }
}, 120000);

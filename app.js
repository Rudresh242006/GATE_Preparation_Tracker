const STORAGE_KEY = "gate_cs_2027_progress_v1";
const TIMER_STORAGE_KEY = "gate_cs_2027_timer_v1";
const AI_CHATS_STORAGE_KEY = "gate_cs_2027_ai_chats_v1";
const THEME_STORAGE_KEY = "gate_cs_2027_theme_v1";
const EXAM_DATE = new Date("2027-02-06T09:30:00+05:30");
const PREP_START = new Date("2026-12-24T00:00:00+05:30");

let TOPICS = [];
let TOPIC_MAP = {};
let SOLVED = {};
let AI_CACHE = {};
let AI_CHATS = {};
let GEMINI_CFG = { configured: false, masked_key: "", model: "gemini-2.5-flash" };
let PYQS = [];
let PYQ_MAP = {};
let SCHEDULE = [];
let PROGRESS = null;
let CURRENT_TOPIC_ID = "pds_c_rec";
let unlockedTopicId = null;
let ROADMAP_PHASE = "all";
let ARCHIVE_LIMIT = 60;
let SERVER_MODE = true;

// AI Tutor Chat state
let aiChatState = { qid: null, topic_id: null, messages: [], pendingAction: null, lastFailedText: "" };

// Study timer & Mock timer state
let studyTimerInterval = null;
let studyTimerState = { accumulatedSec: 0, runningSinceMs: null };
let mockTimerInterval = null;
let mockSecondsLeft = 3 * 3600;
let MOCK_SESSION = null;
let MOCK_CBT_INTERVAL = null;
let SELECTED_MOCK_ID = null;
let MOCK_DETAIL_FILTER = "all";
let calcExpr = "";
let calcMemory = 0;

// Temporary user selections per question
const userSelections = {}; // qid -> string | Set<string>

function defaultProgress() {
  return {
    version: 1,
    hours_logged: 0.0,
    topic_status: {},
    topic_confidence: {},
    pattern_checks: {},
    day_completed: {},
    day_hours: {},
    pyq_status: {},
    pyq_attempts: {},
    pyq_notes: {},
    mock_scores: [],
    last_topic_id: "pds_c_rec"
  };
}

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function getLocalDateStr(date = new Date()) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, "0");
  const d = String(date.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

function getContextKey(qid = null, topicId = null) {
  if (qid) return `q:${qid}`;
  if (topicId) return `topic:${topicId}`;
  return "general";
}

function formatCodeText(str) {
  return escapeHtml(str).replace(/`([^`]+)`/g, "<code>$1</code>");
}

function formatInlineMd(escapedLine) {
  return escapedLine
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\*([^*\n]+)\*/g, "<em>$1</em>");
}

function formatAiMarkdown(raw) {
  const src = String(raw ?? "");
  const codeBlocks = [];
  const withTokens = src.replace(/```(?:[a-zA-Z0-9_+-]+)?\r?\n?([\s\S]*?)```/g, (_, code) => {
    const idx = codeBlocks.length;
    codeBlocks.push(`<pre class="ai-pre"><code>${escapeHtml(code.replace(/\s+$/, ""))}</code></pre>`);
    return `\n@@CODEBLOCK_${idx}@@\n`;
  });

  const lines = escapeHtml(withTokens).split(/\r?\n/);
  const out = [];
  let listType = null;

  function closeList() {
    if (listType) {
      out.push(listType === "ol" ? "</ol>" : "</ul>");
      listType = null;
    }
  }

  for (const line of lines) {
    const trimmed = line.trim();
    const tokenMatch = /^@@CODEBLOCK_(\d+)@@$/.exec(trimmed);
    if (tokenMatch) {
      closeList();
      out.push(codeBlocks[Number(tokenMatch[1])]);
      continue;
    }
    if (!trimmed) {
      closeList();
      continue;
    }
    if (/^###\s+(.+)/.test(trimmed)) {
      closeList();
      out.push(`<h4>${formatInlineMd(trimmed.replace(/^###\s+/, ""))}</h4>`);
      continue;
    }
    if (/^#{1,2}\s+(.+)/.test(trimmed)) {
      closeList();
      out.push(`<h3>${formatInlineMd(trimmed.replace(/^#{1,2}\s+/, ""))}</h3>`);
      continue;
    }
    const ulMatch = /^[-*]\s+(.+)/.exec(trimmed);
    if (ulMatch) {
      if (listType !== "ul") {
        closeList();
        out.push("<ul>");
        listType = "ul";
      }
      out.push(`<li>${formatInlineMd(ulMatch[1])}</li>`);
      continue;
    }
    const olMatch = /^\d+\.\s+(.+)/.exec(trimmed);
    if (olMatch) {
      if (listType !== "ol") {
        closeList();
        out.push("<ol>");
        listType = "ol";
      }
      out.push(`<li>${formatInlineMd(olMatch[1])}</li>`);
      continue;
    }
    closeList();
    out.push(`<p>${formatInlineMd(trimmed)}</p>`);
  }
  closeList();
  return `<div class="ai-md">${out.join("")}</div>`;
}

function setSaveBadge(text, ok = true) {
  const el = document.getElementById("saveIndicator");
  el.textContent = text;
  el.style.color = ok ? "#6ee7b7" : "#fcd34d";
}

let saveTimer = null;
async function persistProgress() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(PROGRESS));
  setSaveBadge("Saving...", false);
  clearTimeout(saveTimer);
  saveTimer = setTimeout(async () => {
    try {
      const res = await fetch("/api/progress", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(PROGRESS)
      });
      if (res.ok) {
        SERVER_MODE = true;
        setSaveBadge("Saved to disk ✓", true);
      } else {
        setSaveBadge("Saved locally ✓", true);
      }
    } catch {
      SERVER_MODE = false;
      setSaveBadge("Browser storage ✓", true);
    }
  }, 150);
}

function applyTheme(theme) {
  const next = theme === "light" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  const btn = document.getElementById("themeToggleBtn");
  if (btn) {
    btn.textContent = next === "light" ? "☀️ Light" : "🌙 Dark";
    const label = next === "light" ? "Switch to Dark Mode" : "Switch to Light Mode";
    btn.setAttribute("aria-label", label);
    btn.setAttribute("title", label);
  }
}

function initTheme() {
  let saved = "dark";
  try {
    if (localStorage.getItem(THEME_STORAGE_KEY) === "light") saved = "light";
  } catch {}
  applyTheme(saved);
}

window.toggleTheme = function() {
  const current = document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark";
  const next = current === "light" ? "dark" : "light";
  applyTheme(next);
  try {
    localStorage.setItem(THEME_STORAGE_KEY, next);
  } catch {}
};

async function initApp() {
  initTheme();
  try {
    const [tRes, sRes, pRes, schRes] = await Promise.all([
      fetch("data/topics.json"),
      fetch("data/solved_pyqs.json"),
      fetch("data/pyqs_tagged.json"),
      fetch("data/schedule.json")
    ]);
    TOPICS = await tRes.json();
    SOLVED = await sRes.json();
    PYQS = await pRes.json();
    SCHEDULE = await schRes.json();
  } catch (err) {
    document.body.innerHTML = `<div style="padding:40px;color:var(--text);font-family:sans-serif;">
      <h2>Failed to load data files</h2>
      <p>Run <code>python server.py</code> or double-click <code>Start_GATE_Tracker.bat</code> and open <code>http://127.0.0.1:8765</code>.</p>
      <pre>${escapeHtml(err.message)}</pre>
    </div>`;
    return;
  }

  TOPICS.forEach(t => (TOPIC_MAP[t.id] = t));
  PYQS.forEach(q => (PYQ_MAP[q.id] = q));

  // Load progress, AI cache, saved AI chats, and Gemini config from server
  let loaded = null;
  try {
    const [r, cRes, chRes, gRes] = await Promise.all([
      fetch("/api/progress"),
      fetch("/api/ai-cache"),
      fetch("/api/ai-chats"),
      fetch("/api/gemini/config")
    ]);
    if (r.ok) {
      loaded = await r.json();
      SERVER_MODE = true;
    }
    if (cRes.ok) AI_CACHE = await cRes.json();
    if (chRes.ok) AI_CHATS = await chRes.json();
    if (gRes.ok) GEMINI_CFG = await gRes.json();
  } catch {
    SERVER_MODE = false;
  }
  try {
    const cachedChatsRaw = localStorage.getItem(AI_CHATS_STORAGE_KEY);
    if (!Object.keys(AI_CHATS).length && cachedChatsRaw) {
      AI_CHATS = JSON.parse(cachedChatsRaw) || {};
    } else if (Object.keys(AI_CHATS).length) {
      localStorage.setItem(AI_CHATS_STORAGE_KEY, JSON.stringify(AI_CHATS));
    }
  } catch {}
  const localRaw = localStorage.getItem(STORAGE_KEY);
  const localParsed = localRaw ? JSON.parse(localRaw) : null;

  PROGRESS = Object.assign(defaultProgress(), loaded || localParsed || {});
  if (PROGRESS.last_topic_id && TOPIC_MAP[PROGRESS.last_topic_id]) {
    CURRENT_TOPIC_ID = PROGRESS.last_topic_id;
  }
  setSaveBadge(SERVER_MODE ? "Disk sync ✓" : "Browser storage ✓", true);
  setupGeminiUI();
  setupCalcUI();

  setupNavigation();
  populateSectionFilters();
  setupTimers();
  setupArchiveFilters();
  setupVaultControls();
  updateTopbar();
  renderDashboard();
  renderTopicSidebar();
  renderTopicWorkspace(CURRENT_TOPIC_ID);
  renderRoadmap();
  renderArchive();
  renderVault();
  renderMocks();
}

function setupNavigation() {
  document.getElementById("menuToggleBtn").addEventListener("click", openNavSidebar);
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") {
      if (!document.getElementById("calcModal")?.classList.contains("hidden")) {
        closeCalcModal();
      } else if (!document.getElementById("geminiModal")?.classList.contains("hidden")) {
        closeGeminiModal();
      } else if (!document.getElementById("imgModal")?.classList.contains("hidden")) {
        closeImgModal();
      } else if (!document.getElementById("aiDrawer")?.classList.contains("hidden")) {
        closeAiDrawer();
      } else {
        closeNavSidebar();
      }
      return;
    }
    if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName)) {
      const activeTab = document.querySelector(".nav-tab.active")?.dataset.tab;
      if (activeTab === "topics") {
        e.preventDefault();
        toggleTopicSidebar(false);
        document.getElementById("topicSearchInput")?.focus();
      } else if (activeTab === "archive") {
        e.preventDefault();
        document.getElementById("archSearch")?.focus();
      }
    }
  });
  document.querySelectorAll(".nav-tab").forEach(btn => {
    btn.addEventListener("click", () => {
      switchTab(btn.dataset.tab);
      closeNavSidebar();
    });
  });
  document.getElementById("resumeTopicBtn").addEventListener("click", () => {
    unlockedTopicId = null;
    switchTab("topics");
  });
}

window.openNavSidebar = function() {
  document.getElementById("navBackdrop").classList.remove("hidden");
  document.getElementById("navSidebar").classList.remove("hidden");
  syncBodyScrollLock();
};

window.closeNavSidebar = function() {
  document.getElementById("navBackdrop").classList.add("hidden");
  document.getElementById("navSidebar").classList.add("hidden");
  syncBodyScrollLock();
};

function switchTab(tabName) {
  if (tabName !== "topics") unlockedTopicId = null;
  let activeLabel = "";
  document.querySelectorAll(".nav-tab").forEach(b => {
    const isAct = b.dataset.tab === tabName;
    b.classList.toggle("active", isAct);
    if (isAct) activeLabel = b.textContent.trim();
  });
  const badge = document.getElementById("activeViewBadge");
  if (badge && activeLabel) badge.textContent = activeLabel;
  document.querySelectorAll(".tab-panel").forEach(p => p.classList.toggle("active", p.id === `tab-${tabName}`));
  if (tabName === "topics") renderTopicWorkspace(CURRENT_TOPIC_ID);
  if (tabName === "dashboard") renderDashboard();
  if (tabName === "vault") renderVault();
  if (tabName === "archive") renderArchive();
  if (tabName === "mocks") renderMocks();
}

function populateSectionFilters() {
  const seen = new Map();
  TOPICS.forEach(t => {
    if (!seen.has(t.section_id)) seen.set(t.section_id, t.section_name);
  });
  const s1 = document.getElementById("topicSectionFilter");
  const s2 = document.getElementById("archSection");
  for (const [id, name] of seen.entries()) {
    s1.insertAdjacentHTML("beforeend", `<option value="${id}">${escapeHtml(name)}</option>`);
    s2.insertAdjacentHTML("beforeend", `<option value="${id}">${escapeHtml(name)}</option>`);
  }
  ["topicSearchInput", "topicSectionFilter", "topicTierFilter", "topicStatusFilter"].forEach(id => {
    document.getElementById(id).addEventListener("input", renderTopicSidebar);
    document.getElementById(id).addEventListener("change", renderTopicSidebar);
  });
}

function updateTopbar() {
  const now = new Date();
  const msLeft = EXAM_DATE - now;
  const daysToExam = Math.max(0, Math.ceil(msLeft / (1000 * 60 * 60 * 24)));
  const prepEnd = new Date("2027-02-05T23:59:59+05:30");
  let prepDaysLeft = 44;
  if (now >= PREP_START) {
    prepDaysLeft = Math.max(0, Math.ceil((prepEnd - now) / (1000 * 60 * 60 * 24)));
  }
  document.getElementById("countdownText").textContent = `${daysToExam}d to exam (${prepDaysLeft} prep days)`;

  const hrs = Number(PROGRESS.hours_logged || 0);
  document.getElementById("hoursLoggedTop").textContent = hrs.toFixed(1);

  const doneTopics = TOPICS.filter(t => PROGRESS.topic_status[t.id] === "completed").length;
  document.getElementById("topicsDoneTop").textContent = doneTopics;

  const solvedCount = Object.values(PROGRESS.pyq_status).filter(s => s === "solved").length;
  document.getElementById("pyqsSolvedTop").textContent = solvedCount;

  const bar = document.getElementById("overallHourBar");
  const pct = Math.min(100, (hrs / 132) * 100);
  if (bar) bar.style.width = `${pct.toFixed(1)}%`;

  const remHrs = Math.max(0, 132 - hrs).toFixed(1);
  const cap = document.getElementById("hourSummaryCaption");
  if (cap) cap.textContent = `${hrs.toFixed(1)}h logged • ${remHrs}h remaining in your 132h budget (${prepDaysLeft} prep days × 3h max = ${(prepDaysLeft*3)}h capacity)`;
}

window.addQuickHours = function(delta) {
  PROGRESS.hours_logged = Math.max(0, Math.round((Number(PROGRESS.hours_logged || 0) + delta) * 10) / 10);
  if (!PROGRESS.day_hours || typeof PROGRESS.day_hours !== "object") PROGRESS.day_hours = {};
  const todayStr = getLocalDateStr();
  PROGRESS.day_hours[todayStr] = Math.max(0, Math.round((Number(PROGRESS.day_hours[todayStr] || 0) + delta) * 10) / 10);
  persistProgress();
  updateTopbar();
  renderDashboard();
};

function setupTimers() {
  const toggleBtn = document.getElementById("timerToggleBtn");
  const disp = document.getElementById("studyTimerDisplay");

  function fmt(sec) {
    const h = String(Math.floor(sec / 3600)).padStart(2, "0");
    const m = String(Math.floor((sec % 3600) / 60)).padStart(2, "0");
    const s = String(sec % 60).padStart(2, "0");
    return `${h}:${m}:${s}`;
  }

  function saveTimerState() {
    try {
      localStorage.setItem(TIMER_STORAGE_KEY, JSON.stringify(studyTimerState));
    } catch {}
  }

  function loadTimerState() {
    try {
      const raw = localStorage.getItem(TIMER_STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        studyTimerState = {
          accumulatedSec: Math.max(0, Number(parsed.accumulatedSec || 0)),
          runningSinceMs: parsed.runningSinceMs ? Number(parsed.runningSinceMs) : null,
        };
      }
    } catch {}
  }

  function getLiveStudySec() {
    let total = studyTimerState.accumulatedSec;
    if (studyTimerState.runningSinceMs) {
      total += Math.max(0, Math.floor((Date.now() - studyTimerState.runningSinceMs) / 1000));
    }
    return total;
  }

  function settleHoursAndRender() {
    const total = getLiveStudySec();
    if (total >= 3600) {
      const completedHours = Math.floor(total / 3600);
      studyTimerState.accumulatedSec = total % 3600;
      if (studyTimerState.runningSinceMs) {
        studyTimerState.runningSinceMs = Date.now();
      }
      saveTimerState();
      addQuickHours(completedHours);
    }
    disp.textContent = fmt(getLiveStudySec());
  }

  function startStudyInterval() {
    if (studyTimerInterval) clearInterval(studyTimerInterval);
    studyTimerInterval = setInterval(settleHoursAndRender, 1000);
    toggleBtn.textContent = "Pause";
  }

  loadTimerState();
  settleHoursAndRender();
  if (studyTimerState.runningSinceMs) {
    startStudyInterval();
  } else if (studyTimerState.accumulatedSec > 0) {
    toggleBtn.textContent = "Resume";
  }

  toggleBtn.addEventListener("click", () => {
    if (studyTimerState.runningSinceMs) {
      studyTimerState.accumulatedSec = getLiveStudySec();
      studyTimerState.runningSinceMs = null;
      saveTimerState();
      clearInterval(studyTimerInterval);
      studyTimerInterval = null;
      toggleBtn.textContent = "Resume";
      disp.textContent = fmt(studyTimerState.accumulatedSec);
    } else {
      studyTimerState.runningSinceMs = Date.now();
      saveTimerState();
      startStudyInterval();
    }
  });

  // Quick Mock timer
  const mockBtn = document.getElementById("mockTimerBtn");
  const mockReset = document.getElementById("mockResetBtn");
  const mockTxt = document.getElementById("mockTimerText");
  mockBtn.addEventListener("click", () => {
    if (mockTimerInterval) {
      clearInterval(mockTimerInterval);
      mockTimerInterval = null;
      mockBtn.textContent = "Resume Timer";
    } else {
      mockTimerInterval = setInterval(() => {
        if (mockSecondsLeft > 0) mockSecondsLeft--;
        mockTxt.textContent = fmt(mockSecondsLeft);
      }, 1000);
      mockBtn.textContent = "Pause Timer";
    }
  });
  mockReset.addEventListener("click", () => {
    clearInterval(mockTimerInterval);
    mockTimerInterval = null;
    mockSecondsLeft = 3 * 3600;
    mockTxt.textContent = "03:00:00";
    mockBtn.textContent = "Start 3h Timer";
  });
}

function renderTodayMission(todayStr) {
  const el = document.getElementById("todayMissionCard");
  if (!el || !SCHEDULE.length) return;
  let dayObj = SCHEDULE.find(d => d.date === todayStr);
  let contextLabel = "Today's Scheduled Plan";
  if (!dayObj) {
    if (todayStr < SCHEDULE[0].date) {
      dayObj = SCHEDULE[0];
      contextLabel = "Upcoming Day 1 Plan";
    } else {
      dayObj = SCHEDULE[SCHEDULE.length - 1];
      contextLabel = "Final Exam-Ready Plan";
    }
  }
  const todayHours = Number((PROGRESS.day_hours || {})[todayStr] || 0);
  const expectedCumHours = dayObj.day * 3;
  const totalLogged = Number(PROGRESS.hours_logged || 0);
  const paceDiff = Math.round((totalLogged - expectedCumHours) * 10) / 10;
  const paceBadge = paceDiff >= 0
    ? `<span class="badge badge-success">On / Ahead of Pace (+${paceDiff.toFixed(1)}h)</span>`
    : `<span class="badge badge-danger">Behind Schedule (${paceDiff.toFixed(1)}h vs ${expectedCumHours}h expected)</span>`;
  const dayKey = `day_${dayObj.day}`;
  const dayDone = !!PROGRESS.day_completed[dayKey];
  const topicBtns = (dayObj.topic_ids || []).map(tid => {
    const t = TOPIC_MAP[tid];
    if (!t) return "";
    const st = PROGRESS.topic_status[tid] || "not_started";
    const icon = st === "completed" ? "✅" : st === "in_progress" ? "🟡" : "⬜";
    return `<span class="topic-pill" onclick="openTopic('${tid}')">${icon} ${escapeHtml(t.title.split("(")[0].trim())}</span>`;
  }).join("");

  el.innerHTML = `
    <div class="card-header">
      <div>
        <h2>🎯 ${contextLabel}: Day ${dayObj.day} (${dayObj.date}) — ${escapeHtml(dayObj.title)}</h2>
        <p class="muted" style="margin-top:4px;">${escapeHtml(dayObj.phase)} • Today's logged time: <strong>${todayHours.toFixed(1)}h / ${dayObj.hours}h</strong></p>
      </div>
      <div class="btn-row">
        ${paceBadge}
        <label class="btn btn-sm ${dayDone ? "btn-success" : "btn-ghost"}" style="cursor:pointer;">
          <input type="checkbox" ${dayDone ? "checked" : ""} onchange="toggleDayDone(${dayObj.day}, this.checked)" style="margin-right:5px;" />
          ${dayDone ? "Day Completed ✓" : "Mark Day Done"}
        </label>
        <button class="btn btn-sm btn-accent" onclick="launchMockExam()">📝 Take Full 65-Q Mock CBT</button>
      </div>
    </div>
    ${topicBtns ? `<div class="btn-row">${topicBtns}</div>` : `<p class="muted">Focus on full-length Mock CBT / Vault revision today.</p>`}
  `;
}

function renderDashboard() {
  const todayStr = getLocalDateStr();
  renderTodayMission(todayStr);

  const doneTopics = TOPICS.filter(t => PROGRESS.topic_status[t.id] === "completed").length;
  const tier1Topics = TOPICS.filter(t => t.tier === "Tier 1");
  const tier1Done = tier1Topics.filter(t => PROGRESS.topic_status[t.id] === "completed").length;
  const solvedTotal = Object.values(PROGRESS.pyq_status).filter(s => s === "solved").length;
  const bookmarked = Object.values(PROGRESS.pyq_status).filter(s => s === "bookmarked").length;
  const wrongCnt = Object.values(PROGRESS.pyq_status).filter(s => s === "wrong").length;
  const verifiedSolvedDone = Object.keys(SOLVED).filter(qid => PROGRESS.pyq_status[qid] === "solved").length;
  const aiCachedCount = Object.keys(AI_CACHE).length;
  const hrs = Number(PROGRESS.hours_logged || 0);
  const mockCount = (PROGRESS.mock_scores || []).length;
  const latestMock = mockCount ? PROGRESS.mock_scores[mockCount - 1] : null;

  document.getElementById("dashboardKpis").innerHTML = `
    <div class="kpi-card">
      <div class="kpi-title">Tier-1 Core Mastery</div>
      <div class="kpi-value">${tier1Done} / ${tier1Topics.length}</div>
      <div class="kpi-sub">Total syllabus: ${doneTopics} / ${TOPICS.length} topics</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-title">Solutions Ready</div>
      <div class="kpi-value">${Object.keys(SOLVED).length + aiCachedCount} / 390</div>
      <div class="kpi-sub">${verifiedSolvedDone}/${Object.keys(SOLVED).length} core done • ${aiCachedCount} AI cached • ${solvedTotal}/390 total</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-title">Hours Remaining</div>
      <div class="kpi-value">${Math.max(0, 132 - hrs).toFixed(1)}h</div>
      <div class="kpi-sub">${hrs.toFixed(1)}h logged • ${mockCount ? `Last Mock: ${latestMock.score.toFixed(2)}/${latestMock.maxGradedMarks}` : "0 Mocks taken yet"}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-title">Revision Queue</div>
      <div class="kpi-value">${bookmarked + wrongCnt}</div>
      <div class="kpi-sub">${bookmarked} bookmarked • ${wrongCnt} missed attempts</div>
    </div>
  `;

  // Deadlines sorted by deadline_day (using local IST date)
  const nowStr = todayStr;
  const sortedDeadlines = [...TOPICS].sort((a, b) => a.deadline_day - b.deadline_day);
  const dlHtml = sortedDeadlines.map(t => {
    const st = PROGRESS.topic_status[t.id] || "not_started";
    let statusBadge = `<span class="badge badge-info">Due ${t.deadline_date}</span>`;
    if (st === "completed") {
      statusBadge = `<span class="badge badge-success">Done ✓</span>`;
    } else if (nowStr > t.deadline_date) {
      statusBadge = `<span class="badge badge-danger">Overdue (${t.deadline_date})</span>`;
    } else if (st === "in_progress") {
      statusBadge = `<span class="badge badge-warn">In Progress • Due ${t.deadline_date}</span>`;
    }
    return `
      <div class="deadline-item" onclick="openTopic('${t.id}')">
        <div>
          <div style="font-weight:600;font-size:0.86rem;">${escapeHtml(t.title)}</div>
          <div class="muted" style="font-size:0.75rem;">${escapeHtml(t.section_name)} • Day ${t.deadline_day} • ${t.allocated_hours}h • ${t.pyq_stats.total_marks}m in 6 papers</div>
        </div>
        ${statusBadge}
      </div>
    `;
  }).join("");
  document.getElementById("deadlineList").innerHTML = dlHtml;

  // Section chart from real 3-year data
  const secAgg = {};
  TOPICS.forEach(t => {
    if (!secAgg[t.section_id]) {
      secAgg[t.section_id] = { id: t.section_id, name: t.section_name, marks: 0, qs: 0, done: 0, total: 0 };
    }
    secAgg[t.section_id].marks += t.pyq_stats.total_marks;
    secAgg[t.section_id].qs += t.pyq_stats.total_qs;
    secAgg[t.section_id].total += 1;
    if (PROGRESS.topic_status[t.id] === "completed") secAgg[t.section_id].done += 1;
  });
  const secList = Object.values(secAgg).sort((a, b) => b.marks - a.marks);
  const maxMarks = secList[0]?.marks || 90;
  document.getElementById("sectionChart").innerHTML = secList.map(s => {
    const avg = (s.marks / 6).toFixed(1);
    const pct = (s.marks / maxMarks) * 100;
    return `
      <div class="sec-bar-row" onclick="jumpToSection('${s.id}')" title="${s.done}/${s.total} topics done">
        <div style="font-size:0.8rem;font-weight:600;">${escapeHtml(s.name)}</div>
        <div class="sec-bar-track"><div class="sec-bar-fill" style="width:${pct.toFixed(1)}%"></div></div>
        <div class="text-accent" style="font-size:0.78rem;text-align:right;"><strong>${avg}</strong> m/yr</div>
      </div>
    `;
  }).join("");
}

window.toggleTopicSidebar = function(forceCollapsed = null) {
  const layout = document.getElementById("topicLayout");
  const btn = document.getElementById("topicSidebarToggleBtn");
  if (!layout || !btn) return;
  const collapse = forceCollapsed === null ? !layout.classList.contains("sidebar-collapsed") : forceCollapsed;
  layout.classList.toggle("sidebar-collapsed", collapse);
  btn.textContent = collapse ? "▶" : "◀";
  btn.title = collapse ? "Show Topics Sidebar" : "Push Topics Sidebar Aside";
};

window.jumpToSection = function(secId) {
  document.getElementById("topicSectionFilter").value = secId;
  renderTopicSidebar();
  const first = TOPICS.find(t => t.section_id === secId);
  if (first) openTopic(first.id);
};

window.openTopic = function(tid) {
  unlockedTopicId = null;
  CURRENT_TOPIC_ID = tid;
  PROGRESS.last_topic_id = tid;
  persistProgress();
  switchTab("topics");
  renderTopicSidebar();
  toggleTopicSidebar(true);
};

function renderTopicSidebar() {
  const q = document.getElementById("topicSearchInput").value.toLowerCase().trim();
  const sec = document.getElementById("topicSectionFilter").value;
  const tier = document.getElementById("topicTierFilter").value;
  const stFilter = document.getElementById("topicStatusFilter").value;

  const filtered = TOPICS.filter(t => {
    if (sec !== "all" && t.section_id !== sec) return false;
    if (tier !== "all" && t.tier !== tier) return false;
    const st = PROGRESS.topic_status[t.id] || "not_started";
    if (stFilter === "completed" && st !== "completed") return false;
    if (stFilter === "pending" && st === "completed") return false;
    if (q && !(`${t.title} ${t.section_name} ${t.id}`).toLowerCase().includes(q)) return false;
    return true;
  });

  document.getElementById("topicListSidebar").innerHTML = filtered.map(t => {
    const st = PROGRESS.topic_status[t.id] || "not_started";
    const icon = st === "completed" ? "✅" : st === "in_progress" ? "🟡" : "⬜";
    const activeClass = t.id === CURRENT_TOPIC_ID ? "active" : "";
    return `
      <div class="topic-nav-item ${activeClass}" onclick="openTopic('${t.id}')">
        <div class="topic-nav-top">
          <span>${escapeHtml(t.section_name)}</span>
          <span>${icon} ${t.tier}</span>
        </div>
        <div class="topic-nav-title">${escapeHtml(t.title)}</div>
        <div class="topic-nav-meta">
          <span>Due: ${t.deadline_date} (D${t.deadline_day})</span>
          <span>${t.pyq_stats.total_qs} PYQs • ${t.allocated_hours}h</span>
        </div>
      </div>
    `;
  }).join("") || `<p class="muted">No topics match filters.</p>`;
}

function renderTopicWorkspace(tid) {
  const t = TOPIC_MAP[tid];
  if (!t) return;
  const st = PROGRESS.topic_status[tid] || "not_started";

  const prereqHtml = t.prerequisites.length ? `
    <div class="card hover-card">
      <div class="card-header">
        <h3>🧩 Supporting Prerequisites (Read First Only If Needed)</h3>
        <span class="badge badge-warn">Foundation</span>
      </div>
      ${t.prerequisites.map(p => `
        <div class="prereq-box">
          <strong>${escapeHtml(p.title)}</strong>
          <p class="muted text-warn-soft" style="margin-top:4px;">${formatCodeText(p.explanation)}</p>
        </div>
      `).join("")}
    </div>
  ` : "";

  const conceptsHtml = `
    <div class="card hover-card">
      <div class="card-header">
        <h3>📘 Core Concept Explanation &amp; Formula Sheet</h3>
        <span class="badge badge-info">GATE 2027 Syllabus</span>
      </div>
      ${t.concepts.map(c => `
        <div class="concept-block">
          <h4>${escapeHtml(c.heading)}</h4>
          <ul>${c.points.map(pt => `<li>${formatCodeText(pt)}</li>`).join("")}</ul>
          ${c.formulas.length ? `<div class="formula-list">${c.formulas.map(fm => `<div class="formula-pill">${escapeHtml(fm)}</div>`).join("")}</div>` : ""}
        </div>
      `).join("")}
    </div>
  `;

  const tricksHtml = `
    <div class="card hover-card">
      <div class="card-header">
        <h3>⚡ GATE Tricks, Shortcuts &amp; Trap Warnings</h3>
        <span class="badge badge-success">Speed + Accuracy</span>
      </div>
      <div class="trick-grid">
        ${t.tricks.map(tr => `
          <div class="trick-card">
            <strong class="text-success">${escapeHtml(tr.title)}</strong>
            <p style="font-size:0.86rem;margin-top:5px;">${formatCodeText(tr.trick)}</p>
            <div class="trap-callout">${formatCodeText(tr.trap_warning)}</div>
          </div>
        `).join("")}
      </div>
    </div>
  `;

  const patternsHtml = `
    <div class="card hover-card">
      <div class="card-header">
        <h3>🎯 All Question Angles to Cover (Target: ${t.recommended_q_count} Questions)</h3>
        <span class="badge badge-tier1">${t.solved_ids.length} Verified Solved Below</span>
      </div>
      <p class="muted">Check off each pattern once you can solve it cleanly without hints:</p>
      <div class="pattern-checklist">
        ${t.patterns_to_cover.map((pat, idx) => {
          const key = `${tid}::${idx}`;
          const checked = !!PROGRESS.pattern_checks[key];
          return `
            <label class="pattern-item ${checked ? "checked" : ""}" onclick="togglePattern('${tid}', ${idx})">
              <input type="checkbox" ${checked ? "checked" : ""} onclick="event.stopPropagation(); togglePattern('${tid}', ${idx})" />
              <span>${escapeHtml(pat)}</span>
            </label>
          `;
        }).join("")}
      </div>
    </div>
  `;

  const answeredIds = t.pyq_ids.filter(qid => !!getSolution(qid));
  const unansweredCount = Math.max(0, t.pyq_ids.length - answeredIds.length);
  const solvedCardsHtml = answeredIds.map(qid => renderQuestionCard(qid, true)).join("");
  const patTotal = Math.max(1, (t.patterns_to_cover || []).length);
  const patChecked = (t.patterns_to_cover || []).filter((_, idx) => !!PROGRESS.pattern_checks[`${tid}::${idx}`]).length;
  const pyqMasteredInTopic = t.pyq_ids.filter(qid => PROGRESS.pyq_status[qid] === "solved").length;
  const pyqTotalInTopic = Math.max(1, t.pyq_ids.length);
  const readinessPct = Math.round(((patChecked / patTotal) * 0.4 + (pyqMasteredInTopic / pyqTotalInTopic) * 0.6) * 100);
  const topicAiNotesHtml = renderSavedAiNotesSection(`topic:${tid}`, null, tid, "Topic AI Q&A Notes");
  const needsGate = unlockedTopicId !== tid;
  const isCompleted = st === "completed";
  const isInProgress = st === "in_progress";
  const curIdx = TOPICS.findIndex(x => x.id === tid);
  const nextTopic = curIdx >= 0 && curIdx + 1 < TOPICS.length ? TOPICS[curIdx + 1] : null;

  const finishHtml = `
    <div class="finish-topic-card hover-card">
      <div>
        <h3 style="font-size:1.05rem;">${isCompleted ? "✅ Topic Completed!" : "🏁 Ready to Wrap Up This Topic?"}</h3>
        <p class="muted" style="margin-top:4px;">${isCompleted
          ? "Great job! You marked this topic as completed. Move on to the next topic or review anytime."
          : "Once you've reviewed the concepts, tricks, and solved PYQs above, click Finish to mark it Completed."}</p>
      </div>
      <div class="btn-row">
        ${isCompleted
          ? `<button class="btn btn-sm btn-ghost" onclick="setTopicStatus('${tid}', 'in_progress')">Reopen (In Progress)</button>
             ${nextTopic ? `<button class="btn btn-accent" onclick="openTopic('${nextTopic.id}')">Next Topic: ${escapeHtml(nextTopic.title.split("(")[0].trim())} →</button>` : ""}`
          : `<button class="btn btn-success" style="padding:11px 22px;font-size:0.95rem;" onclick="finishCurrentTopic('${tid}')">🏁 Finish &amp; Mark Completed ✓</button>`}
      </div>
    </div>
  `;

  const gateSubtitle = isCompleted
    ? `Status: <strong>Completed ✅</strong> • You finished this topic earlier. <strong>Want to continue reviewing it?</strong>`
    : isInProgress
      ? `Status: <strong>In Progress 🟡</strong> • You stepped out of this topic. <strong>Want to continue where you left off?</strong>`
      : `Budget: <strong>${t.allocated_hours}h</strong> • ${t.pyq_stats.total_marks} marks in 6 PYQ papers • ${answeredIds.length} solved PYQs ready inside.`;
  const gateBtnText = isCompleted
    ? "🔁 Continue / Review Topic"
    : isInProgress
      ? "▶ Want to Continue? Resume"
      : "🚀 Start Topic";

  const startOverlayHtml = needsGate ? `
    <div class="topic-start-overlay" id="topicStartOverlay">
      <div class="topic-start-card">
        <div class="btn-row" style="justify-content:center;margin-bottom:10px;">
          <span class="badge ${t.tier === "Tier 1" ? "badge-tier1" : "badge-tier2"}">${t.tier}</span>
          <span class="badge badge-warn">Due: ${t.deadline_date} (Day ${t.deadline_day})</span>
          <span class="badge badge-info">${escapeHtml(t.section_name)}</span>
        </div>
        <h2 style="font-size:1.35rem;margin-bottom:8px;">${escapeHtml(t.title)}</h2>
        <p class="muted" style="margin-bottom:16px;">${gateSubtitle}</p>
        <div class="btn-row" style="justify-content:center;">
          <button class="btn btn-accent topic-start-btn" onclick="startCurrentTopic('${tid}')">${gateBtnText}</button>
          <button class="btn btn-ghost" onclick="toggleTopicSidebar(false)">Browse Other Topics</button>
        </div>
      </div>
    </div>
  ` : "";

  document.getElementById("topicWorkspace").innerHTML = `
    ${startOverlayHtml}
    <div class="topic-workspace-content ${needsGate ? "is-blurred" : ""}">
      <div class="topic-hero">
        <div class="hero-top">
          <div>
            <div class="btn-row" style="margin-bottom:6px;">
              <span class="badge ${t.tier === "Tier 1" ? "badge-tier1" : "badge-tier2"}">${t.tier}</span>
              <span class="badge badge-warn">Complete Before: ${t.deadline_date} (Day ${t.deadline_day})</span>
              <span class="badge badge-info">${escapeHtml(t.section_name)}</span>
            </div>
            <h2 style="font-size:1.35rem;">${escapeHtml(t.title)}</h2>
          </div>

          <div class="btn-row">
            <button class="btn btn-sm btn-ai" onclick="openAiChat(null, '${tid}')">🤖 Ask AI about Topic</button>
            <select class="select" style="width:auto;" onchange="setTopicStatus('${tid}', this.value)">
              <option value="not_started" ${st === "not_started" ? "selected" : ""}>⬜ Not Started</option>
              <option value="in_progress" ${st === "in_progress" ? "selected" : ""}>🟡 In Progress</option>
              <option value="completed" ${st === "completed" ? "selected" : ""}>✅ Completed</option>
            </select>
          </div>
        </div>

        <div class="hero-stats">
          <div class="stat-chip">⏱️ Budget: <strong>${t.allocated_hours}h</strong></div>
          <div class="stat-chip">📊 3-Yr PYQs: <strong>${t.pyq_stats.total_qs} Qs</strong> (${t.pyq_stats.m1_count}×1m, ${t.pyq_stats.m2_count}×2m)</div>
          <div class="stat-chip">🏆 Weightage: <strong>${t.pyq_stats.total_marks} marks</strong> across ${t.pyq_stats.papers_appeared}/6 papers (~${t.pyq_stats.avg_marks_per_paper} m/paper)</div>
          <div class="stat-chip">🎯 Readiness: <strong>${readinessPct}%</strong> (${patChecked}/${patTotal} patterns • ${pyqMasteredInTopic}/${t.pyq_ids.length} PYQs)</div>
        </div>
        <div class="readiness-bar-wrap" title="Topic Readiness: 40% pattern checklist + 60% PYQs mastered">
          <div class="readiness-bar-fill" style="width:${readinessPct}%"></div>
        </div>
      </div>

      ${prereqHtml}
      ${conceptsHtml}
      ${tricksHtml}
      ${patternsHtml}

      <div class="card">
        <div class="card-header">
          <div>
            <h3>📝 Solved Pattern-Coverage Practice Set (${answeredIds.length} Answered PYQs)</h3>
            ${unansweredCount > 0 ? `<div class="muted" style="font-size:0.78rem;margin-top:3px;">${unansweredCount} more PYQs in this topic are in the 390-PYQ Explorer — solve them with Gemini AI to add them here permanently.</div>` : ""}
          </div>
          <div class="btn-row">
            ${unansweredCount > 0 ? `<button class="btn btn-sm btn-ai" id="solveTopicAiBtn_${tid}" onclick="solveRemainingInTopic('${tid}')">✨ Solve ${unansweredCount} More with AI</button>` : ""}
            <span class="badge badge-success">Try Yourself → Check → Trick → Step-by-Step Solution</span>
          </div>
        </div>
        <div id="topicAiBatchStatus_${tid}" class="muted" style="font-size:0.8rem;"></div>
        <div class="mt-12">${solvedCardsHtml}</div>
      </div>

      ${topicAiNotesHtml}

      ${finishHtml}
    </div>
  `;
}

function getSolution(qid) {
  return SOLVED[qid] || AI_CACHE[qid] || null;
}

function renderQuestionCard(qid, showInteractiveSolve) {
  const q = PYQ_MAP[qid];
  const sol = getSolution(qid);
  const isAiSol = !SOLVED[qid] && !!AI_CACHE[qid];
  if (!q) return "";
  const st = PROGRESS.pyq_status[qid] || "";
  const attempt = PROGRESS.pyq_attempts[qid];
  const note = PROGRESS.pyq_notes[qid] || "";

  const ctxKey = getContextKey(qid, null);
  const savedThread = AI_CHATS[ctxKey];
  const savedExchangeCount = savedThread?.messages ? Math.floor(savedThread.messages.length / 2) : 0;
  const savedAiBtn = savedExchangeCount > 0
    ? `<button class="btn btn-sm btn-ghost" onclick="toggleReveal('qainotes_${qid}')">🤖 Saved AI (${savedExchangeCount})</button>`
    : "";
  const savedAiInline = renderSavedAiInlineCard(qid, q.topic_id);

  let solveBlock = "";
  if (sol && (showInteractiveSolve || isAiSol)) {
    let inputControl = "";
    if (q.type === "NAT") {
      const prevVal = attempt ? escapeHtml(attempt.userAnswer) : "";
      inputControl = `
        <div class="nat-row">
          <input type="text" class="input" id="nat_${qid}" placeholder="Enter numeric answer..." value="${prevVal}" />
          <button class="btn btn-accent btn-sm" onclick="checkQuestion('${qid}')">Check</button>
        </div>`;
    } else {
      const isMSQ = Array.isArray(sol.answer) || q.type === "MSQ";
      const prevSel = userSelections[qid] || new Set(attempt ? [].concat(attempt.userAnswer) : []);
      userSelections[qid] = prevSel;
      const optMap = sol.options || { A: "Option A", B: "Option B", C: "Option C", D: "Option D" };
      inputControl = `
        <div class="q-options-grid">
          ${Object.entries(optMap).map(([optKey, optText]) => {
            const selected = prevSel.has(optKey) ? "selected" : "";
            return `<button class="opt-btn ${selected}" id="opt_${qid}_${optKey}" onclick="toggleOption('${qid}', '${optKey}', ${isMSQ})">
              <strong>(${optKey})</strong> ${escapeHtml(optText)}
            </button>`;
          }).join("")}
        </div>
        <button class="btn btn-accent btn-sm" onclick="checkQuestion('${qid}')">Check Answer ${isMSQ ? "(MSQ: select all true)" : ""}</button>
      `;
    }

    const fbHtml = attempt ? (attempt.isCorrect
      ? `<div class="feedback-banner feedback-ok">✓ Correct! Verified Answer: ${Array.isArray(sol.answer) ? sol.answer.join(", ") : sol.answer}</div>`
      : `<div class="feedback-banner feedback-bad">✗ Your answer (${escapeHtml(attempt.userAnswer)}) did not match. Expected: ${Array.isArray(sol.answer) ? sol.answer.join(", ") : sol.answer}</div>`) : "";

    const revealByDefault = isAiSol ? "" : "hidden";
    const splitByDefault = isAiSol ? "is-split" : "";
    return `
    <div class="q-card ${splitByDefault}" id="qcard_${qid}">
      <div class="q-header">
        <div class="btn-row">
          <strong>${qid.replace(/_/g, " ")}</strong>
          <span class="badge badge-info">${q.marks} Mark${q.marks > 1 ? "s" : ""}</span>
          <span class="badge ${q.type === "MSQ" ? "badge-warn" : q.type === "NAT" ? "badge-tier2" : "badge-tier1"}">${q.type}</span>
          ${st === "solved" ? `<span class="badge badge-success">Mastered ✓</span>` : st === "bookmarked" ? `<span class="badge badge-warn">Bookmarked ★</span>` : st === "wrong" ? `<span class="badge badge-danger">Needs Review</span>` : ""}
        </div>
        <div class="btn-row">
          <button class="btn btn-sm ${st === "solved" ? "btn-success" : "btn-ghost"}" onclick="setPyqStatus('${qid}', '${st === "solved" ? "" : "solved"}')">✓ Mastered</button>
          <button class="btn btn-sm ${st === "bookmarked" ? "btn-accent" : "btn-ghost"}" onclick="setPyqStatus('${qid}', '${st === "bookmarked" ? "" : "bookmarked"}')">★ Revise</button>
        </div>
      </div>

      <div class="q-split-grid">
        <div class="q-left-pane">
          <div class="q-img-wrap" onclick="openImgModal('${q.image}')" title="Click to zoom original PDF crop">
            <img src="${q.image}" loading="lazy" alt="${qid}" />
          </div>

          <div class="mt-12">
            <div class="btn-row" style="margin-bottom:8px;">
              <span class="badge badge-tier2">Pattern: ${escapeHtml(sol.pattern)}</span>
              ${isAiSol ? `<span class="badge badge-info">✨ Gemini AI (${escapeHtml(sol.model || "cached")})</span>` : `<span class="badge badge-success">✓ Core Verified</span>`}
            </div>
            ${inputControl}
            <div id="fb_${qid}">${fbHtml}</div>
            <div class="btn-row mt-12">
              <button class="btn btn-sm btn-ghost" onclick="toggleQuestionPane('${qid}', 'hint')">💡 Show Trick / Hint</button>
              <button class="btn btn-sm btn-ghost" onclick="toggleQuestionPane('${qid}', 'sol')">📖 ${isAiSol ? "Toggle AI Solution" : "Show Step-by-Step Solution"}</button>
              <button class="btn btn-sm btn-ai" onclick="openAiChat('${qid}', '${q.topic_id}')">🤖 Ask AI</button>
              ${savedAiBtn}
              ${isAiSol ? `<button class="btn btn-sm btn-ghost" id="aisolve_${qid}" onclick="fetchAiSolution('${qid}', true)">🔄 Regenerate</button>` : ""}
            </div>
          </div>

          <div class="mt-12">
            <input type="text" class="input" placeholder="Personal note / mistake reminder for ${qid}..." value="${escapeHtml(note)}" onchange="savePyqNote('${qid}', this.value)" />
          </div>
          ${savedAiInline}
        </div>

        <div class="q-right-pane">
          <div class="q-split-bar">
            <span class="muted" style="font-size:0.78rem;font-weight:700;">Solution &amp; Trick View</span>
            <button class="q-split-close" onclick="closeQuestionSplit('${qid}')" title="Exit split view" aria-label="Exit split view">✕</button>
          </div>
          <div id="hint_${qid}" class="hint-box hidden">
            <strong>Shortcut / Trick:</strong> ${formatCodeText(sol.trick)}
          </div>
          <div id="sol_${qid}" class="solution-box ${revealByDefault}">
            <strong>${isAiSol ? "Gemini Answer" : "Verified Answer"}: ${Array.isArray(sol.answer) ? sol.answer.join(", ") : escapeHtml(sol.answer)}</strong>
            <ol class="mt-12">${sol.solution_steps.map(s => `<li>${formatCodeText(s)}</li>`).join("")}</ol>
          </div>
        </div>
      </div>
    </div>
  `;
  } else if (sol) {
    solveBlock = `
      <div class="q-split-grid">
        <div class="q-left-pane">
          <div class="q-img-wrap" onclick="openImgModal('${q.image}')" title="Click to zoom original PDF crop">
            <img src="${q.image}" loading="lazy" alt="${qid}" />
          </div>
          <div class="btn-row mt-12">
            <button class="btn btn-sm btn-ghost" onclick="toggleQuestionPane('${qid}', 'hint')">💡 Trick</button>
            <button class="btn btn-sm btn-ghost" onclick="toggleQuestionPane('${qid}', 'sol')">📖 Solution (Ans: ${Array.isArray(sol.answer) ? sol.answer.join(",") : escapeHtml(sol.answer)})</button>
            <button class="btn btn-sm btn-ai" onclick="openAiChat('${qid}', '${q.topic_id}')">🤖 Ask AI</button>
            ${savedAiBtn}
          </div>
          <div class="mt-12">
            <input type="text" class="input" placeholder="Personal note / mistake reminder for ${qid}..." value="${escapeHtml(note)}" onchange="savePyqNote('${qid}', this.value)" />
          </div>
          ${savedAiInline}
        </div>
        <div class="q-right-pane">
          <div class="q-split-bar">
            <span class="muted" style="font-size:0.78rem;font-weight:700;">Solution &amp; Trick View</span>
            <button class="q-split-close" onclick="closeQuestionSplit('${qid}')" title="Exit split view" aria-label="Exit split view">✕</button>
          </div>
          <div id="hint_${qid}" class="hint-box hidden">${formatCodeText(sol.trick)}</div>
          <div id="sol_${qid}" class="solution-box hidden"><ol>${sol.solution_steps.map(s => `<li>${formatCodeText(s)}</li>`).join("")}</ol></div>
        </div>
      </div>
    `;
  } else {
    solveBlock = `
      <div class="q-img-wrap" onclick="openImgModal('${q.image}')" title="Click to zoom original PDF crop">
        <img src="${q.image}" loading="lazy" alt="${qid}" />
      </div>
      <div class="mt-12">
        <div class="btn-row">
          <button class="btn btn-sm btn-ai" id="aisolve_${qid}" onclick="fetchAiSolution('${qid}', false)">✨ See Solution (Gemini AI)</button>
          <button class="btn btn-sm btn-ghost" onclick="openAiChat('${qid}', '${q.topic_id}')">🤖 Ask AI</button>
          ${savedAiBtn}
        </div>
        <div id="ai_status_${qid}" class="muted mt-6" style="font-size:0.8rem;"></div>
      </div>
      <div class="mt-12">
        <input type="text" class="input" placeholder="Personal note / mistake reminder for ${qid}..." value="${escapeHtml(note)}" onchange="savePyqNote('${qid}', this.value)" />
      </div>
      ${savedAiInline}
    `;
  }

  return `
    <div class="q-card" id="qcard_${qid}">
      <div class="q-header">
        <div class="btn-row">
          <strong>${qid.replace(/_/g, " ")}</strong>
          <span class="badge badge-info">${q.marks} Mark${q.marks > 1 ? "s" : ""}</span>
          <span class="badge ${q.type === "MSQ" ? "badge-warn" : q.type === "NAT" ? "badge-tier2" : "badge-tier1"}">${q.type}</span>
          ${st === "solved" ? `<span class="badge badge-success">Mastered ✓</span>` : st === "bookmarked" ? `<span class="badge badge-warn">Bookmarked ★</span>` : st === "wrong" ? `<span class="badge badge-danger">Needs Review</span>` : ""}
        </div>
        <div class="btn-row">
          <button class="btn btn-sm ${st === "solved" ? "btn-success" : "btn-ghost"}" onclick="setPyqStatus('${qid}', '${st === "solved" ? "" : "solved"}')">✓ Mastered</button>
          <button class="btn btn-sm ${st === "bookmarked" ? "btn-accent" : "btn-ghost"}" onclick="setPyqStatus('${qid}', '${st === "bookmarked" ? "" : "bookmarked"}')">★ Revise</button>
        </div>
      </div>
      ${solveBlock}
    </div>
  `;
}

window.toggleOption = function(qid, optKey, isMSQ) {
  if (!userSelections[qid]) userSelections[qid] = new Set();
  const sel = userSelections[qid];
  if (isMSQ) {
    if (sel.has(optKey)) sel.delete(optKey);
    else sel.add(optKey);
  } else {
    sel.clear();
    sel.add(optKey);
  }
  document.querySelectorAll(`[id^="opt_${qid}_"]`).forEach(btn => {
    const k = btn.id.split("_").pop();
    btn.classList.toggle("selected", sel.has(k));
  });
};

function evaluateAnswerMatch(q, sol, rawInputOrSet) {
  if (!q || !sol) return { graded: false, isCorrect: false, userAnswer: "" };
  if (q.type === "NAT") {
    const userAnswer = String(rawInputOrSet ?? "").trim();
    if (!userAnswer) return { graded: true, isCorrect: false, userAnswer: "", unattempted: true };
    const uNum = Number(userAnswer);
    const expStr = String(sol.answer ?? "").trim();
    const rangeMatch = /^(-?\d+(?:\.\d+)?)\s*(?:to|-)\s*(-?\d+(?:\.\d+)?)$/i.exec(expStr);
    let isCorrect = false;
    if (rangeMatch && !Number.isNaN(uNum)) {
      const lo = Math.min(Number(rangeMatch[1]), Number(rangeMatch[2]));
      const hi = Math.max(Number(rangeMatch[1]), Number(rangeMatch[2]));
      isCorrect = uNum >= lo - 0.005 && uNum <= hi + 0.005;
    } else {
      const aNum = Number(expStr);
      if (!Number.isNaN(uNum) && !Number.isNaN(aNum)) {
        isCorrect = Math.abs(uNum - aNum) <= 0.02;
      } else {
        isCorrect = userAnswer.toLowerCase() === expStr.toLowerCase();
      }
    }
    return { graded: true, isCorrect, userAnswer };
  }
  const sel = rawInputOrSet instanceof Set
    ? Array.from(rawInputOrSet).sort()
    : Array.isArray(rawInputOrSet)
      ? [...rawInputOrSet].sort()
      : String(rawInputOrSet || "").split(",").map(s => s.trim()).filter(Boolean).sort();
  if (!sel.length) return { graded: true, isCorrect: false, userAnswer: "", unattempted: true };
  const userAnswer = sel.join(",");
  const expected = (Array.isArray(sol.answer) ? sol.answer : [sol.answer]).map(x => String(x).trim()).sort();
  const isCorrect = sel.length === expected.length && sel.every((v, i) => v === expected[i]);
  return { graded: true, isCorrect, userAnswer };
}

function refreshQuestionCardPreservingSplit(qid, showInteractiveSolve = true) {
  const card = document.getElementById(`qcard_${qid}`);
  if (!card) return;
  const hintVisible = !document.getElementById(`hint_${qid}`)?.classList.contains("hidden");
  const solVisible = !document.getElementById(`sol_${qid}`)?.classList.contains("hidden");
  const q = PYQ_MAP[qid];
  const interactive = showInteractiveSolve && !!getSolution(qid);
  card.outerHTML = renderQuestionCard(qid, interactive);
  if (hintVisible) document.getElementById(`hint_${qid}`)?.classList.remove("hidden");
  if (solVisible) document.getElementById(`sol_${qid}`)?.classList.remove("hidden");
  if (hintVisible || solVisible) document.getElementById(`qcard_${qid}`)?.classList.add("is-split");
}

window.checkQuestion = function(qid) {
  const sol = getSolution(qid);
  const q = PYQ_MAP[qid];
  if (!sol || !q) return;

  const rawInput = q.type === "NAT"
    ? (document.getElementById(`nat_${qid}`)?.value || "")
    : (userSelections[qid] || new Set());
  const res = evaluateAnswerMatch(q, sol, rawInput);
  if (res.unattempted) return;

  PROGRESS.pyq_attempts[qid] = { userAnswer: res.userAnswer, isCorrect: res.isCorrect, timestamp: new Date().toISOString() };
  PROGRESS.pyq_status[qid] = res.isCorrect ? "solved" : "wrong";
  persistProgress();
  updateTopbar();
  refreshQuestionCardPreservingSplit(qid, true);
};

window.toggleReveal = function(id) {
  const el = document.getElementById(id);
  if (el) el.classList.toggle("hidden");
};

window.toggleQuestionPane = function(qid, kind) {
  const target = document.getElementById(`${kind}_${qid}`);
  if (target) target.classList.toggle("hidden");
  const hintVisible = !document.getElementById(`hint_${qid}`)?.classList.contains("hidden");
  const solVisible = !document.getElementById(`sol_${qid}`)?.classList.contains("hidden");
  const card = document.getElementById(`qcard_${qid}`);
  if (card) card.classList.toggle("is-split", hintVisible || solVisible);
};

window.closeQuestionSplit = function(qid) {
  document.getElementById(`hint_${qid}`)?.classList.add("hidden");
  document.getElementById(`sol_${qid}`)?.classList.add("hidden");
  document.getElementById(`qcard_${qid}`)?.classList.remove("is-split");
};

window.setTopicStatus = function(tid, status) {
  if (status === "not_started") unlockedTopicId = null;
  PROGRESS.topic_status[tid] = status;
  persistProgress();
  updateTopbar();
  renderTopicSidebar();
  renderTopicWorkspace(tid);
};

window.startCurrentTopic = function(tid) {
  unlockedTopicId = tid;
  if ((PROGRESS.topic_status[tid] || "not_started") === "not_started") {
    PROGRESS.topic_status[tid] = "in_progress";
    persistProgress();
  }
  updateTopbar();
  renderTopicSidebar();
  renderTopicWorkspace(tid);
  toggleTopicSidebar(true);
};

window.finishCurrentTopic = function(tid) {
  unlockedTopicId = tid;
  PROGRESS.topic_status[tid] = "completed";
  persistProgress();
  updateTopbar();
  renderTopicSidebar();
  renderTopicWorkspace(tid);
};

window.setTopicConfidence = function(tid, stars) {
  PROGRESS.topic_confidence[tid] = stars;
  persistProgress();
  renderTopicWorkspace(tid);
};

window.togglePattern = function(tid, idx) {
  const key = `${tid}::${idx}`;
  PROGRESS.pattern_checks[key] = !PROGRESS.pattern_checks[key];
  persistProgress();
  renderTopicWorkspace(tid);
};

window.setPyqStatus = function(qid, status) {
  if (!status) delete PROGRESS.pyq_status[qid];
  else PROGRESS.pyq_status[qid] = status;
  persistProgress();
  updateTopbar();
  const activeTab = document.querySelector(".nav-tab.active")?.dataset.tab;
  if (activeTab === "topics" || activeTab === "archive") {
    refreshQuestionCardPreservingSplit(qid, true);
  }
  if (activeTab === "vault") renderVault();
};

window.savePyqNote = function(qid, val) {
  PROGRESS.pyq_notes[qid] = val;
  persistProgress();
};

/* ROADMAP */
function renderRoadmap() {
  document.querySelectorAll(".phase-filter").forEach(btn => {
    btn.onclick = () => {
      ROADMAP_PHASE = btn.dataset.phase;
      document.querySelectorAll(".phase-filter").forEach(b => {
        b.classList.toggle("active", b === btn);
        b.classList.toggle("btn-accent", b === btn);
        b.classList.toggle("btn-ghost", b !== btn);
      });
      renderRoadmap();
    };
  });

  const filtered = SCHEDULE.filter(d => ROADMAP_PHASE === "all" || d.phase.startsWith(ROADMAP_PHASE));
  document.getElementById("roadmapGrid").innerHTML = filtered.map(d => {
    const key = `day_${d.day}`;
    const done = !!PROGRESS.day_completed[key];
    const topicPills = d.topic_ids.map(tid => {
      const t = TOPIC_MAP[tid];
      return t ? `<span class="topic-pill" onclick="openTopic('${tid}')">${escapeHtml(t.title.split("(")[0].trim())}</span>` : "";
    }).join("");
    const deadlinePills = d.deadlines.map(tid => {
      const t = TOPIC_MAP[tid];
      return t ? `<span class="badge badge-warn">⏰ Finish: ${escapeHtml(t.title.split("(")[0].trim())}</span>` : "";
    }).join(" ");

    return `
      <div class="day-card ${done ? "day-done" : ""}">
        <div>
          <div class="card-header" style="margin-bottom:6px;">
            <span class="badge badge-info">Day ${d.day} • ${d.date}</span>
            <label style="display:flex;align-items:center;gap:6px;cursor:pointer;font-size:0.8rem;">
              <input type="checkbox" ${done ? "checked" : ""} onchange="toggleDayDone(${d.day}, this.checked)" />
              <span>${done ? "Done ✓" : "Mark Done"}</span>
            </label>
          </div>
          <div class="text-accent" style="font-size:0.75rem;font-weight:700;">${escapeHtml(d.phase)} • ${d.hours}h</div>
          <h3 style="font-size:0.96rem;margin:4px 0 8px;">${escapeHtml(d.title)}</h3>
          <div>${topicPills}</div>
        </div>
        ${deadlinePills ? `<div class="btn-row">${deadlinePills}</div>` : ""}
      </div>
    `;
  }).join("");
}

window.toggleDayDone = function(dayNum, checked) {
  const key = `day_${dayNum}`;
  PROGRESS.day_completed[key] = checked;
  persistProgress();
  renderRoadmap();
};

/* FULL 390-PYQ ARCHIVE */
function setupArchiveFilters() {
  ["archSearch", "archYear", "archSet", "archSection", "archType", "archSolvedFilter"].forEach(id => {
    const resetAndRender = () => {
      ARCHIVE_LIMIT = 60;
      renderArchive();
    };
    document.getElementById(id).addEventListener("input", resetAndRender);
    document.getElementById(id).addEventListener("change", resetAndRender);
  });
}

function renderMockHistoryBar() {
  const bar = document.getElementById("mockHistoryBar");
  if (!bar) return;
  const scores = PROGRESS.mock_scores || [];
  if (!scores.length) {
    bar.innerHTML = `<div class="muted" style="font-size:0.8rem;">No full-paper Mock CBTs submitted yet. Pick a paper above and click <strong>📝 Start 65-Q GATE Mock CBT</strong> to simulate real exam conditions.</div>`;
    return;
  }
  bar.innerHTML = `
    <div class="text-accent" style="font-size:0.8rem;font-weight:700;margin-bottom:6px;">📊 Recent GATE Mock CBT Attempts:</div>
    <div class="mock-history-grid">
      ${[...scores].reverse().slice(0, 6).map(m => `
        <div class="mock-score-chip">
          <strong>${escapeHtml(m.paper)}</strong>: <strong>${Number(m.score).toFixed(2)} / ${m.maxGradedMarks}</strong>
          <span class="muted">(${m.correct}✓ ${m.wrong}✗ • ${m.accuracyPct}% acc)</span>
        </div>
      `).join("")}
    </div>
  `;
}

function renderArchive() {
  renderMockHistoryBar();
  const q = document.getElementById("archSearch").value.toLowerCase().trim();
  const yr = document.getElementById("archYear").value;
  const set = document.getElementById("archSet").value;
  const sec = document.getElementById("archSection").value;
  const typ = document.getElementById("archType").value;
  const sf = document.getElementById("archSolvedFilter").value;

  const filtered = PYQS.filter(item => {
    if (yr !== "all" && String(item.year) !== yr) return false;
    if (set !== "all" && item.set !== set) return false;
    if (sec !== "all" && item.section_id !== sec) return false;
    if (typ !== "all" && item.type !== typ) return false;
    const st = PROGRESS.pyq_status[item.id] || "";
    const solObj = getSolution(item.id);
    if (sf === "has_solution" && !solObj) return false;
    if (sf === "unsolved" && st === "solved") return false;
    if (sf === "bookmarked" && st !== "bookmarked") return false;
    if (sf === "wrong" && st !== "wrong") return false;
    if (q && !(`${item.id} ${item.text} ${TOPIC_MAP[item.topic_id]?.title || ""}`).toLowerCase().includes(q)) return false;
    return true;
  });

  const shownCount = Math.min(filtered.length, ARCHIVE_LIMIT);
  document.getElementById("archiveCountText").textContent = `Showing ${shownCount} of ${filtered.length} matching questions (${PYQS.length} total)`;
  const slice = filtered.slice(0, ARCHIVE_LIMIT);
  document.getElementById("archiveList").innerHTML = slice.map(item => {
    const t = TOPIC_MAP[item.topic_id];
    const hasSol = !!getSolution(item.id);
    return `
      <div class="mb-16">
        <div class="btn-row" style="margin-bottom:6px;">
          <span class="topic-pill" onclick="openTopic('${item.topic_id}')">Topic: ${escapeHtml(t ? t.title : item.topic_id)}</span>
          ${SOLVED[item.id] ? `<span class="badge badge-success">Core Verified Solution</span>` : AI_CACHE[item.id] ? `<span class="badge badge-info">✨ Gemini AI Cached</span>` : ""}
        </div>
        ${renderQuestionCard(item.id, hasSol)}
      </div>
    `;
  }).join("") || `<div class="card"><p class="muted">No questions match those filters.</p></div>`;

  const pagEl = document.getElementById("archivePagination");
  if (pagEl) {
    if (filtered.length > ARCHIVE_LIMIT) {
      const rem = filtered.length - ARCHIVE_LIMIT;
      pagEl.innerHTML = `
        <button class="btn btn-accent" onclick="loadMoreArchive(60)">Show +${Math.min(60, rem)} More (${rem} left)</button>
        <button class="btn btn-ghost" onclick="loadMoreArchive(${filtered.length})">Show All ${filtered.length}</button>
      `;
    } else {
      pagEl.innerHTML = "";
    }
  }
}

window.loadMoreArchive = function(delta) {
  ARCHIVE_LIMIT += delta;
  renderArchive();
};

/* REVISION VAULT */
function renderVault() {
  const flagged = PYQS.filter(q => {
    const st = PROGRESS.pyq_status[q.id];
    return st === "bookmarked" || st === "wrong";
  });
  document.getElementById("vaultCountBadge").textContent = `${flagged.length} items`;
  document.getElementById("vaultQuestionsList").innerHTML = flagged.length
    ? flagged.map(q => renderQuestionCard(q.id, !!getSolution(q.id))).join("")
    : `<p class="muted">No bookmarked or wrong questions yet. Click "★ Revise" on tricky PYQs while studying!</p>`;

  document.getElementById("cramTricksList").innerHTML = TOPICS.map(t => `
    <div class="concept-block" style="cursor:pointer;" onclick="openTopic('${t.id}')">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong class="text-accent">${escapeHtml(t.title)}</strong>
        <span class="badge badge-tier1">${t.tier}</span>
      </div>
      ${t.tricks.map(tr => `
        <div style="margin-top:6px;font-size:0.83rem;">
          <span class="text-success" style="font-weight:600;">⚡ ${escapeHtml(tr.title)}:</span> ${formatCodeText(tr.trick)}
          <div class="trap-callout">${formatCodeText(tr.trap_warning)}</div>
        </div>
      `).join("")}
    </div>
  `).join("");
}

function setupVaultControls() {
  document.getElementById("exportProgressBtn").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(PROGRESS, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `gate2027_progress_${getLocalDateStr()}.json`;
    a.click();
  });

  document.getElementById("importProgressInput").addEventListener("change", e => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(reader.result);
        PROGRESS = Object.assign(defaultProgress(), parsed);
        persistProgress();
        updateTopbar();
        renderDashboard();
        renderTopicSidebar();
        renderTopicWorkspace(CURRENT_TOPIC_ID);
        renderRoadmap();
        renderArchive();
        renderVault();
        renderMocks();
        alert("Progress restored successfully!");
      } catch {
        alert("Invalid JSON backup file.");
      }
    };
    reader.readAsText(file);
  });

  document.getElementById("resetProgressBtn").addEventListener("click", () => {
    if (!confirm("Reset ALL logged hours, solved statuses, and notes?")) return;
    PROGRESS = defaultProgress();
    SELECTED_MOCK_ID = null;
    persistProgress();
    updateTopbar();
    renderDashboard();
    renderTopicSidebar();
    renderTopicWorkspace(CURRENT_TOPIC_ID);
    renderRoadmap();
    renderArchive();
    renderVault();
    renderMocks();
  });
}

function syncBodyScrollLock() {
  const locked = ["mockExamModal", "calcModal", "imgModal", "geminiModal", "navSidebar"].some(id => {
    const el = document.getElementById(id);
    return el && !el.classList.contains("hidden");
  });
  document.body.classList.toggle("scroll-locked", locked);
}

window.openImgModal = function(src) {
  document.getElementById("modalImg").src = src;
  document.getElementById("imgModal").classList.remove("hidden");
  syncBodyScrollLock();
};

window.closeImgModal = function() {
  document.getElementById("imgModal").classList.add("hidden");
  syncBodyScrollLock();
};

/* GEMINI AI INTEGRATION */
let geminiCloseTimer = null;
let isVerifyingGemini = false;

function setupGeminiUI() {
  updateGeminiKeyButton();
  document.getElementById("openGeminiKeyBtn").addEventListener("click", openGeminiModal);
  document.getElementById("openAiChatBtn").addEventListener("click", () => openAiChat(null, CURRENT_TOPIC_ID));

  const keyInput = document.getElementById("geminiKeyInput");
  if (keyInput) {
    keyInput.addEventListener("keydown", e => {
      if (e.key === "Enter") {
        e.preventDefault();
        saveGeminiSettings();
      }
    });
  }

  const chatInput = document.getElementById("aiChatInput");
  chatInput.addEventListener("keydown", e => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendAiMessage();
    }
  });
}

function setGeminiBanner(kind, message) {
  const banner = document.getElementById("geminiVerifyBanner");
  if (!banner) return;
  if (!message) {
    banner.className = "feedback-banner hidden mt-12";
    banner.textContent = "";
    return;
  }
  const cls = kind === "ok" ? "feedback-ok" : kind === "bad" ? "feedback-bad" : "feedback-info";
  banner.className = `feedback-banner ${cls} mt-12`;
  banner.textContent = message;
}

function updateGeminiKeyButton() {
  const btn = document.getElementById("openGeminiKeyBtn");
  if (!btn) return;
  if (GEMINI_CFG.configured) {
    btn.textContent = "🔑 Connected ✓";
    btn.classList.remove("btn-ghost");
    btn.classList.add("btn-success");
  } else {
    btn.textContent = "🔑 Set AI Key";
    btn.classList.remove("btn-success");
    btn.classList.add("btn-ghost");
  }
}

window.openGeminiModal = function(keepBanner = false) {
  if (geminiCloseTimer) {
    clearTimeout(geminiCloseTimer);
    geminiCloseTimer = null;
  }
  document.getElementById("geminiKeyInput").value = "";
  document.getElementById("geminiModelSelect").value = GEMINI_CFG.model || "gemini-2.5-flash";
  document.getElementById("geminiKeyStatus").textContent = GEMINI_CFG.configured
    ? `Current key saved on disk (${GEMINI_CFG.masked_key}) • Model: ${GEMINI_CFG.model}. Leave blank to test/keep existing key.`
    : "No API key saved yet. Get a free key at aistudio.google.com/apikey and paste it above.";
  const saveBtn = document.getElementById("saveGeminiBtn");
  if (saveBtn) {
    saveBtn.disabled = false;
    saveBtn.textContent = "Save & Enable AI ✓";
  }
  if (keepBanner !== true) setGeminiBanner(null, "");
  document.getElementById("geminiModal").classList.remove("hidden");
  syncBodyScrollLock();
};

window.closeGeminiModal = function(force = false) {
  if (isVerifyingGemini && force !== true) return;
  if (geminiCloseTimer) {
    clearTimeout(geminiCloseTimer);
    geminiCloseTimer = null;
  }
  document.getElementById("geminiModal").classList.add("hidden");
  syncBodyScrollLock();
};

window.saveGeminiSettings = async function() {
  const keyInput = document.getElementById("geminiKeyInput");
  const saveBtn = document.getElementById("saveGeminiBtn");
  const apiKey = keyInput.value.trim();
  const model = document.getElementById("geminiModelSelect").value;

  if (!apiKey && !GEMINI_CFG.configured) {
    setGeminiBanner("bad", "❌ No API key entered. Please paste your Gemini API key above.");
    keyInput.focus();
    return;
  }
  if (apiKey && /\s/.test(apiKey)) {
    setGeminiBanner("bad", "❌ Invalid API key format: remove spaces or line breaks from the key.");
    keyInput.focus();
    return;
  }
  if (apiKey && apiKey.length < 20) {
    setGeminiBanner("bad", "❌ Invalid API key format: key looks too short. Copy the full key from aistudio.google.com/apikey.");
    keyInput.focus();
    return;
  }

  isVerifyingGemini = true;
  if (saveBtn) {
    saveBtn.disabled = true;
    saveBtn.textContent = "⏳ Checking Key...";
  }
  setGeminiBanner("info", `⏳ Verifying Gemini API key with ${model}...`);

  try {
    const res = await fetch("/api/gemini/config", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ api_key: apiKey, model })
    });
    const data = await res.json();
    if (!res.ok || !data.ok) {
      throw new Error(data.error || "Gemini API verification failed.");
    }

    const cfgRes = await fetch("/api/gemini/config");
    GEMINI_CFG = await cfgRes.json();
    updateGeminiKeyButton();
    setGeminiBanner("ok", `✓ Connected! Gemini (${GEMINI_CFG.model}) verified and saved.`);
    if (saveBtn) saveBtn.textContent = "✓ Connected!";
    isVerifyingGemini = false;

    const pending = aiChatState.pendingAction;
    aiChatState.pendingAction = null;
    geminiCloseTimer = setTimeout(() => {
      geminiCloseTimer = null;
      closeGeminiModal(true);
      if (pending) pending();
    }, 900);
  } catch (err) {
    isVerifyingGemini = false;
    setGeminiBanner("bad", `❌ Connection failed: ${err.message}`);
    if (saveBtn) {
      saveBtn.disabled = false;
      saveBtn.textContent = "Save & Enable AI ✓";
    }
  }
};

window.clearGeminiKey = async function() {
  try {
    await fetch("/api/gemini/config", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ clear_key: true })
    });
    const cfgRes = await fetch("/api/gemini/config");
    GEMINI_CFG = await cfgRes.json();
    updateGeminiKeyButton();
    openGeminiModal(true);
    setGeminiBanner("info", "Key cleared from local config. Enter a valid Gemini API key to connect.");
  } catch (err) {
    setGeminiBanner("bad", `❌ Could not clear key: ${err.message}`);
  }
};

function syncAiChatsLocalFallback() {
  try {
    localStorage.setItem(AI_CHATS_STORAGE_KEY, JSON.stringify(AI_CHATS));
  } catch {}
}

function buildExchangesFromThread(thread) {
  const msgs = thread?.messages || [];
  const pairs = [];
  for (let i = 0; i < msgs.length; i++) {
    if (msgs[i].role === "user") {
      const next = msgs[i + 1] && msgs[i + 1].role === "model" ? msgs[i + 1] : null;
      pairs.push({ user: msgs[i], model: next });
      if (next) i++;
    } else if (msgs[i].role === "model") {
      pairs.push({ user: null, model: msgs[i] });
    }
  }
  return pairs;
}

function renderSavedAiInlineCard(qid, topicId) {
  const ctxKey = getContextKey(qid, null);
  const thread = AI_CHATS[ctxKey];
  const pairs = buildExchangesFromThread(thread);
  if (!pairs.length) return "";
  return `
    <div id="qainotes_${qid}" class="saved-ai-notes">
      <div class="card-header" style="margin-bottom:6px;">
        <strong class="text-info" style="font-size:0.86rem;">🤖 Saved AI Q&amp;A for ${qid.replace(/_/g, " ")} (${pairs.length})</strong>
        <div class="btn-row">
          <button class="btn btn-sm btn-ghost" onclick="openAiChat('${qid}', '${topicId}')">💬 Continue Chat</button>
          <button class="btn btn-sm btn-danger" onclick="clearSavedAiChat('${ctxKey}')">🗑</button>
        </div>
      </div>
      ${pairs.map(p => `
        <div class="saved-ai-exchange">
          ${p.user ? `<div class="saved-ai-q">You: ${escapeHtml(p.user.text)}</div>` : ""}
          ${p.model ? `<div class="saved-ai-a">${formatAiMarkdown(p.model.text)}</div>` : ""}
        </div>
      `).join("")}
    </div>
  `;
}

function renderSavedAiNotesSection(ctxKey, qid, topicId, heading) {
  const thread = AI_CHATS[ctxKey];
  const pairs = buildExchangesFromThread(thread);
  return `
    <div class="card hover-card">
      <div class="card-header">
        <div>
          <h3>🤖 ${escapeHtml(heading)} ${pairs.length ? `(${pairs.length} saved)` : ""}</h3>
          <p class="muted" style="font-size:0.78rem;margin-top:3px;">Every question you ask Gemini about this topic is saved permanently right here.</p>
        </div>
        <div class="btn-row">
          <button class="btn btn-sm btn-ai" onclick="openAiChat(null, '${topicId}')">💬 ${pairs.length ? "Continue AI Chat" : "Ask AI about Topic"}</button>
          ${pairs.length ? `<button class="btn btn-sm btn-danger" onclick="clearSavedAiChat('${ctxKey}')">🗑 Clear Saved</button>` : ""}
        </div>
      </div>
      ${pairs.length ? pairs.map(p => `
        <div class="saved-ai-exchange">
          ${p.user ? `<div class="saved-ai-q">You: ${escapeHtml(p.user.text)}</div>` : ""}
          ${p.model ? `<div class="saved-ai-a">${formatAiMarkdown(p.model.text)}</div>` : ""}
        </div>
      `).join("") : `<p class="muted">No AI Q&amp;A saved for this topic yet. Click <strong>Ask AI about Topic</strong> to build your permanent study notes here.</p>`}
    </div>
  `;
}

window.clearSavedAiChat = async function(ctxKey) {
  if (!confirm("Delete saved AI chat notes for this item permanently?")) return;
  try {
    await fetch("/api/ai-chats/clear", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ context_key: ctxKey })
    });
  } catch {}
  delete AI_CHATS[ctxKey];
  syncAiChatsLocalFallback();
  if (getContextKey(aiChatState.qid, aiChatState.topic_id) === ctxKey) {
    aiChatState.messages = [];
    renderAiMessages();
  }
  if (ctxKey.startsWith("q:")) {
    refreshQuestionCardPreservingSplit(ctxKey.slice(2), true);
  } else if (ctxKey.startsWith("topic:")) {
    renderTopicWorkspace(ctxKey.slice(6));
  }
};

window.refreshGeminiModels = async function() {
  const btn = document.getElementById("refreshModelsBtn");
  const sel = document.getElementById("geminiModelSelect");
  if (!sel) return;
  const current = sel.value;
  if (btn) { btn.disabled = true; btn.textContent = "⏳ Loading..."; }
  try {
    const res = await fetch("/api/gemini/models");
    const data = await res.json();
    const models = data.models || [];
    if (models.length) {
      sel.innerHTML = models.map(m => `<option value="${escapeHtml(m.id)}">${escapeHtml(m.label || m.id)}</option>`).join("");
      if (models.some(m => m.id === current)) sel.value = current;
      setGeminiBanner("info", `Loaded ${models.length} Gemini models.`);
    }
  } catch (err) {
    setGeminiBanner("bad", `Could not fetch models: ${err.message}`);
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = "↻ Refresh Models"; }
  }
};

window.solveRemainingInTopic = async function(tid) {
  const t = TOPIC_MAP[tid];
  if (!t) return;
  if (!GEMINI_CFG.configured) {
    aiChatState.pendingAction = () => solveRemainingInTopic(tid);
    openGeminiModal();
    return;
  }
  const missing = t.pyq_ids.filter(qid => !getSolution(qid));
  if (!missing.length) return;
  if (missing.length > 3 && !confirm(`Solve ${missing.length} remaining PYQs in "${t.title}" with Gemini AI? Each solution is cached permanently on disk.`)) return;

  const btn = document.getElementById(`solveTopicAiBtn_${tid}`);
  const st = document.getElementById(`topicAiBatchStatus_${tid}`);
  if (btn) btn.disabled = true;

  let done = 0;
  for (const qid of missing) {
    if (st) st.textContent = `⏳ Solving ${done + 1}/${missing.length} (${qid.replace(/_/g, " ")})...`;
    try {
      const res = await fetch("/api/gemini/solve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ qid, force: false })
      });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "Solve failed");
      AI_CACHE[qid] = data.solution;
      done++;
    } catch (err) {
      if (st) st.innerHTML = `<span class="text-danger">Stopped at ${qid}: ${escapeHtml(err.message)}</span>`;
      break;
    }
  }
  renderTopicWorkspace(tid);
  renderDashboard();
};

window.fetchAiSolution = async function(qid, force = false) {
  if (!GEMINI_CFG.configured) {
    aiChatState.pendingAction = () => fetchAiSolution(qid, force);
    openGeminiModal();
    return;
  }

  const btn = document.getElementById(`aisolve_${qid}`);
  const statusEl = document.getElementById(`ai_status_${qid}`);
  if (btn) {
    btn.disabled = true;
    btn.textContent = "⏳ Solving with Gemini...";
  }
  if (statusEl) statusEl.textContent = "Sending question image & text to Gemini...";

  try {
    const res = await fetch("/api/gemini/solve", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ qid, force })
    });
    const data = await res.json();
    if (res.status === 401 || data.needs_key) {
      aiChatState.pendingAction = () => fetchAiSolution(qid, force);
      openGeminiModal();
      return;
    }
    if (!res.ok || !data.ok) throw new Error(data.error || "Failed to solve");

    AI_CACHE[qid] = data.solution;
    const card = document.getElementById(`qcard_${qid}`);
    if (card) {
      card.outerHTML = renderQuestionCard(qid, true);
    }
    if (document.querySelector(".nav-tab.active")?.dataset.tab === "topics") {
      renderTopicWorkspace(CURRENT_TOPIC_ID);
    }
    renderDashboard();
  } catch (err) {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "✨ See Solution (Gemini AI)";
    }
    if (statusEl) statusEl.innerHTML = `<span class="text-danger">Error: ${escapeHtml(err.message)}</span>`;
  }
};

window.openAiChat = function(qid = null, topicId = null) {
  if (!GEMINI_CFG.configured) {
    aiChatState.pendingAction = () => openAiChat(qid, topicId);
    openGeminiModal();
    return;
  }
  const ctxKey = getContextKey(qid, topicId);
  aiChatState.qid = qid;
  aiChatState.topic_id = topicId;
  aiChatState.lastFailedText = "";
  const saved = AI_CHATS[ctxKey]?.messages || [];
  aiChatState.messages = saved.map(m => ({ ...m }));

  const ctxLabel = qid
    ? `Saved Thread: ${qid.replace(/_/g, " ")} (${PYQ_MAP[qid]?.marks || ""}m ${PYQ_MAP[qid]?.type || ""})`
    : topicId && TOPIC_MAP[topicId]
      ? `Saved Thread: ${TOPIC_MAP[topicId].title}`
      : "General GATE CS 2027 Prep";
  document.getElementById("aiContextLabel").textContent = ctxLabel;

  const drawer = document.getElementById("aiDrawer");
  const qPane = document.getElementById("aiQuestionPane");
  if (qid && PYQ_MAP[qid]) {
    const q = PYQ_MAP[qid];
    const sol = getSolution(qid);
    drawer.classList.add("ai-drawer-split");
    qPane.classList.remove("hidden");
    qPane.innerHTML = `
      <div class="btn-row" style="justify-content:space-between;">
        <div class="btn-row">
          <strong>${qid.replace(/_/g, " ")}</strong>
          <span class="badge badge-info">${q.marks} Mark${q.marks > 1 ? "s" : ""}</span>
          <span class="badge badge-tier1">${q.type}</span>
        </div>
        <span class="muted" style="font-size:0.78rem;">Click image to zoom</span>
      </div>
      <div class="q-img-wrap" onclick="openImgModal('${q.image}')">
        <img src="${q.image}" alt="${qid}" />
      </div>
      ${sol ? `
        <div class="solution-box">
          <strong>Known Answer: ${Array.isArray(sol.answer) ? sol.answer.join(", ") : escapeHtml(sol.answer)}</strong>
          <p class="muted mt-6"><strong>Trick:</strong> ${formatCodeText(sol.trick)}</p>
          <ol class="mt-12">${sol.solution_steps.map(s => `<li>${formatCodeText(s)}</li>`).join("")}</ol>
        </div>
      ` : `<div class="muted">Ask Gemini anything on the right — answers save permanently on this question!</div>`}
    `;
  } else {
    drawer.classList.remove("ai-drawer-split");
    qPane.classList.add("hidden");
    qPane.innerHTML = "";
  }

  renderAiMessages();
  drawer.classList.remove("hidden");
  document.getElementById("aiChatInput").focus();
};

window.closeAiDrawer = function() {
  document.getElementById("aiDrawer").classList.add("hidden");
};

window.resetAiChat = function() {
  const ctxKey = getContextKey(aiChatState.qid, aiChatState.topic_id);
  if (AI_CHATS[ctxKey]?.messages?.length) {
    clearSavedAiChat(ctxKey);
  } else {
    aiChatState.messages = [];
    renderAiMessages();
  }
};

function renderAiMessages() {
  const box = document.getElementById("aiMessages");
  if (!aiChatState.messages.length) {
    box.innerHTML = `<div class="ai-msg ai-msg-model">Hi! I'm your GATE CS AI Tutor (${escapeHtml(GEMINI_CFG.model)}). ${aiChatState.qid ? `I can see <strong>${escapeHtml(aiChatState.qid)}</strong> (including its diagram!). Every answer is saved permanently on this question!` : "Every answer is saved permanently inside this topic!"}</div>`;
    return;
  }
  box.innerHTML = aiChatState.messages.map(m => {
    if (m.role === "user") {
      return `<div class="ai-msg ai-msg-user">${escapeHtml(m.text)}</div>`;
    }
    return `<div class="ai-msg ai-msg-model">${formatAiMarkdown(m.text)}</div>`;
  }).join("");
  box.scrollTop = box.scrollHeight;
}

window.sendQuickAiPrompt = function(text) {
  document.getElementById("aiChatInput").value = text;
  sendAiMessage();
};

window.retryLastAiMessage = function() {
  if (!aiChatState.lastFailedText) return;
  document.getElementById("aiChatInput").value = aiChatState.lastFailedText;
  aiChatState.lastFailedText = "";
  sendAiMessage();
};

window.sendAiMessage = async function() {
  if (!GEMINI_CFG.configured) {
    openGeminiModal();
    return;
  }
  const inp = document.getElementById("aiChatInput");
  const sendBtn = document.getElementById("aiSendBtn");
  const text = inp.value.trim();
  if (!text) return;

  inp.value = "";
  const pendingUserMsg = { role: "user", text, timestamp: new Date().toISOString() };
  const payloadMessages = [...aiChatState.messages, pendingUserMsg];

  // Show optimistically without committing permanently until Gemini replies
  aiChatState.messages = payloadMessages;
  renderAiMessages();

  const box = document.getElementById("aiMessages");
  const typing = document.createElement("div");
  typing.className = "ai-msg ai-msg-model";
  typing.textContent = "Thinking...";
  box.appendChild(typing);
  box.scrollTop = box.scrollHeight;
  sendBtn.disabled = true;

  try {
    const res = await fetch("/api/gemini/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        qid: aiChatState.qid,
        topic_id: aiChatState.topic_id,
        messages: payloadMessages
      })
    });
    const data = await res.json();
    if (res.status === 401 || data.needs_key) {
      aiChatState.messages.pop();
      aiChatState.lastFailedText = text;
      typing.remove();
      renderAiMessages();
      openGeminiModal();
      return;
    }
    if (!res.ok || !data.ok) throw new Error(data.error || "Chat failed");

    const ctxKey = data.context_key || getContextKey(aiChatState.qid, aiChatState.topic_id);
    if (data.thread) {
      AI_CHATS[ctxKey] = data.thread;
      aiChatState.messages = data.thread.messages.map(m => ({ ...m }));
    } else {
      aiChatState.messages.push({ role: "model", text: data.reply, timestamp: new Date().toISOString() });
      AI_CHATS[ctxKey] = { context_key: ctxKey, qid: aiChatState.qid, topic_id: aiChatState.topic_id, messages: [...aiChatState.messages] };
    }
    syncAiChatsLocalFallback();
    aiChatState.lastFailedText = "";
    renderAiMessages();

    // Update permanent inline saved AI notes inside the Question Card or Topic Workspace
    if (aiChatState.qid) {
      refreshQuestionCardPreservingSplit(aiChatState.qid, true);
    } else if (aiChatState.topic_id && document.querySelector(".nav-tab.active")?.dataset.tab === "topics" && CURRENT_TOPIC_ID === aiChatState.topic_id) {
      renderTopicWorkspace(aiChatState.topic_id);
    }
  } catch (err) {
    // Roll back failed unanswered user turn so chat alternation never corrupts
    aiChatState.messages.pop();
    aiChatState.lastFailedText = text;
    renderAiMessages();
    const errDiv = document.createElement("div");
    errDiv.className = "ai-msg ai-msg-model";
    errDiv.innerHTML = `<span class="text-danger">Error: ${escapeHtml(err.message)}</span> <button class="btn btn-sm btn-ghost" style="margin-left:8px;" onclick="retryLastAiMessage()">↻ Retry</button>`;
    box.appendChild(errDiv);
    box.scrollTop = box.scrollHeight;
  } finally {
    sendBtn.disabled = false;
  }
};

/* GATE VIRTUAL SCIENTIFIC CALCULATOR */
function setupCalcUI() {
  const btn = document.getElementById("openCalcBtn");
  if (btn) btn.addEventListener("click", openCalcModal);
  document.addEventListener("keydown", e => {
    const modal = document.getElementById("calcModal");
    if (!modal || modal.classList.contains("hidden")) return;
    if (/^[0-9+\-*/().]$/.test(e.key)) {
      e.preventDefault();
      calcInsert(e.key);
    } else if (e.key === "Enter" || e.key === "=") {
      e.preventDefault();
      calcEvaluate();
    } else if (e.key === "Backspace") {
      e.preventDefault();
      calcAction("back");
    }
  });
}

window.openCalcModal = function() {
  document.activeElement?.blur?.();
  document.getElementById("calcModal")?.classList.remove("hidden");
  syncBodyScrollLock();
  updateCalcDisplay();
};

window.closeCalcModal = function() {
  document.getElementById("calcModal")?.classList.add("hidden");
  syncBodyScrollLock();
};

function updateCalcDisplay(val = null) {
  const exprEl = document.getElementById("calcExprText");
  const disp = document.getElementById("calcDisplay");
  const memEl = document.getElementById("calcMemBadge");
  if (exprEl) exprEl.textContent = calcExpr ? calcExpr.replace(/Math\./g, "") : "0";
  if (disp && val !== null) disp.value = String(val);
  else if (disp && val === null) disp.value = calcExpr ? calcExpr.replace(/Math\./g, "") : "0";
  if (memEl) memEl.textContent = Number.isFinite(calcMemory) ? Number(calcMemory.toPrecision(8)).toString() : "0";
}

function evalCalcSafe(rawExpr) {
  const expr = String(rawExpr || "").trim();
  if (!expr) return 0;
  // Whitelist strictly numeric & Math.* operators
  const stripped = expr.replace(/Math\.(sin|cos|tan|log10|log|sqrt|exp|PI|E)/g, "");
  if (!/^[0-9+\-*/().,\s]+$/.test(stripped)) {
    throw new Error("Invalid expression");
  }
  const fn = new Function(`"use strict"; return (${expr});`);
  const res = fn();
  if (typeof res !== "number" || !Number.isFinite(res)) {
    throw new Error("Math Error");
  }
  return Math.round(res * 1e10) / 1e10;
}

window.calcInsert = function(token) {
  if (calcExpr === "Error" || calcExpr === "Math Error" || calcExpr === "Invalid expression") calcExpr = "";
  calcExpr += token;
  updateCalcDisplay();
};

window.calcAction = function(act) {
  if (act === "clear") {
    calcExpr = "";
    updateCalcDisplay("0");
  } else if (act === "back") {
    calcExpr = calcExpr.slice(0, -1);
    updateCalcDisplay();
  }
};

window.calcEvaluate = function() {
  try {
    const val = evalCalcSafe(calcExpr);
    document.getElementById("calcExprText").textContent = `${calcExpr.replace(/Math\./g, "")} =`;
    calcExpr = String(val);
    document.getElementById("calcDisplay").value = calcExpr;
  } catch (err) {
    document.getElementById("calcDisplay").value = err.message || "Error";
  }
};

window.calcFn = function(kind) {
  try {
    const cur = calcExpr ? evalCalcSafe(calcExpr) : 0;
    if (kind === "mc") { calcMemory = 0; updateCalcDisplay(); return; }
    if (kind === "mr") { calcExpr += String(calcMemory); updateCalcDisplay(); return; }
    if (kind === "m+") { calcMemory += cur; updateCalcDisplay(); return; }
    if (kind === "m-") { calcMemory -= cur; updateCalcDisplay(); return; }
    let out = cur;
    if (kind === "inv") {
      if (cur === 0) throw new Error("Div by 0");
      out = 1 / cur;
    } else if (kind === "neg") {
      out = -cur;
    } else if (kind === "log2") {
      if (cur <= 0) throw new Error("Domain Err");
      out = Math.log2(cur);
    } else if (kind === "fact") {
      if (!Number.isInteger(cur) || cur < 0 || cur > 170) throw new Error("Int 0..170");
      out = 1;
      for (let i = 2; i <= cur; i++) out *= i;
    }
    calcExpr = String(Math.round(out * 1e10) / 1e10);
    updateCalcDisplay(calcExpr);
  } catch (err) {
    document.getElementById("calcDisplay").value = err.message || "Error";
  }
};

/* FULL 65-QUESTION GATE CBT MOCK EXAM */
function fmtHms(sec) {
  const h = String(Math.floor(sec / 3600)).padStart(2, "0");
  const m = String(Math.floor((sec % 3600) / 60)).padStart(2, "0");
  const s = String(sec % 60).padStart(2, "0");
  return `${h}:${m}:${s}`;
}

window.launchMockExam = function(paperKey = null) {
  const sel = document.getElementById("mockPaperSelect");
  const key = paperKey || sel?.value || "2026_CS1";
  const [yrStr, setCode] = key.split("_");
  const yr = Number(yrStr);
  const paperQs = PYQS.filter(q => q.year === yr && q.set === setCode).sort((a, b) => a.qnum - b.qnum);
  if (!paperQs.length) {
    alert("Could not load paper questions.");
    return;
  }
  MOCK_SESSION = {
    paperKey: `${yr} ${setCode}`,
    questions: paperQs,
    idx: 0,
    answers: {},
    marked: {},
    visited: { 0: true },
    secondsLeft: 3 * 3600,
    submitted: false,
    report: null,
  };
  document.getElementById("mockExamModal").classList.remove("hidden");
  syncBodyScrollLock();
  clearInterval(MOCK_CBT_INTERVAL);
  MOCK_CBT_INTERVAL = setInterval(() => {
    if (!MOCK_SESSION || MOCK_SESSION.submitted) return;
    if (MOCK_SESSION.secondsLeft > 0) {
      MOCK_SESSION.secondsLeft--;
      const tEl = document.getElementById("mockCbtClock");
      if (tEl) tEl.textContent = fmtHms(MOCK_SESSION.secondsLeft);
    } else {
      submitMockExam(true);
    }
  }, 1000);
  renderMockCbt();
};

window.exitMockExam = function() {
  if (MOCK_SESSION && !MOCK_SESSION.submitted) {
    if (!confirm("Exit Mock CBT before submitting? Your current exam responses will be discarded.")) return;
  }
  clearInterval(MOCK_CBT_INTERVAL);
  MOCK_CBT_INTERVAL = null;
  MOCK_SESSION = null;
  document.getElementById("mockExamModal").classList.add("hidden");
  syncBodyScrollLock();
};

function mockHasAnswer(idx) {
  if (!MOCK_SESSION) return false;
  const val = MOCK_SESSION.answers[idx];
  if (val instanceof Set) return val.size > 0;
  return String(val ?? "").trim().length > 0;
}

function renderMockCbt() {
  const shell = document.getElementById("mockCbtShell");
  if (!shell || !MOCK_SESSION) return;

  if (MOCK_SESSION.submitted && MOCK_SESSION.report) {
    const r = MOCK_SESSION.report;
    const ungradedAttempted = r.details.filter(d => !d.graded && d.attempted).length;
    shell.innerHTML = `
      <div class="mock-cbt-header">
        <div>
          <strong>📊 GATE CBT Score Report — ${escapeHtml(MOCK_SESSION.paperKey)}</strong>
          <div class="muted" style="font-size:0.8rem;">Time used: ${fmtHms(r.timeTakenSec)} / 03:00:00</div>
        </div>
        <div class="btn-row">
          ${r.wrongIds.length ? `<button class="btn btn-sm btn-accent" onclick="addMockWrongToVault()">★ Send ${r.wrongIds.length} Wrong Qs to Vault</button>` : ""}
          ${ungradedAttempted > 0 ? `<button class="btn btn-sm btn-ai" id="mockAutoGradeBtn" onclick="autoGradeMockWithAi()">✨ AI-Grade ${ungradedAttempted} Attempted Ungraded Qs</button>` : ""}
          <button class="btn btn-sm btn-danger" onclick="exitMockExam()">Close Report</button>
        </div>
      </div>
      <div class="mock-cbt-main" style="max-width:1050px;margin:0 auto;width:100%;">
        <div class="grid-4">
          <div class="kpi-card">
            <div class="kpi-title">Net GATE Score (Graded)</div>
            <div class="kpi-value">${r.score.toFixed(2)} / ${r.maxGradedMarks}</div>
            <div class="kpi-sub">${r.gradedCount}/65 Qs have solutions ready</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-title">Accuracy</div>
            <div class="kpi-value">${r.accuracyPct}%</div>
            <div class="kpi-sub">${r.correct} Correct • ${r.wrong} Wrong</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-title">Negative Marks Lost</div>
            <div class="kpi-value">-${r.negativeLost.toFixed(2)}</div>
            <div class="kpi-sub">-1/3 on 1m MCQ • -2/3 on 2m MCQ</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-title">Unattempted</div>
            <div class="kpi-value">${r.unattempted} / 65</div>
            <div class="kpi-sub">${r.attempted} total attempted</div>
          </div>
        </div>
        <div class="card">
          <h3>Question-by-Question Breakdown</h3>
          <div class="mt-12" style="display:flex;flex-direction:column;gap:8px;">
            ${r.details.map(d => `
              <div class="deadline-item" style="cursor:default;">
                <div>
                  <strong>Q.${d.q.qnum}</strong> (${d.q.marks}m ${d.q.type}) • <span class="muted">${escapeHtml(TOPIC_MAP[d.q.topic_id]?.title || d.q.topic_id)}</span>
                  <div class="muted" style="font-size:0.78rem;">Your answer: <strong>${escapeHtml(d.userAnswer || "—")}</strong> ${d.expected ? `• Correct: <strong>${escapeHtml(d.expected)}</strong>` : ""}</div>
                </div>
                <div>
                  ${!d.attempted ? `<span class="badge badge-info">Skipped (0)</span>`
                    : !d.graded ? `<span class="badge badge-warn">No Key Yet</span>`
                    : d.isCorrect ? `<span class="badge badge-success">+${d.delta.toFixed(2)} ✓</span>`
                    : `<span class="badge badge-danger">${d.delta.toFixed(2)} ✗</span>`}
                </div>
              </div>
            `).join("")}
          </div>
        </div>
      </div>
    `;
    return;
  }

  const i = MOCK_SESSION.idx;
  const q = MOCK_SESSION.questions[i];
  const isGa = q.qnum <= 10;
  const negText = q.type === "MCQ" ? `Negative: -${q.marks === 1 ? "0.33" : "0.67"}` : "No Negative Marking";
  const curAns = MOCK_SESSION.answers[i];

  let inputHtml = "";
  if (q.type === "NAT") {
    inputHtml = `
      <div class="nat-row" style="max-width:340px;">
        <input type="text" class="input" id="mockNatInput" placeholder="Enter numeric answer..." value="${escapeHtml(curAns || "")}" oninput="mockSetNat(${i}, this.value)" />
      </div>
    `;
  } else {
    const isMsq = q.type === "MSQ";
    const sel = curAns instanceof Set ? curAns : new Set();
    inputHtml = `
      <div class="q-options-grid">
        ${["A", "B", "C", "D"].map(opt => `
          <button class="opt-btn ${sel.has(opt) ? "selected" : ""}" onclick="mockSelectOpt(${i}, '${opt}', ${isMsq})">
            <strong>Option (${opt})</strong>
          </button>
        `).join("")}
      </div>
      <div class="muted" style="font-size:0.78rem;">${isMsq ? "MSQ: Multiple options may be correct." : "MCQ: Single choice."}</div>
    `;
  }

  let ansCnt = 0, markedCnt = 0, unansCnt = 0, notVisCnt = 0;
  MOCK_SESSION.questions.forEach((_, idx) => {
    const vis = !!MOCK_SESSION.visited[idx];
    const hasA = mockHasAnswer(idx);
    const mk = !!MOCK_SESSION.marked[idx];
    if (!vis) notVisCnt++;
    else if (hasA) ansCnt++;
    else unansCnt++;
    if (mk) markedCnt++;
  });

  const renderPaletteGroup = (startIdx, endIdx) => MOCK_SESSION.questions
    .map((qq, idx) => ({ qq, idx }))
    .filter(x => x.qq.qnum >= startIdx && x.qq.qnum <= endIdx)
    .map(({ qq, idx }) => {
      const vis = !!MOCK_SESSION.visited[idx];
      const hasA = mockHasAnswer(idx);
      const mk = !!MOCK_SESSION.marked[idx];
      let cls = "";
      if (hasA && mk) cls = "pal-ans-marked";
      else if (mk) cls = "pal-marked";
      else if (hasA) cls = "pal-answered";
      else if (vis) cls = "pal-visited";
      if (idx === i) cls += " current";
      return `<button class="pal-btn ${cls}" onclick="mockNav(${idx})">${qq.qnum}</button>`;
    }).join("");

  shell.innerHTML = `
    <div class="mock-cbt-header">
      <div class="btn-row">
        <strong>📝 GATE CS CBT Mock — ${escapeHtml(MOCK_SESSION.paperKey)}</strong>
        <span class="badge ${isGa ? "badge-warn" : "badge-info"}">${isGa ? "General Aptitude (Q1–10)" : "Computer Science (Q11–65)"}</span>
      </div>
      <div class="btn-row">
        <span class="mock-timer" id="mockCbtClock">${fmtHms(MOCK_SESSION.secondsLeft)}</span>
        <button class="btn btn-sm btn-ghost" onclick="openCalcModal()">🧮 Calculator</button>
        <button class="btn btn-sm btn-success" onclick="submitMockExam(false)">🏁 Submit Exam</button>
        <button class="btn btn-sm btn-danger" onclick="exitMockExam()">Exit</button>
      </div>
    </div>
    <div class="mock-cbt-body">
      <div class="mock-cbt-main">
        <div class="btn-row" style="justify-content:space-between;">
          <div class="btn-row">
            <strong style="font-size:1.05rem;">Question ${q.qnum} of ${MOCK_SESSION.questions.length}</strong>
            <span class="badge badge-info">${q.marks} Mark${q.marks > 1 ? "s" : ""}</span>
            <span class="badge badge-tier1">${q.type}</span>
            <span class="badge badge-warn">${negText}</span>
          </div>
        </div>
        <div class="q-img-wrap" onclick="openImgModal('${q.image}')">
          <img src="${q.image}" alt="${q.id}" />
        </div>
        <div>${inputHtml}</div>
        <div class="btn-row" style="justify-content:space-between;margin-top:auto;padding-top:10px;border-top:1px solid var(--border);">
          <div class="btn-row">
            <button class="btn btn-sm btn-ghost" onclick="mockNav(${Math.max(0, i - 1)})" ${i === 0 ? "disabled" : ""}>◀ Previous</button>
            <button class="btn btn-sm btn-ghost" onclick="mockClearResponse(${i})">Clear Response</button>
          </div>
          <div class="btn-row">
            <button class="btn btn-sm btn-mark" onclick="mockMarkAndNext(${i})">Mark for Review &amp; Next</button>
            <button class="btn btn-sm btn-accent" onclick="mockSaveAndNext(${i})">Save &amp; Next ▶</button>
          </div>
        </div>
      </div>

      <aside class="mock-cbt-palette">
        <div class="btn-row">
          <span class="pal-legend-pill pal-answered">Answered: ${ansCnt}</span>
          <span class="pal-legend-pill pal-visited">Not Answered: ${unansCnt}</span>
          <span class="pal-legend-pill pal-marked">Marked: ${markedCnt}</span>
          <span class="pal-legend-pill pal-unvisited">Unvisited: ${notVisCnt}</span>
        </div>
        <div>
          <div class="muted" style="font-size:0.76rem;font-weight:700;margin-bottom:6px;">General Aptitude (1–10)</div>
          <div class="palette-grid">${renderPaletteGroup(1, 10)}</div>
        </div>
        <div>
          <div class="muted" style="font-size:0.76rem;font-weight:700;margin-bottom:6px;">Computer Science (11–65)</div>
          <div class="palette-grid">${renderPaletteGroup(11, 65)}</div>
        </div>
      </aside>
    </div>
  `;
}

window.mockNav = function(idx) {
  if (!MOCK_SESSION) return;
  MOCK_SESSION.idx = Math.max(0, Math.min(MOCK_SESSION.questions.length - 1, idx));
  MOCK_SESSION.visited[MOCK_SESSION.idx] = true;
  renderMockCbt();
};

window.mockSelectOpt = function(idx, opt, isMsq) {
  if (!MOCK_SESSION) return;
  if (!(MOCK_SESSION.answers[idx] instanceof Set)) MOCK_SESSION.answers[idx] = new Set();
  const sel = MOCK_SESSION.answers[idx];
  if (isMsq) {
    if (sel.has(opt)) sel.delete(opt);
    else sel.add(opt);
  } else {
    if (sel.has(opt)) sel.clear();
    else { sel.clear(); sel.add(opt); }
  }
  renderMockCbt();
};

window.mockSetNat = function(idx, val) {
  if (!MOCK_SESSION) return;
  MOCK_SESSION.answers[idx] = val;
};

window.mockClearResponse = function(idx) {
  if (!MOCK_SESSION) return;
  delete MOCK_SESSION.answers[idx];
  renderMockCbt();
};

window.mockSaveAndNext = function(idx) {
  if (!MOCK_SESSION) return;
  delete MOCK_SESSION.marked[idx];
  mockNav(idx + 1 < MOCK_SESSION.questions.length ? idx + 1 : 0);
};

window.mockMarkAndNext = function(idx) {
  if (!MOCK_SESSION) return;
  MOCK_SESSION.marked[idx] = true;
  mockNav(idx + 1 < MOCK_SESSION.questions.length ? idx + 1 : 0);
};

function computeMockReport() {
  let score = 0, maxGradedMarks = 0, gradedCount = 0, attempted = 0, correct = 0, wrong = 0, negativeLost = 0;
  const wrongIds = [];
  const details = MOCK_SESSION.questions.map((q, idx) => {
    const sol = getSolution(q.id);
    const rawAns = MOCK_SESSION.answers[idx];
    const hasAns = mockHasAnswer(idx);
    if (hasAns) attempted++;
    let expected = sol ? (Array.isArray(sol.answer) ? sol.answer.join(", ") : String(sol.answer)) : "";
    let userAnswer = rawAns instanceof Set ? Array.from(rawAns).sort().join(",") : String(rawAns ?? "").trim();

    if (!sol) {
      return { q, attempted: hasAns, graded: false, isCorrect: false, delta: 0, userAnswer, expected: "" };
    }
    gradedCount++;
    maxGradedMarks += q.marks;
    if (!hasAns) {
      return { q, attempted: false, graded: true, isCorrect: false, delta: 0, userAnswer: "", expected };
    }
    const ev = evaluateAnswerMatch(q, sol, rawAns);
    if (ev.isCorrect) {
      correct++;
      score += q.marks;
      return { q, attempted: true, graded: true, isCorrect: true, delta: q.marks, userAnswer: ev.userAnswer, expected };
    }
    wrong++;
    wrongIds.push(q.id);
    const neg = q.type === "MCQ" ? (q.marks === 1 ? 1 / 3 : 2 / 3) : 0;
    score -= neg;
    negativeLost += neg;
    return { q, attempted: true, graded: true, isCorrect: false, delta: -neg, userAnswer: ev.userAnswer, expected };
  });

  const gradedAttempted = correct + wrong;
  const accuracyPct = gradedAttempted ? Math.round((correct / gradedAttempted) * 100) : 0;
  return {
    score: Math.round(score * 100) / 100,
    maxGradedMarks,
    gradedCount,
    attempted,
    unattempted: MOCK_SESSION.questions.length - attempted,
    correct,
    wrong,
    negativeLost: Math.round(negativeLost * 100) / 100,
    accuracyPct,
    wrongIds,
    timeTakenSec: 3 * 3600 - MOCK_SESSION.secondsLeft,
    details,
  };
}

function serializeMockReportForStorage(id, paperKey, report, timestamp = new Date().toISOString()) {
  return {
    id,
    paper: paperKey,
    date: getLocalDateStr(),
    timestamp,
    score: report.score,
    maxGradedMarks: report.maxGradedMarks,
    gradedCount: report.gradedCount,
    attempted: report.attempted,
    unattempted: report.unattempted,
    correct: report.correct,
    wrong: report.wrong,
    negativeLost: report.negativeLost,
    accuracyPct: report.accuracyPct,
    timeTakenSec: report.timeTakenSec,
    wrongIds: [...report.wrongIds],
    details: report.details.map(d => ({
      qid: d.q.id,
      qnum: d.q.qnum,
      marks: d.q.marks,
      type: d.q.type,
      topic_id: d.q.topic_id,
      attempted: d.attempted,
      graded: d.graded,
      isCorrect: d.isCorrect,
      delta: Math.round(d.delta * 100) / 100,
      userAnswer: d.userAnswer,
      expected: d.expected,
    })),
  };
}

function recomputeSavedMockFromSolutions(savedMock) {
  if (!Array.isArray(savedMock.details)) return savedMock;
  let score = 0, maxGradedMarks = 0, gradedCount = 0, attempted = 0, correct = 0, wrong = 0, negativeLost = 0;
  const wrongIds = [];
  const nextDetails = savedMock.details.map(d => {
    const q = PYQ_MAP[d.qid];
    const sol = getSolution(d.qid);
    const hasAns = Boolean(String(d.userAnswer || "").trim());
    if (hasAns) attempted++;
    if (!q || !sol) {
      return { ...d, attempted: hasAns, graded: false, isCorrect: false, delta: 0, expected: "" };
    }
    gradedCount++;
    maxGradedMarks += q.marks;
    const expected = Array.isArray(sol.answer) ? sol.answer.join(", ") : String(sol.answer);
    if (!hasAns) {
      return { ...d, attempted: false, graded: true, isCorrect: false, delta: 0, expected };
    }
    const rawAns = q.type === "NAT" ? d.userAnswer : String(d.userAnswer).split(",").filter(Boolean);
    const ev = evaluateAnswerMatch(q, sol, rawAns);
    if (ev.isCorrect) {
      correct++;
      score += q.marks;
      return { ...d, attempted: true, graded: true, isCorrect: true, delta: q.marks, expected };
    }
    wrong++;
    wrongIds.push(q.id);
    const neg = q.type === "MCQ" ? (q.marks === 1 ? 1 / 3 : 2 / 3) : 0;
    score -= neg;
    negativeLost += neg;
    return { ...d, attempted: true, graded: true, isCorrect: false, delta: Math.round(-neg * 100) / 100, expected };
  });
  const ga = correct + wrong;
  return {
    ...savedMock,
    score: Math.round(score * 100) / 100,
    maxGradedMarks,
    gradedCount,
    attempted,
    unattempted: nextDetails.length - attempted,
    correct,
    wrong,
    negativeLost: Math.round(negativeLost * 100) / 100,
    accuracyPct: ga ? Math.round((correct / ga) * 100) : 0,
    wrongIds,
    details: nextDetails,
  };
}

window.submitMockExam = function(autoSubmitted = false) {
  if (!MOCK_SESSION) return;
  if (!autoSubmitted && !confirm("Submit Mock Exam and calculate your GATE score?")) return;
  clearInterval(MOCK_CBT_INTERVAL);
  MOCK_CBT_INTERVAL = null;
  MOCK_SESSION.submitted = true;
  MOCK_SESSION.report = computeMockReport();

  if (!Array.isArray(PROGRESS.mock_scores)) PROGRESS.mock_scores = [];
  const mockId = `mock_${Date.now()}`;
  const stored = serializeMockReportForStorage(mockId, MOCK_SESSION.paperKey, MOCK_SESSION.report);
  PROGRESS.mock_scores.push(stored);
  SELECTED_MOCK_ID = mockId;
  persistProgress();
  renderDashboard();
  renderArchive();
  renderMocks();
  renderMockCbt();
};

window.autoGradeMockWithAi = async function() {
  if (!MOCK_SESSION?.report) return;
  if (!GEMINI_CFG.configured) {
    aiChatState.pendingAction = () => autoGradeMockWithAi();
    openGeminiModal();
    return;
  }
  const btn = document.getElementById("mockAutoGradeBtn");
  const targets = MOCK_SESSION.report.details.filter(d => !d.graded && d.attempted);
  if (!targets.length) return;
  if (btn) btn.disabled = true;
  let done = 0;
  for (const item of targets) {
    if (btn) btn.textContent = `⏳ Grading ${done + 1}/${targets.length}...`;
    try {
      const res = await fetch("/api/gemini/solve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ qid: item.q.id, force: false })
      });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "Failed");
      AI_CACHE[item.q.id] = data.solution;
      done++;
    } catch (err) {
      alert(`Stopped auto-grading at ${item.q.id}: ${err.message}`);
      break;
    }
  }
  MOCK_SESSION.report = computeMockReport();
  if (PROGRESS.mock_scores?.length) {
    const idx = PROGRESS.mock_scores.length - 1;
    const prev = PROGRESS.mock_scores[idx];
    PROGRESS.mock_scores[idx] = serializeMockReportForStorage(prev.id, prev.paper, MOCK_SESSION.report, prev.timestamp);
    persistProgress();
  }
  renderDashboard();
  renderArchive();
  renderMocks();
  renderMockCbt();
};

window.addMockWrongToVault = function() {
  if (!MOCK_SESSION?.report?.wrongIds?.length) return;
  MOCK_SESSION.report.wrongIds.forEach(qid => {
    PROGRESS.pyq_status[qid] = "wrong";
  });
  persistProgress();
  updateTopbar();
  renderVault();
  alert(`Added ${MOCK_SESSION.report.wrongIds.length} wrong question(s) to your Revision Vault!`);
};

/* TAB 6: SAVED MOCK EXAM HISTORY & REVIEW */
window.selectSavedMock = function(id) {
  SELECTED_MOCK_ID = id;
  MOCK_DETAIL_FILTER = "all";
  renderMocks();
};

window.setMockDetailFilter = function(mode) {
  MOCK_DETAIL_FILTER = mode;
  renderMocks();
};

window.deleteSavedMock = function(id) {
  if (!confirm("Delete this saved Mock Exam report permanently?")) return;
  PROGRESS.mock_scores = (PROGRESS.mock_scores || []).filter(m => m.id !== id);
  if (SELECTED_MOCK_ID === id) {
    SELECTED_MOCK_ID = PROGRESS.mock_scores.length ? PROGRESS.mock_scores[PROGRESS.mock_scores.length - 1].id : null;
  }
  persistProgress();
  renderDashboard();
  renderArchive();
  renderMocks();
};

window.sendSavedMockWrongToVault = function(id) {
  const m = (PROGRESS.mock_scores || []).find(x => x.id === id);
  if (!m) return;
  const wrongIds = m.wrongIds || (m.details || []).filter(d => d.graded && d.attempted && !d.isCorrect).map(d => d.qid);
  if (!wrongIds.length) return;
  wrongIds.forEach(qid => { PROGRESS.pyq_status[qid] = "wrong"; });
  persistProgress();
  updateTopbar();
  renderVault();
  alert(`Added ${wrongIds.length} wrong question(s) to Revision Vault!`);
};

window.autoGradeSavedMockWithAi = async function(id) {
  const idx = (PROGRESS.mock_scores || []).findIndex(x => x.id === id);
  if (idx < 0) return;
  const m = PROGRESS.mock_scores[idx];
  const targets = (m.details || []).filter(d => !d.graded && d.attempted);
  if (!targets.length) return;
  if (!GEMINI_CFG.configured) {
    aiChatState.pendingAction = () => autoGradeSavedMockWithAi(id);
    openGeminiModal();
    return;
  }
  const btn = document.getElementById("savedMockAiGradeBtn");
  if (btn) btn.disabled = true;
  let done = 0;
  for (const d of targets) {
    if (btn) btn.textContent = `⏳ Grading ${done + 1}/${targets.length}...`;
    try {
      const res = await fetch("/api/gemini/solve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ qid: d.qid, force: false })
      });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "Failed");
      AI_CACHE[d.qid] = data.solution;
      done++;
    } catch (err) {
      alert(`Stopped auto-grading at ${d.qid}: ${err.message}`);
      break;
    }
  }
  PROGRESS.mock_scores[idx] = recomputeSavedMockFromSolutions(PROGRESS.mock_scores[idx]);
  persistProgress();
  renderDashboard();
  renderArchive();
  renderMocks();
};

function renderMocks() {
  const kpiEl = document.getElementById("mocksSummaryKpis");
  const listEl = document.getElementById("mockAttemptsList");
  const badgeEl = document.getElementById("mockAttemptsCountBadge");
  const detailEl = document.getElementById("mockDetailPanel");
  if (!kpiEl || !listEl || !detailEl) return;

  const scores = [...(PROGRESS.mock_scores || [])];
  if (badgeEl) badgeEl.textContent = `${scores.length} exam${scores.length === 1 ? "" : "s"}`;

  const totalExams = scores.length;
  const bestScore = totalExams ? Math.max(...scores.map(s => Number(s.score || 0))) : 0;
  const avgAcc = totalExams ? Math.round(scores.reduce((a, b) => a + Number(b.accuracyPct || 0), 0) / totalExams) : 0;
  const totalNeg = scores.reduce((a, b) => a + Number(b.negativeLost || 0), 0);

  kpiEl.innerHTML = `
    <div class="kpi-card">
      <div class="kpi-title">Mock Exams Completed</div>
      <div class="kpi-value">${totalExams}</div>
      <div class="kpi-sub">Target: 6 full papers (2024–2026)</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-title">Highest Mock Score</div>
      <div class="kpi-value">${totalExams ? bestScore.toFixed(2) : "—"}</div>
      <div class="kpi-sub">${totalExams ? "Best net marks in a Mock CBT" : "Take your first mock to benchmark"}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-title">Average Accuracy</div>
      <div class="kpi-value">${totalExams ? `${avgAcc}%` : "—"}</div>
      <div class="kpi-sub">Across all graded mock questions</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-title">Total Negative Marks Lost</div>
      <div class="kpi-value">-${totalNeg.toFixed(2)}</div>
      <div class="kpi-sub">Aim to reduce MCQ guesswork</div>
    </div>
  `;

  if (!totalExams) {
    listEl.innerHTML = `<p class="muted">No mock exams saved yet. Choose a paper above and click <strong>Start New 65-Q Mock CBT</strong>.</p>`;
    detailEl.innerHTML = `
      <h3>🔍 Exam Breakdown</h3>
      <p class="muted mt-6">When you submit a 65-question Mock CBT, your score, negative marks, GA vs CS split, and every question response will stay saved here permanently.</p>
    `;
    return;
  }

  if (!SELECTED_MOCK_ID || !scores.some(s => s.id === SELECTED_MOCK_ID)) {
    SELECTED_MOCK_ID = scores[scores.length - 1].id;
  }

  const ordered = [...scores].reverse();
  listEl.innerHTML = ordered.map(m => {
    const isAct = m.id === SELECTED_MOCK_ID;
    const when = m.timestamp ? new Date(m.timestamp).toLocaleString() : (m.date || "");
    const timeUsed = m.timeTakenSec != null ? fmtHms(m.timeTakenSec) : "—";
    return `
      <div class="mock-attempt-row ${isAct ? "active" : ""}" onclick="selectSavedMock('${escapeHtml(m.id)}')">
        <div>
          <div style="font-weight:700;font-size:0.94rem;">${escapeHtml(m.paper)} <span class="badge badge-info" style="margin-left:6px;">${m.accuracyPct || 0}% acc</span></div>
          <div class="muted" style="font-size:0.76rem;margin-top:3px;">${escapeHtml(when)} • Time: ${timeUsed}</div>
          <div class="muted" style="font-size:0.76rem;">${m.correct || 0}✓ Correct • ${m.wrong || 0}✗ Wrong • Neg: -${Number(m.negativeLost || 0).toFixed(2)}</div>
        </div>
        <div class="btn-row">
          <span class="badge badge-success" style="font-size:0.84rem;">${Number(m.score || 0).toFixed(2)} / ${m.maxGradedMarks || 100}</span>
          <button class="btn btn-sm btn-danger" onclick="event.stopPropagation(); deleteSavedMock('${escapeHtml(m.id)}')" title="Delete saved report">🗑</button>
        </div>
      </div>
    `;
  }).join("");

  const sel = scores.find(s => s.id === SELECTED_MOCK_ID) || ordered[0];
  const details = Array.isArray(sel.details) ? sel.details : null;
  if (!details) {
    detailEl.innerHTML = `
      <div class="card-header">
        <h3>📊 ${escapeHtml(sel.paper)} — ${Number(sel.score || 0).toFixed(2)} / ${sel.maxGradedMarks || 100}</h3>
        <span class="badge badge-info">${sel.accuracyPct || 0}% accuracy</span>
      </div>
      <p class="muted mt-6">Summary: ${sel.correct} correct, ${sel.wrong} wrong. Question-by-question snapshots are stored for exams submitted after this update.</p>
    `;
    return;
  }

  const gaItems = details.filter(d => d.qnum <= 10 && d.graded);
  const csItems = details.filter(d => d.qnum > 10 && d.graded);
  const gaScore = gaItems.reduce((a, b) => a + Number(b.delta || 0), 0);
  const gaMax = gaItems.reduce((a, b) => a + Number(b.marks || 0), 0);
  const csScore = csItems.reduce((a, b) => a + Number(b.delta || 0), 0);
  const csMax = csItems.reduce((a, b) => a + Number(b.marks || 0), 0);
  const ungradedAttempted = details.filter(d => !d.graded && d.attempted).length;
  const wrongIds = sel.wrongIds || details.filter(d => d.graded && d.attempted && !d.isCorrect).map(d => d.qid);

  const visibleDetails = details.filter(d => {
    if (MOCK_DETAIL_FILTER === "wrong") return d.graded && d.attempted && !d.isCorrect;
    if (MOCK_DETAIL_FILTER === "correct") return d.graded && d.isCorrect;
    if (MOCK_DETAIL_FILTER === "skipped") return !d.attempted;
    if (MOCK_DETAIL_FILTER === "ungraded") return !d.graded && d.attempted;
    return true;
  });

  detailEl.innerHTML = `
    <div class="card-header">
      <div>
        <h3>📊 ${escapeHtml(sel.paper)} — Net Score: ${Number(sel.score || 0).toFixed(2)} / ${sel.maxGradedMarks}</h3>
        <div class="muted" style="font-size:0.78rem;margin-top:3px;">
          GA: <strong>${gaScore.toFixed(2)} / ${gaMax}</strong> • CS: <strong>${csScore.toFixed(2)} / ${csMax}</strong> • Negative Lost: <strong>-${Number(sel.negativeLost || 0).toFixed(2)}</strong>
        </div>
      </div>
      <div class="btn-row">
        ${wrongIds.length ? `<button class="btn btn-sm btn-accent" onclick="sendSavedMockWrongToVault('${escapeHtml(sel.id)}')">★ Send ${wrongIds.length} Wrong to Vault</button>` : ""}
        ${ungradedAttempted > 0 ? `<button class="btn btn-sm btn-ai" id="savedMockAiGradeBtn" onclick="autoGradeSavedMockWithAi('${escapeHtml(sel.id)}')">✨ AI-Grade ${ungradedAttempted} Attempted Qs</button>` : ""}
      </div>
    </div>

    <div class="btn-row mt-6" style="margin-bottom:10px;">
      ${[
        ["all", `All (${details.length})`],
        ["wrong", `Wrong (${wrongIds.length})`],
        ["correct", `Correct (${sel.correct || 0})`],
        ["skipped", `Skipped (${details.filter(d => !d.attempted).length})`],
        ...(ungradedAttempted ? [["ungraded", `Needs Key (${ungradedAttempted})`]] : [])
      ].map(([mode, label]) => `
        <button class="btn btn-sm ${MOCK_DETAIL_FILTER === mode ? "btn-accent" : "btn-ghost"}" onclick="setMockDetailFilter('${mode}')">${label}</button>
      `).join("")}
    </div>

    <div class="deadline-list" style="max-height:540px;">
      ${visibleDetails.map(d => {
        const q = PYQ_MAP[d.qid];
        const topicTitle = TOPIC_MAP[d.topic_id]?.title || d.topic_id;
        return `
          <div class="deadline-item" style="cursor:default;align-items:flex-start;">
            <div>
              <div>
                <strong>Q.${d.qnum}</strong> (${d.marks}m ${d.type}) •
                <span class="topic-pill" onclick="openTopic('${d.topic_id}')">${escapeHtml(topicTitle.split("(")[0].trim())}</span>
              </div>
              <div class="muted" style="font-size:0.78rem;margin-top:4px;">
                Your answer: <strong>${escapeHtml(d.userAnswer || "—")}</strong>
                ${d.expected ? ` • Expected: <strong>${escapeHtml(d.expected)}</strong>` : ""}
              </div>
              <div class="btn-row mt-6">
                ${q?.image ? `<button class="btn btn-sm btn-ghost" onclick="openImgModal('${q.image}')">🖼 View Q</button>` : ""}
                <button class="btn btn-sm btn-ai" onclick="openAiChat('${d.qid}', '${d.topic_id}')">🤖 Ask AI</button>
              </div>
            </div>
            <div>
              ${!d.attempted ? `<span class="badge badge-info">Skipped (0)</span>`
                : !d.graded ? `<span class="badge badge-warn">No Key Yet</span>`
                : d.isCorrect ? `<span class="badge badge-success">+${Number(d.delta).toFixed(2)} ✓</span>`
                : `<span class="badge badge-danger">${Number(d.delta).toFixed(2)} ✗</span>`}
            </div>
          </div>
        `;
      }).join("") || `<p class="muted">No questions match this filter.</p>`}
    </div>
  `;
}

initApp();

// app.js - the browser side of SF Learning Hub.
// 1) Portal: shows directories, article lists and articles (hash routing: #/dir/payroll).
// 2) Chat widget: sends questions to /api/chat/stream and shows the answer as it streams in.

const $ = (id) => document.getElementById(id);
const state = { directories: [], allArticles: [], sessionId: newSessionId(), busy: false };

function newSessionId() {
  return (crypto.randomUUID ? crypto.randomUUID() : String(Date.now() + Math.random()));
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

async function api(path, options) {
  const res = await fetch(path, options);
  if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
  return res.json();
}

// ------------------------------------------------------------------ portal
async function init() {
  state.directories = await api("/api/directories");
  state.allArticles = await api("/api/articles");
  renderSidenav();
  const filter = $("dirFilter");
  state.directories.forEach((d) => filter.add(new Option(`${d.icon} ${d.name}`, d.name)));
  window.addEventListener("hashchange", route);
  route();
  renderSuggestions();
  addBotMessage("Hi! I'm the Hub Assistant. Ask me anything about our HR policies, payroll, benefits, IT or travel rules. I'll answer from the knowledge base and show my sources.");
}

function renderSidenav(activeSlug) {
  $("sidenav").innerHTML =
    `<a href="#/" class="${!activeSlug ? "active" : ""}">🏠 Home</a>` +
    state.directories.map((d) =>
      `<a href="#/dir/${d.slug}" class="${d.slug === activeSlug ? "active" : ""}">${d.icon} ${esc(d.name)}<span class="count">${d.article_count}</span></a>`
    ).join("");
}

async function route() {
  const [, kind, id] = (location.hash || "#/").split("/");
  window.scrollTo(0, 0);
  if (kind === "dir") return showDirectory(id);
  if (kind === "article") return showArticle(decodeURIComponent(id));
  showHome();
}

function showHome() {
  renderSidenav();
  $("content").innerHTML = `
    <section class="hero">
      <h1>Welcome back, Jamie 👋</h1>
      <p>Browse ${state.allArticles.length} knowledge base articles across ${state.directories.length} directories, or ask the Hub Assistant.</p>
    </section>
    <div class="tiles">
      ${state.directories.map((d) => `
        <a class="tile" href="#/dir/${d.slug}">
          <div class="icon">${d.icon}</div>
          <h3>${esc(d.name)}</h3>
          <p>${esc(d.description)}</p>
          <div class="meta">${d.article_count} articles →</div>
        </a>`).join("")}
    </div>`;
}

async function showDirectory(slug) {
  const d = state.directories.find((x) => x.slug === slug);
  if (!d) return showHome();
  renderSidenav(slug);
  const list = await api(`/api/articles?directory=${encodeURIComponent(d.name)}`);
  $("content").innerHTML = `
    <div class="crumbs"><a href="#/">Home</a> › ${esc(d.name)}</div>
    <h1>${d.icon} ${esc(d.name)}</h1>
    <p style="color:var(--muted)">${esc(d.description)}</p>
    <div class="article-list">
      ${list.map((a) => `
        <a class="article-card" href="#/article/${encodeURIComponent(a.article_id)}">
          <h3>${esc(a.title)}</h3>
          <p><span class="badge">${esc(a.article_id)}</span>${esc(a.summary)}</p>
        </a>`).join("")}
    </div>`;
}

async function showArticle(id) {
  const a = await api(`/api/articles/${encodeURIComponent(id)}`);
  const d = state.directories.find((x) => x.name === a.directory) || {};
  renderSidenav(d.slug);
  $("content").innerHTML = `
    <div class="crumbs"><a href="#/">Home</a> › <a href="#/dir/${d.slug}">${esc(a.directory)}</a> › ${esc(a.article_id)}</div>
    <article class="article">
      <div class="article-meta"><span class="badge">${esc(a.article_id)}</span>
        Owner: ${esc(a.owner)} · Last updated: ${esc(a.last_updated)} · ${a.word_count} words</div>
      ${a.html}
      <div class="ask-about"><button class="btn" id="askAbout">💬 Ask the assistant about this topic</button></div>
    </article>`;
  $("askAbout").onclick = () => {
    openChat();
    $("dirFilter").value = a.directory;
    $("chatInput").value = `Summarize the key points of "${a.title}"`;
    $("chatInput").focus();
  };
}

// Search box: filters article titles/tags in the browser (simple keyword search)
$("searchBox").addEventListener("input", (e) => {
  const q = e.target.value.trim().toLowerCase();
  const box = $("searchResults");
  if (q.length < 2) { box.hidden = true; return; }
  const hits = state.allArticles.filter((a) =>
    (a.title + " " + (a.tags || "") + " " + (a.summary || "")).toLowerCase().includes(q)).slice(0, 8);
  box.innerHTML = hits.length
    ? hits.map((a) => `<a href="#/article/${encodeURIComponent(a.article_id)}">${esc(a.title)}<br><small>${esc(a.article_id)} · ${esc(a.directory)}</small></a>`).join("")
    : `<a>No titles match. Try asking the Hub Assistant instead 💬</a>`;
  box.hidden = false;
});
document.addEventListener("click", (e) => { if (!e.target.closest(".search")) $("searchResults").hidden = true; });

// ------------------------------------------------------------------ chat
const SUGGESTIONS = [
  "When is payday and how do I read my payslip?",
  "How many vacation days do I get?",
  "What is the 401(k) company match?",
  "How do I report a phishing email?",
  "What is the hotel limit for business travel?",
];

function renderSuggestions() {
  $("suggestions").innerHTML = SUGGESTIONS.map((s) => `<button type="button">${esc(s)}</button>`).join("");
  $("suggestions").querySelectorAll("button").forEach((b) => (b.onclick = () => sendQuestion(b.textContent)));
}

function openChat() { $("chatPanel").hidden = false; $("chatLauncher").hidden = true; $("chatInput").focus(); }
function closeChat() { $("chatPanel").hidden = true; $("chatLauncher").hidden = false; }
$("chatLauncher").onclick = openChat;
$("chatClose").onclick = closeChat;
$("chatReset").onclick = async () => {
  await api("/api/chat/reset", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ session_id: state.sessionId }) });
  state.sessionId = newSessionId();
  $("chatMessages").innerHTML = "";
  renderSuggestions();
  addBotMessage("New conversation started. I've forgotten our previous chat.");
};

function addUserMessage(text) {
  const div = document.createElement("div");
  div.className = "msg user";
  div.textContent = text;
  $("chatMessages").appendChild(div);
  scrollChat();
}

function addBotMessage(text) {
  const div = document.createElement("div");
  div.className = "msg bot";
  div.innerHTML = formatAnswer(text);
  $("chatMessages").appendChild(div);
  scrollChat();
  return div;
}

function scrollChat() { const m = $("chatMessages"); m.scrollTop = m.scrollHeight; }

// Very small Markdown-ish formatter: **bold**, bullet lists, and [KB-XXX-000] citations as links.
function formatAnswer(text) {
  const lines = esc(text).split("\n");
  let html = "", inList = false;
  for (const raw of lines) {
    const line = raw.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    const bullet = line.match(/^\s*(?:[-*•]|\d+\.)\s+(.*)/);
    if (bullet) { if (!inList) { html += "<ul>"; inList = true; } html += `<li>${bullet[1]}</li>`; }
    else { if (inList) { html += "</ul>"; inList = false; } if (line.trim()) html += `<p style="margin:4px 0">${line}</p>`; }
  }
  if (inList) html += "</ul>";
  return html.replace(/\[(KB-[A-Z]{3}-\d{3})\]/g, `<a class="cite" href="#/article/$1" title="Open article">$1</a>`);
}

function renderSources(div, sources, standalone, question) {
  let extra = "";
  if (standalone && standalone.trim() !== question.trim()) extra += `<div class="searched">🔎 Searched for: "${esc(standalone)}"</div>`;
  if (sources.length) {
    extra += `<div class="sources"><strong>Sources</strong>${sources.map((s) =>
      `<a href="#/article/${encodeURIComponent(s.article_id)}">📄 ${esc(s.article_id)} · ${esc(s.title)} <span class="score">(match ${Math.round(s.score * 100)}%)</span></a>`).join("")}</div>`;
  }
  div.insertAdjacentHTML("beforeend", extra);
}

async function sendQuestion(question) {
  if (state.busy || !question.trim()) return;
  state.busy = true;
  $("chatSend").disabled = true;
  $("suggestions").innerHTML = "";
  addUserMessage(question);
  const div = addBotMessage("");
  div.classList.add("typing");
  div.innerHTML = "<em>Searching the knowledge base…</em>";

  let answer = "", sources = [], standalone = "";
  try {
    const res = await fetch("/api/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, session_id: state.sessionId, directory: $("dirFilter").value || null }),
    });
    if (!res.ok) throw new Error(await res.text());
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop();
      for (const line of lines) {
        if (!line.trim()) continue;
        const ev = JSON.parse(line);
        if (ev.type === "sources") { sources = ev.sources; standalone = ev.standalone_question; div.innerHTML = "<em>Writing an answer…</em>"; }
        if (ev.type === "token") { answer += ev.text; div.innerHTML = formatAnswer(answer); scrollChat(); }
        if (ev.type === "error") throw new Error(ev.message);
      }
    }
    div.classList.remove("typing");
    div.innerHTML = formatAnswer(answer);
    renderSources(div, sources, standalone, question);
  } catch (err) {
    div.classList.remove("typing");
    div.innerHTML = `⚠️ Something went wrong: ${esc(err.message)}<br><small>Is Ollama running? Check the terminal where uvicorn runs.</small>`;
  } finally {
    state.busy = false;
    $("chatSend").disabled = false;
    scrollChat();
  }
}

$("chatForm").addEventListener("submit", (e) => {
  e.preventDefault();
  const q = $("chatInput").value;
  $("chatInput").value = "";
  sendQuestion(q);
});

init().catch((err) => {
  $("content").innerHTML = `<div class="article"><h2>⚠️ Could not load the portal</h2><p>${esc(err.message)}</p>
  <p>Did you run <code>python -m scripts.ingest</code>? Is the database running?</p></div>`;
});

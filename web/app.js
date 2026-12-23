const $ = (s) => document.querySelector(s),
  full = document.body.classList.contains("full");
const icon = (d) =>
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + d + '"/></svg>';
const thumb = icon("M2 10h4v11H2z M6 11l5-8q3-2 2 6h7q2 0 1 4l-2 8H6");
document.body.insertAdjacentHTML(
  "beforeend",
  '<button id="launch" aria-label="Open CloudAssist">' +
    icon("M3 4h18v13H9l-6 4Z M7 9h10M7 13h6") +
    'CloudAssist</button><div class="panel" role="region" aria-label="CloudAssist"><div class="bar"><b>CloudAssist</b><button id="clear">Clear</button>' +
    (full
      ? ""
      : '<a href="chat.html">Expand →</a><button id="close" aria-label="Minimize">−</button>') +
    '</div><div class="feed" role="log"></div><div class="status" role="status"></div><div class="choices"></div><form><input maxlength="600" required aria-label="Message" placeholder="Ask about a website…" autocomplete="off"><button class="primary" aria-label="Send">' +
    icon("M12 21V3M4 11l8-8 8 8") +
    "</button></form></div>",
);
const feed = $(".feed"),
  field = $("input"),
  statusLine = $(".status"),
  panel = $(".panel");
let state = JSON.parse(sessionStorage.getItem("duo") || "null"),
  busy = false;
function fresh() {
  state = {
    session: crypto.randomUUID(),
    messages: [
      {
        text: "Hi, I’m WebDuo’s automated assistant. Ask about prices, hosting or a project. Demo terms apply. Please leave out private details.",
        time: Date.now(),
      },
    ],
  };
  render();
}
function render() {
  state.messages = state.messages.slice(-80);
  sessionStorage.setItem("duo", JSON.stringify(state));
  feed.replaceChildren();
  for (const m of state.messages) {
    const box = document.createElement("div");
    box.className = m.mine ? "msg mine" : "msg";
    box.textContent = m.text;
    const row = document.createElement("div"),
      stamp = document.createElement("time");
    stamp.textContent = new Date(m.time).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });
    row.append(stamp);
    if (m.id)
      for (const positive of [true, false]) {
        const btn = document.createElement("button");
        btn.innerHTML = positive
          ? thumb
          : thumb.replace("<path", '<path transform="rotate(180 12 12)"');
        btn.setAttribute("aria-label", positive ? "Helpful" : "Not helpful");
        btn.setAttribute("aria-pressed", m.vote === positive);
        btn.onclick = async () => {
          if (busy) return;
          lock(true);
          try {
            await post("feedback", { id: m.id, positive });
            m.vote = positive;
            render();
            statusLine.textContent = "Feedback saved.";
          } catch {
            statusLine.textContent = "Could not save. Try again.";
          } finally {
            lock(false);
          }
        };
        row.append(btn);
      }
    box.append(row);
    feed.append(box);
  }
  feed.scrollTop = feed.scrollHeight;
}
function lock(value) {
  busy = value;
  panel
    .querySelectorAll("button:not(#close)")
    .forEach((b) => (b.disabled = value));
}
async function post(route, body) {
  const res = await fetch("/api/" + route, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ...body, session: state.session }),
    signal: AbortSignal.timeout(12000),
  });
  if (!res.ok) throw Error();
  return res.json();
}
async function ask(message) {
  if (busy || !message.trim()) return;
  field.value = "";
  lock(true);
  state.messages.push({ text: message, mine: true, time: Date.now() });
  render();
  statusLine.textContent = "CloudAssist is typing…";
  try {
    const r = await post("chat", { message });
    state.messages.push({ text: r.answer, id: r.id, time: Date.now() });
    statusLine.textContent = "";
    render();
  } catch {
    statusLine.textContent = "No reply. Check your connection and retry.";
    field.value = message;
  } finally {
    lock(false);
    if (!panel.hidden) field.focus();
  }
}
function toggle(open) {
  panel.hidden = !open;
  $("#launch").hidden = open;
  if (open) {
    feed.scrollTop = feed.scrollHeight;
    field.focus();
  } else $("#launch").focus();
}
if (state) render();
else fresh();
toggle(full);
$("#clear").onclick = () => {
  fresh();
  statusLine.textContent = "";
  field.value = "";
  field.focus();
};
$("form").onsubmit = (e) => {
  e.preventDefault();
  ask(field.value);
};
for (const q of ["Pricing", "Delivery", "Services", "Contact"]) {
  const b = document.createElement("button");
  b.textContent = q;
  b.onclick = () => ask(q);
  $(".choices").append(b);
}
if (!full) {
  $("#launch").onclick = () => toggle(true);
  $("#close").onclick = () => toggle(false);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !panel.hidden) toggle(false);
  });
  document.querySelectorAll(".ask").forEach(
    (b) =>
      (b.onclick = () => {
        toggle(true);
        ask(b.dataset.q || "What are the project steps?");
      }),
  );
  $("#menu").onclick = () =>
    $("#menu").setAttribute("aria-expanded", $("nav").classList.toggle("open"));
  $("nav").onclick = () => {
    if ($("nav").classList.contains("open")) $("#menu").click();
  };
  fetch("/api/config")
    .then((r) => r.json())
    .then((c) => {
      $("[data-price]").textContent = c.price;
      $("[data-contact]").textContent = c.contact;
    })
    .catch(() => {
      $("[data-price]").textContent = "Unavailable";
      $("[data-contact]").textContent = "Unable to load contact details.";
    });
}

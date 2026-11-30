const form = document.querySelector("form");
const question = document.querySelector("#question");
const log = document.querySelector("#messages");
const statusLabel = document.querySelector("#status");
let topic = "";
let practice = "";
let busy = false;

function message(author, text) {
  const item = document.createElement("article");
  const label = document.createElement("strong");
  const body = document.createElement("p");
  label.textContent = author;
  body.textContent = text;
  item.append(label, body);
  log.append(item);
  log.scrollTop = log.scrollHeight;
  return item;
}

async function ask(text) {
  if (!text.trim() || busy) return;
  busy = true;
  const controls = document.querySelectorAll("form input, form button, .suggestion");
  controls.forEach(control => { control.disabled = true; });
  log.querySelector(".welcome")?.remove();
  message("You", text);
  question.value = "";
  statusLabel.textContent = "Finding an answer…";
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({project: document.body.dataset.project, question: text, topic, practice,
        generate: document.querySelector("#generate").checked})
    });
    if (!response.ok) throw new Error();
    const data = await response.json();
    topic = data.topic;
    practice = data.practice;
    const item = message(data.mode, data.answer);
    if (data.source) {
      const link = document.createElement("a");
      link.textContent = data.source.title + " ↗";
      link.href = data.source.url;
      link.target = "_blank";
      link.rel = "noopener";
      item.append(link);
    }
    log.scrollTop = log.scrollHeight;
    statusLabel.textContent = "";
  } catch {
    statusLabel.textContent = "Couldn’t reach the chatbot server. Start serve.py and try again.";
    question.value = text;
  } finally {
    busy = false;
    controls.forEach(control => { control.disabled = false; });
    question.focus();
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  ask(question.value.trim());
});
document.querySelectorAll(".suggestion").forEach(button => {
  button.addEventListener("click", () => ask(button.textContent));
});

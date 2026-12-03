const form = document.getElementById("trip-form");
const submitBtn = document.getElementById("submit-btn");
const statusBar = document.getElementById("status-bar");
const toolsBadges = document.getElementById("tools-badges");
const resultEl = document.getElementById("result");
const copyBtn = document.getElementById("copy-btn");

let latestMarkdownText = "";

function setStatus(message, isError = false) {
  statusBar.textContent = message;
  statusBar.classList.remove("hidden");
  statusBar.style.background = isError
    ? "rgba(239, 68, 68, 0.14)"
    : "rgba(56, 189, 248, 0.12)";
  statusBar.style.color = isError ? "#f87171" : "var(--accent)";
}

function setCopyVisible(visible) {
  if (!copyBtn) return;
  copyBtn.classList.toggle("hidden", !visible);
}

function renderAgentBadges(traces = []) {
  toolsBadges.innerHTML = "";
  if (!Array.isArray(traces) || traces.length === 0) return;

  traces.forEach((trace) => {
    const pill = document.createElement("span");
    pill.className = "tool-pill";
    const name = trace.agent || trace.node || "Agent";
    const status = trace.status ? ` • ${trace.status}` : "";
    pill.textContent = `${name}${status}`;
    toolsBadges.appendChild(pill);
  });
}

async function copyTextToClipboard(text) {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }
  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.style.position = "fixed";
  textarea.style.opacity = "0";
  document.body.appendChild(textarea);
  textarea.focus();
  textarea.select();
  const ok = document.execCommand("copy");
  document.body.removeChild(textarea);
  if (!ok) {
    throw new Error("Copy command failed");
  }
}

copyBtn?.addEventListener("click", async () => {
  if (!latestMarkdownText) return;
  const originalLabel = copyBtn.textContent || "Copy";
  try {
    await copyTextToClipboard(latestMarkdownText);
    copyBtn.textContent = "Copied!";
  } catch {
    copyBtn.textContent = "Failed";
  }
  setTimeout(() => {
    copyBtn.textContent = originalLabel;
  }, 1500);
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const payload = {
    origin_city: document.getElementById("origin").value.trim(),
    destination: document.getElementById("destination").value.trim(),
    days: Number(document.getElementById("days").value),
    budget_inr: Number(document.getElementById("budget_inr").value),
    travel_style: document.getElementById("travel_style").value,
    food_pref: document.getElementById("food_pref").value,
    interests:
      document.getElementById("interests").value.trim() ||
      "Affordable stays, scenic viewpoints, local food",
  };

  latestMarkdownText = "";
  setCopyVisible(false);
  submitBtn.disabled = true;
  submitBtn.textContent = "Generating...";
  toolsBadges.innerHTML = "";
  setStatus(
    `Planning your ${payload.days}-day trip from ${payload.origin_city} to ${payload.destination}...`
  );
  resultEl.innerHTML =
    '<p class="placeholder">Checking weather, landmarks, stays, and INR logistics...</p>';

  try {
    const response = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      const errorMsg =
        typeof data.detail === "string"
          ? data.detail
          : JSON.stringify(data.detail || "Failed to generate itinerary.");
      throw new Error(errorMsg);
    }

    renderAgentBadges(data.agents_trace);

    const markdownText = data.plan || "No itinerary returned.";
    latestMarkdownText = markdownText;
    resultEl.innerHTML = window.marked
      ? window.marked.parse(markdownText)
      : `<pre>${markdownText}</pre>`;

    if (markdownText.trim() && data.plan) {
      setCopyVisible(true);
    }

    setStatus(
      `Itinerary ready for ${payload.destination} (${payload.days} days • ₹${payload.budget_inr.toLocaleString("en-IN")}).`
    );
  } catch (err) {
    setStatus(`Error: ${err.message}`, true);
    resultEl.innerHTML = `<p class="placeholder">Could not generate itinerary. Please check your inputs or backend logs and try again.</p>`;
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Generate";
  }
});
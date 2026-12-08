const API = "http://127.0.0.1:8000";

const $ = (id) => document.getElementById(id);
const statusEl = $("status");
const messageEl = $("message");

function setMessage(text, kind = "") {
  messageEl.textContent = text;
  messageEl.className = `message ${kind}`;
}

async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) }
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed: ${response.status}`);
  return data;
}

function setConnected(email) {
  statusEl.textContent = "Connected";
  statusEl.className = "status online";
  $("accountEmail").textContent = email || "Gmail connected";
}

async function refreshReport() {
  setMessage("Loading Gmail report...");
  try {
    const data = await api("/api/report");
    setConnected(data.email);
    $("total").textContent = Number(data.total).toLocaleString();
    $("spam").textContent = Number(data.spam).toLocaleString();
    $("notSpam").textContent = Number(data.not_spam).toLocaleString();
    setMessage("Gmail report updated.", "success");
  } catch (err) {
    statusEl.textContent = "Offline";
    statusEl.className = "status offline";
    $("accountEmail").textContent = "Backend unavailable";
    setMessage(err.message + " Start the Python backend first.", "error");
  }
}

$("refreshBtn").addEventListener("click", refreshReport);

$("previewReadBtn").addEventListener("click", async () => {
  try {
    const data = await api("/api/read/preview");
    $("readPreview").classList.remove("hidden");
    $("readPreview").textContent =
      `${data.count} read Inbox message(s) found. Maximum ${data.maximum_per_action} will be moved per action.`;
    $("readConfirm").classList.remove("hidden");
    setMessage("Preview ready. No emails have been moved.");
  } catch (err) { setMessage(err.message, "error"); }
});

$("moveBtn").addEventListener("click", async () => {
  if ($("moveInput").value !== "MOVE") {
    setMessage("Type MOVE to confirm.", "error"); return;
  }
  $("moveBtn").disabled = true;
  try {
    const data = await api("/api/read/trash", {
      method: "POST",
      body: JSON.stringify({ confirmation: "MOVE" })
    });
    setMessage(data.message, "success");
    $("readConfirm").classList.add("hidden");
    $("moveInput").value = "";
    await refreshReport();
  } catch (err) { setMessage(err.message, "error"); }
  finally { $("moveBtn").disabled = false; }
});

$("previewTrashBtn").addEventListener("click", async () => {
  try {
    const data = await api("/api/trash/preview");
    const preview = $("trashPreview");
    preview.replaceChildren();
    preview.classList.remove("hidden");

    if (!data.selected.length) {
      preview.textContent = "Trash is empty.";
      $("deleteConfirm").classList.add("hidden");
      return;
    }

    data.selected.forEach((item) => {
      const row = document.createElement("div");
      row.className = "item";
      const subject = document.createElement("b");
      subject.textContent = item.subject;
      const from = document.createElement("div");
      from.textContent = `From: ${item.from}`;
      const snippet = document.createElement("div");
      snippet.textContent = item.snippet;
      row.append(subject, from, snippet);
      preview.append(row);
    });

    $("deleteConfirm").classList.remove("hidden");
    setMessage("Review the selected messages before deletion.");
  } catch (err) { setMessage(err.message, "error"); }
});

$("deleteBtn").addEventListener("click", async () => {
  if ($("deleteInput").value !== "DELETE") {
    setMessage("Type DELETE to confirm permanent deletion.", "error"); return;
  }
  $("deleteBtn").disabled = true;
  try {
    const data = await api("/api/trash/delete", {
      method: "POST",
      body: JSON.stringify({ confirmation: "DELETE" })
    });
    setMessage(data.message, "success");
    $("deleteConfirm").classList.add("hidden");
    $("deleteInput").value = "";
    $("trashPreview").classList.add("hidden");
    await refreshReport();
  } catch (err) { setMessage(err.message, "error"); }
  finally { $("deleteBtn").disabled = false; }
});

$("sendTestBtn").addEventListener("click", async () => {
  $("sendTestBtn").disabled = true;
  try {
    const data = await api("/api/send-test", { method: "POST" });
    setMessage(`Test email sent to ${data.recipient}.`, "success");
  } catch (err) { setMessage(err.message, "error"); }
  finally { $("sendTestBtn").disabled = false; }
});

refreshReport();

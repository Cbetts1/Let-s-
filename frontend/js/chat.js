/**
 * chat.js – AI chat panel logic.
 */

const Chat = (() => {
  let projectId = null;
  let history = [];         // [{role, content}]
  let contextFiles = [];    // [path, ...]
  let sending = false;

  const messagesEl = () => document.getElementById("chat-messages");
  const inputEl    = () => document.getElementById("chat-input");
  const ctxListEl  = () => document.getElementById("context-files-list");

  function init(pid) {
    projectId = pid;
    history = [];
    contextFiles = [];
    render();
    updateContextUI();
  }

  function clear() {
    history = [];
    render();
  }

  function addContextFile(path) {
    if (!contextFiles.includes(path)) {
      contextFiles.push(path);
      updateContextUI();
    }
  }

  function clearContext() {
    contextFiles = [];
    updateContextUI();
  }

  function updateContextUI() {
    ctxListEl().textContent = contextFiles.length
      ? contextFiles.join(", ")
      : "none";
  }

  // ── Rendering ────────────────────────────────────────────────

  function render() {
    const el = messagesEl();
    el.innerHTML = "";
    for (const msg of history) {
      el.appendChild(buildBubble(msg.role, msg.content));
    }
    el.scrollTop = el.scrollHeight;
  }

  function buildBubble(role, content) {
    const div = document.createElement("div");
    div.className = `chat-msg ${role}`;
    if (role === "assistant") {
      div.innerHTML = marked.parse(content);
    } else if (role === "system-info") {
      div.className = "chat-msg system-info";
      div.textContent = content;
    } else if (role === "error") {
      div.className = "chat-msg error";
      div.textContent = content;
    } else {
      div.textContent = content;
    }
    return div;
  }

  function appendBubble(role, content) {
    const el = messagesEl();
    el.appendChild(buildBubble(role, content));
    el.scrollTop = el.scrollHeight;
  }

  // ── Send ─────────────────────────────────────────────────────

  async function send() {
    const text = inputEl().value.trim();
    if (!text || sending || !projectId) return;

    sending = true;
    inputEl().value = "";
    inputEl().disabled = true;
    document.getElementById("btn-send").disabled = true;

    history.push({ role: "user", content: text });
    appendBubble("user", text);

    // typing indicator
    const typing = document.createElement("div");
    typing.className = "chat-msg system-info";
    typing.textContent = "⏳ AI is thinking…";
    messagesEl().appendChild(typing);
    messagesEl().scrollTop = messagesEl().scrollHeight;

    try {
      const resp = await API.chat(projectId, history, contextFiles);

      // Remove typing indicator
      typing.remove();

      history.push({ role: "assistant", content: resp.message });
      appendBubble("assistant", resp.message);

      // Show action summary
      if (resp.actions && resp.actions.length > 0) {
        const types = resp.actions.map(a => a.type);
        appendBubble("system-info",
          `✅ Applied ${resp.actions.length} action(s): ${types.join(", ")}`
        );
        // Refresh file tree after AI changes
        ProjectWorkspace.refreshTree();
      }
    } catch (err) {
      typing.remove();
      appendBubble("error", "Error: " + err.message);
    } finally {
      sending = false;
      inputEl().disabled = false;
      document.getElementById("btn-send").disabled = false;
      inputEl().focus();
    }
  }

  return { init, clear, send, addContextFile, clearContext };
})();

/**
 * app.js – Root app controller; wires up views, modals, buttons.
 */

// ── Toast helper ─────────────────────────────────────────────────────────────
const Toast = (() => {
  let timer = null;
  const el = () => document.getElementById("toast");

  function show(msg, type = "info", duration = 3000) {
    const t = el();
    t.textContent = msg;
    t.className = `toast ${type}`;
    t.classList.remove("hidden");
    clearTimeout(timer);
    timer = setTimeout(() => t.classList.add("hidden"), duration);
  }

  return { show };
})();


// ── App controller ────────────────────────────────────────────────────────────
const App = (() => {
  let monacoReady = false;

  async function init() {
    // Init Monaco
    await Editor.init();
    monacoReady = true;

    // Dashboard
    showView("dashboard");
    Dashboard.render();
    bindButtons();
  }

  // ── Views ─────────────────────────────────────────────────────

  function showView(name) {
    document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
    document.getElementById(`view-${name}`).classList.add("active");
  }

  async function openProject(project) {
    showView("project");
    document.getElementById("breadcrumb").textContent = `/ ${project.name}`;
    document.getElementById("btn-deploy").disabled = true;

    ProjectWorkspace.setProject(project);
    await ProjectWorkspace.refreshTree();
    Chat.init(project.id);
    Builds.init(project.id);
  }

  function goToDashboard() {
    showView("dashboard");
    document.getElementById("breadcrumb").textContent = "";
    Editor.clear();
    Dashboard.render();
  }

  // ── Modals ────────────────────────────────────────────────────

  function showModal(id) { document.getElementById(id).classList.remove("hidden"); }
  function hideModal(id) { document.getElementById(id).classList.add("hidden"); }

  function bindModal(modalId, closeSelectors) {
    closeSelectors.forEach(sel => {
      document.querySelectorAll(`#${modalId} ${sel}`).forEach(el => {
        el.addEventListener("click", () => hideModal(modalId));
      });
    });
    // Click outside modal box closes it
    document.getElementById(modalId).addEventListener("click", (e) => {
      if (e.target === document.getElementById(modalId)) hideModal(modalId);
    });
  }

  // ── Button wiring ─────────────────────────────────────────────

  function bindButtons() {
    // ── Top bar ──
    document.getElementById("btn-new-project").addEventListener("click", () => {
      clearModalForm("modal-new-project");
      showModal("modal-new-project");
    });

    // ── New project modal ──
    document.getElementById("btn-create-project").addEventListener("click", createProject);
    document.getElementById("np-name").addEventListener("keydown", (e) => {
      if (e.key === "Enter") createProject();
    });
    bindModal("modal-new-project", [".modal-close"]);

    // ── Project toolbar ──
    document.getElementById("btn-back").addEventListener("click", goToDashboard);
    document.getElementById("btn-save").addEventListener("click", () => Editor.save());
    document.getElementById("btn-build").addEventListener("click", () => Builds.triggerBuild());
    document.getElementById("btn-deploy").addEventListener("click", () => Builds.triggerDeploy());
    document.getElementById("btn-close-log").addEventListener("click", () => Builds.hideLog());

    // ── File tree toolbar ──
    document.getElementById("btn-refresh-tree").addEventListener("click", () =>
      ProjectWorkspace.refreshTree()
    );
    document.getElementById("btn-new-file").addEventListener("click", () => {
      document.getElementById("modal-new-file-title").textContent = "New File";
      document.getElementById("nf-path").value = "";
      showModal("modal-new-file");
    });
    document.getElementById("btn-new-folder").addEventListener("click", () => {
      document.getElementById("modal-new-file-title").textContent = "New Folder";
      document.getElementById("nf-path").value = "";
      showModal("modal-new-file");
    });
    document.getElementById("btn-create-file").addEventListener("click", createFileOrFolder);
    bindModal("modal-new-file", [".modal-close"]);

    // ── Settings modal ──
    document.getElementById("btn-settings").addEventListener("click", openSettings);
    document.getElementById("btn-save-settings").addEventListener("click", saveSettings);
    document.getElementById("btn-delete-project").addEventListener("click", deleteProject);
    bindModal("modal-settings", [".modal-close"]);

    // ── Chat ──
    document.getElementById("btn-send").addEventListener("click", () => Chat.send());
    document.getElementById("chat-input").addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        Chat.send();
      }
    });
    document.getElementById("btn-clear-chat").addEventListener("click", () => Chat.clear());
    document.getElementById("btn-toggle-chat").addEventListener("click", toggleChat);
    document.getElementById("btn-add-context").addEventListener("click", () => {
      const f = Editor.getCurrentFile();
      if (f) { Chat.addContextFile(f.path); Toast.show(`Added ${f.path} to context`); }
      else Toast.show("No file open", "error");
    });
    document.getElementById("btn-clear-context").addEventListener("click", () => Chat.clearContext());
  }

  // ── Actions ───────────────────────────────────────────────────

  async function createProject() {
    const name    = document.getElementById("np-name").value.trim();
    const desc    = document.getElementById("np-desc").value.trim();
    const build   = document.getElementById("np-build").value.trim();
    const output  = document.getElementById("np-output").value.trim() || "dist";

    if (!name) { Toast.show("Name is required", "error"); return; }

    try {
      const project = await API.createProject({ name, description: desc, build_command: build, output_dir: output });
      hideModal("modal-new-project");
      Toast.show(`Project "${project.name}" created`, "success");
      openProject(project);
    } catch (err) {
      Toast.show("Error: " + err.message, "error");
    }
  }

  async function createFileOrFolder() {
    const path  = document.getElementById("nf-path").value.trim();
    const title = document.getElementById("modal-new-file-title").textContent;
    const isFolder = title.includes("Folder");
    const project = ProjectWorkspace.getProject();

    if (!path) { Toast.show("Path is required", "error"); return; }
    if (!project) return;

    try {
      if (isFolder) {
        await API.mkdir(project.id, path);
      } else {
        await API.writeFile(project.id, path, "");
        Editor.openFile(project.id, path);
      }
      hideModal("modal-new-file");
      await ProjectWorkspace.refreshTree();
      Toast.show((isFolder ? "Folder" : "File") + " created", "success");
    } catch (err) {
      Toast.show("Error: " + err.message, "error");
    }
  }

  async function openSettings() {
    const p = ProjectWorkspace.getProject();
    if (!p) return;
    document.getElementById("s-desc").value   = p.description   || "";
    document.getElementById("s-build").value  = p.build_command || "";
    document.getElementById("s-output").value = p.output_dir    || "dist";
    showModal("modal-settings");
  }

  async function saveSettings() {
    const p = ProjectWorkspace.getProject();
    if (!p) return;
    try {
      const updated = await API.updateProject(p.id, {
        description:   document.getElementById("s-desc").value,
        build_command: document.getElementById("s-build").value,
        output_dir:    document.getElementById("s-output").value,
      });
      ProjectWorkspace.setProject(updated);
      hideModal("modal-settings");
      Toast.show("Settings saved", "success");
    } catch (err) {
      Toast.show("Error: " + err.message, "error");
    }
  }

  async function deleteProject() {
    const p = ProjectWorkspace.getProject();
    if (!p) return;
    if (!confirm(`Delete project "${p.name}"? This cannot be undone.`)) return;
    try {
      await API.deleteProject(p.id);
      hideModal("modal-settings");
      goToDashboard();
      Toast.show(`Project "${p.name}" deleted`, "success");
    } catch (err) {
      Toast.show("Error: " + err.message, "error");
    }
  }

  function toggleChat() {
    const chat = document.getElementById("chat-panel");
    chat.classList.toggle("hidden");
    document.getElementById("btn-toggle-chat").textContent =
      chat.classList.contains("hidden") ? "⇤" : "⇥";
  }

  function clearModalForm(id) {
    document.querySelectorAll(`#${id} input`).forEach(i => i.value = "");
    const outputEl = document.getElementById("np-output");
    if (outputEl) outputEl.value = "dist";
  }

  return { init, openProject, goToDashboard };
})();


// ── Boot ──────────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => App.init());

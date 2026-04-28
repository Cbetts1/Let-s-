/**
 * projects.js – Dashboard and per-project workspace logic.
 */

const Dashboard = (() => {
  async function render() {
    const grid = document.getElementById("project-grid");
    grid.innerHTML = '<div class="loading-spinner">Loading…</div>';
    try {
      const projects = await API.listProjects();
      grid.innerHTML = "";
      if (!projects.length) {
        grid.innerHTML = '<div class="loading-spinner">No projects yet. Click "+ New Project" to create one.</div>';
        return;
      }
      for (const p of projects) {
        const card = document.createElement("div");
        card.className = "project-card";
        card.innerHTML = `
          <h3>${esc(p.name)}</h3>
          <p>${esc(p.description || "No description")}</p>
          <div class="card-meta">
            Build: <code>${esc(p.build_command || "—")}</code><br>
            Created: ${new Date(p.created_at).toLocaleDateString()}
          </div>`;
        card.addEventListener("click", () => App.openProject(p));
        grid.appendChild(card);
      }
    } catch (err) {
      grid.innerHTML = `<div class="loading-spinner">Error: ${esc(err.message)}</div>`;
    }
  }

  return { render };
})();


// ── Project workspace (sidebar + file tree) ─────────────────────────────────

const ProjectWorkspace = (() => {
  let project = null;

  function setProject(p) {
    project = p;
    document.getElementById("sidebar-project-name").textContent = p.name;
  }

  async function refreshTree() {
    if (!project) return;
    const treeEl = document.getElementById("file-tree");
    treeEl.innerHTML = "";
    try {
      const nodes = await API.getFileTree(project.id);
      renderNodes(nodes, treeEl, 0);
    } catch (err) {
      treeEl.textContent = "Error loading tree: " + err.message;
    }
  }

  function renderNodes(nodes, container, depth) {
    for (const node of nodes) {
      const item = document.createElement("div");
      item.dataset.path = node.path;
      item.dataset.type = node.type;

      if (node.type === "dir") {
        item.className = "tree-item tree-dir";
        item.innerHTML = `<span class="icon"></span><span>${esc(node.name)}</span>`;

        const children = document.createElement("div");
        children.className = "tree-children hidden";
        renderNodes(node.children || [], children, depth + 1);

        item.addEventListener("click", (e) => {
          e.stopPropagation();
          item.classList.toggle("open");
          children.classList.toggle("hidden");
        });

        container.appendChild(item);
        container.appendChild(children);
      } else {
        item.className = "tree-item tree-file";
        item.innerHTML = `<span class="icon"></span><span>${esc(node.name)}</span>`;
        item.addEventListener("click", () => {
          document.querySelectorAll(".tree-item.active").forEach(el => el.classList.remove("active"));
          item.classList.add("active");
          Editor.openFile(project.id, node.path);
        });
        container.appendChild(item);
      }
    }
  }

  function getProject() { return project; }

  return { setProject, refreshTree, getProject };
})();


// ── Helpers ──────────────────────────────────────────────────────────────────

function esc(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/**
 * editor.js – Monaco editor wrapper.
 */

const Editor = (() => {
  let monacoInstance = null;
  let currentFile = null;     // { projectId, path }
  let dirty = false;

  // language map by extension
  const langMap = {
    js: "javascript", mjs: "javascript", cjs: "javascript",
    ts: "typescript", tsx: "typescript", jsx: "javascript",
    py: "python", sh: "shell", bash: "shell",
    html: "html", htm: "html",
    css: "css", scss: "scss", less: "less",
    json: "json", jsonc: "json",
    md: "markdown", mdx: "markdown",
    yml: "yaml", yaml: "yaml",
    toml: "toml",
    rs: "rust", go: "go", java: "java", c: "c", cpp: "cpp",
    rb: "ruby", php: "php", swift: "swift", kt: "kotlin",
    xml: "xml", svg: "xml",
    sql: "sql",
  };

  function detectLang(path) {
    const ext = path.split(".").pop().toLowerCase();
    return langMap[ext] || "plaintext";
  }

  function init() {
    return new Promise((resolve) => {
      require(["vs/editor/editor.main"], () => {
        monacoInstance = monaco.editor.create(
          document.getElementById("monaco-container"),
          {
            value: "",
            language: "plaintext",
            theme: "vs-dark",
            automaticLayout: true,
            fontSize: 13,
            fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            wordWrap: "on",
            lineNumbers: "on",
            renderWhitespace: "boundary",
            tabSize: 2,
          }
        );

        monacoInstance.onDidChangeModelContent(() => {
          if (!dirty) {
            dirty = true;
            updateTitle();
          }
        });

        // Ctrl/Cmd+S to save
        monacoInstance.addCommand(
          monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS,
          () => save()
        );

        resolve();
      });
    });
  }

  function updateTitle() {
    const el = document.getElementById("editor-filename");
    if (!currentFile) { el.textContent = "No file open"; return; }
    el.textContent = currentFile.path + (dirty ? " ●" : "");
  }

  async function openFile(projectId, path) {
    try {
      const data = await API.readFile(projectId, path);
      currentFile = { projectId, path };
      dirty = false;

      const model = monaco.editor.createModel(
        data.content,
        detectLang(path)
      );
      monacoInstance.setModel(model);
      updateTitle();
    } catch (err) {
      Toast.show("Failed to open file: " + err.message, "error");
    }
  }

  async function save() {
    if (!currentFile) return;
    try {
      const content = monacoInstance.getValue();
      await API.writeFile(currentFile.projectId, currentFile.path, content);
      dirty = false;
      updateTitle();
      Toast.show("Saved", "success");
    } catch (err) {
      Toast.show("Save failed: " + err.message, "error");
    }
  }

  function getValue() {
    return monacoInstance ? monacoInstance.getValue() : "";
  }

  function getCurrentFile() { return currentFile; }

  function clear() {
    currentFile = null;
    dirty = false;
    if (monacoInstance) monacoInstance.setModel(monaco.editor.createModel("", "plaintext"));
    updateTitle();
  }

  return { init, openFile, save, getValue, getCurrentFile, clear };
})();

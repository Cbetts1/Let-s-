/**
 * api.js – thin fetch wrapper around the backend REST API.
 * All functions return promises; errors throw with a descriptive message.
 */

const API = (() => {
  const BASE = "/api";

  async function request(method, path, body) {
    const opts = {
      method,
      headers: { "Content-Type": "application/json" },
    };
    if (body !== undefined) opts.body = JSON.stringify(body);

    const token = localStorage.getItem("vpsbuilder_token");
    if (token) opts.headers["Authorization"] = `Bearer ${token}`;

    const res = await fetch(BASE + path, opts);
    if (res.status === 204) return null;

    const data = await res.json().catch(() => ({ detail: res.statusText }));
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    return data;
  }

  return {
    // Projects
    listProjects: ()              => request("GET",    "/projects"),
    createProject: (d)            => request("POST",   "/projects", d),
    getProject: (id)              => request("GET",    `/projects/${id}`),
    updateProject: (id, d)        => request("PATCH",  `/projects/${id}`, d),
    deleteProject: (id)           => request("DELETE", `/projects/${id}`),

    // Files
    getFileTree: (pid)            => request("GET",    `/projects/${pid}/files`),
    readFile: (pid, path)         => request("GET",    `/projects/${pid}/files/${path}`),
    writeFile: (pid, path, text)  => request("PUT",    `/projects/${pid}/files/${path}`, { content: text }),
    deleteFile: (pid, path)       => request("DELETE", `/projects/${pid}/files/${path}`),
    mkdir: (pid, path)            => request("POST",   `/projects/${pid}/mkdir/${path}`),

    // AI
    chat: (pid, messages, contextFiles) =>
      request("POST", `/projects/${pid}/chat`, { messages, context_files: contextFiles }),

    // Builds
    listBuilds: (pid)             => request("GET",    `/projects/${pid}/builds`),
    triggerBuild: (pid)           => request("POST",   `/projects/${pid}/build`),
    deployBuild: (pid, bid)       => request("POST",   `/projects/${pid}/deploy/${bid}`),
    getBuild: (pid, bid)          => request("GET",    `/projects/${pid}/builds/${bid}`),
  };
})();

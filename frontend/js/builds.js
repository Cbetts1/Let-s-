/**
 * builds.js – Build and deploy panel logic.
 */

const Builds = (() => {
  let projectId = null;
  let latestSuccessfulBuildId = null;

  const logPanel    = () => document.getElementById("build-log-panel");
  const logContent  = () => document.getElementById("build-log-content");
  const logTitle    = () => document.getElementById("build-log-title");
  const btnDeploy   = () => document.getElementById("btn-deploy");

  function init(pid) {
    projectId = pid;
    latestSuccessfulBuildId = null;
    // Load last successful build so deploy btn is active
    loadLastBuild();
  }

  async function loadLastBuild() {
    try {
      const builds = await API.listBuilds(projectId);
      const success = builds.filter(b => b.status === "success");
      if (success.length) {
        latestSuccessfulBuildId = success[0].id;
        btnDeploy().disabled = false;
      }
    } catch (_) {}
  }

  function showLog(title, content, status) {
    logTitle().textContent = title;
    logContent().textContent = content;
    logPanel().classList.remove("hidden");
    // color by status
    logContent().style.color =
      status === "success" ? "#7ee787" :
      status === "failed"  ? "#ff7b7b" :
                             "#c9d1d9";
  }

  function hideLog() {
    logPanel().classList.add("hidden");
  }

  async function triggerBuild() {
    if (!projectId) return;
    showLog("⏳ Building…", "Running build command…", "running");
    try {
      const build = await API.triggerBuild(projectId);
      showLog(
        build.status === "success" ? "✅ Build succeeded" : "❌ Build failed",
        build.log || "(no output)",
        build.status
      );
      if (build.status === "success") {
        latestSuccessfulBuildId = build.id;
        btnDeploy().disabled = false;
        Toast.show("Build succeeded!", "success");
      } else {
        Toast.show("Build failed.", "error");
      }
    } catch (err) {
      showLog("❌ Build error", err.message, "failed");
      Toast.show("Build error: " + err.message, "error");
    }
  }

  async function triggerDeploy() {
    if (!projectId || !latestSuccessfulBuildId) return;
    showLog("⏳ Deploying…", "Copying files to live directory…", "running");
    try {
      const build = await API.deployBuild(projectId, latestSuccessfulBuildId);
      showLog("🚀 Deployed!", build.log, "success");
      Toast.show("Deployed successfully!", "success");
    } catch (err) {
      showLog("❌ Deploy error", err.message, "failed");
      Toast.show("Deploy error: " + err.message, "error");
    }
  }

  return { init, triggerBuild, triggerDeploy, hideLog };
})();

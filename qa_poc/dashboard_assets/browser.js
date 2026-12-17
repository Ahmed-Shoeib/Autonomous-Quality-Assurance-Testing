"use strict";

const element = (id) => document.getElementById(id);
const plan = element("plan");
const approval = element("approved");
const status = element("status");
const start = element("run");
const stop = element("stop");
let feed;
let running = false;

async function api(path, data) {
  const options = data === undefined ? undefined : {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data),
  };
  const response = await fetch(path, options);
  const result = await response.json();
  if (!response.ok) throw new Error(result.detail || "Request failed");
  return result;
}

function json(id, fallback) {
  const value = element(id).value.trim();
  return value ? JSON.parse(value) : fallback;
}

function updateApproval() {
  start.disabled = running || !approval.checked || !plan.value.trim();
}

for (const id of ["plan", "credentials", "verification"]) {
  element(id).addEventListener("input", () => {
    approval.checked = false;
    updateApproval();
  });
}

approval.addEventListener("change", updateApproval);

element("request").addEventListener("submit", async (event) => {
  event.preventDefault();
  approval.checked = false;
  plan.value = "";
  updateApproval();
  status.textContent = "Drafting plan…";
  const button = event.submitter;
  button.disabled = true;
  try {
    const request = {
      target: {url: element("url").value},
      objective: {
        description: element("objective").value,
        expected_outcomes: element("expected").value.split("\n").map((line) => line.trim()).filter(Boolean),
        test_data: json("data", {}),
      },
      sessions: element("sessions").value.split(",").map((name) => name.trim()).filter(Boolean),
      allow_submit: element("submit").checked,
    };
    plan.value = JSON.stringify(await api("/api/browser/draft", request), null, 2);
    status.textContent = "Review the draft, test data and optional connection settings before starting.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

function append(parent, tag, value) {
  const node = document.createElement(tag);
  node.textContent = value;
  parent.append(node);
  return node;
}

function artifact(parent, id, ref, label = ref) {
  const link = append(parent, "a", label);
  link.href = "/api/runs/" + encodeURIComponent(id) + "/artifacts/" + ref.split("/").map(encodeURIComponent).join("/");
}

function renderChecks(container, checks, id) {
  const list = append(container, "ul", "");
  for (const check of checks || []) {
    const row = append(list, "li", check.rule_id + " · " + check.outcome);
    append(row, "div", "Expected " + JSON.stringify(check.expected));
    append(row, "div", "Observed " + JSON.stringify(check.actual));
    for (const ref of check.evidence_refs || []) artifact(append(row, "div", ""), id, ref);
  }
}

async function renderReport(id) {
  const {report, evidence} = await api("/api/runs/" + id + "/report");
  const root = element("results");
  root.replaceChildren();
  append(root, "p", report.execution_mode + " · " + report.llm_execution);
  renderChecks(root, report.assertions, id);
  const cleanup = report.cleanup || {};
  if (cleanup.browser_sessions) append(root, "p", "Browser closure · " + cleanup.browser_sessions.outcome +
    " · server revocation " + cleanup.browser_sessions.server_session_revocation);
  if (cleanup.application_data) append(root, "p", "Application data · " + cleanup.application_data.outcome);
  for (const issue of report.bug_candidates || []) {
    const diagnosis = issue.diagnosis || {};
    append(root, "p", issue.rule_id + " · behavior " + issue.behavioral_status + " · cause " + issue.root_cause_status);
    if (diagnosis.source) append(root, "p", "Reviewed source candidate · " + diagnosis.source.file);
    for (const attempt of diagnosis.replay || []) append(root, "p", "Replay · " +
      (attempt.outcome || (attempt.reproduced ? "REPRODUCED" : "INCONCLUSIVE")));
  }
  const files = append(root, "details", "");
  append(files, "summary", "Saved artifacts");
  for (const ref of evidence || []) artifact(append(files, "div", ""), id, ref);
  artifact(root, id, "report.md", "Open full report");
}

function watch(id) {
  if (feed) feed.close();
  element("run-evidence").hidden = false;
  element("results").replaceChildren();
  running = true;
  updateApproval();
  stop.disabled = false;
  feed = new EventSource("/api/runs/" + id + "/events");
  feed.addEventListener("snapshot", async ({data}) => {
    const snapshot = JSON.parse(data);
    status.textContent = snapshot.status + (snapshot.stop_reason ? " · " + snapshot.stop_reason : "");
    const timeline = element("timeline");
    timeline.replaceChildren();
    for (const event of snapshot.events) {
      const proposal = event.proposal;
      if (proposal) append(timeline, "li", proposal.agent + " · " + proposal.tool +
        " · " + (event.tool_call_id ? "model-selected" : "deterministic or scripted"));
    }
    if (["COMPLETED", "INTERRUPTED"].includes(snapshot.status)) {
      feed.close();
      running = false;
      stop.disabled = true;
      updateApproval();
      if (snapshot.report_available) {
        try { await renderReport(id); }
        catch (error) { status.textContent = error.message; }
      }
    }
  });
}

start.addEventListener("click", async () => {
  start.disabled = true;
  status.textContent = "Starting reviewed run…";
  try {
    const {run_id: id} = await api("/api/browser/start", {
      plan: json("plan", null), credentials: json("credentials", {}),
      verification: json("verification", null), approved: approval.checked,
    });
    watch(id);
  } catch (error) {
    status.textContent = error.message;
    updateApproval();
  }
});

stop.addEventListener("click", async () => {
  try {
    const result = await api("/api/stop", {});
    status.textContent = result.status;
  } catch (error) {
    status.textContent = error.message;
  }
});

const $ = (id) => document.getElementById(id);
const tabs = ["practice", "weak", "assessment", "progress"];
const names = { practice: "Practice", weak: "Weak areas", baseline: "Baseline", checkpoint: "Checkpoint" };
const marks = { unseen: "·", seen: "·", skipped: "↷", draft: "•", correct: "✓", incorrect: "×" };
const statusNames = { unseen: "Unseen", seen: "Viewed", skipped: "Skipped", draft: "Saved", correct: "Correct", incorrect: "Incorrect" };
const choices = [...document.querySelectorAll(".choice")];
let overview;
let session;
let tab = "practice";
let busy = false;
let selected = null;
let displayedPosition = null;
let clockOffset = 0;
let noteSkill;
let archiveId;
let lastMessage = "";

async function api(path, data) {
  const response = await fetch("/api/" + path, data === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  const body = await response.json();
  if (!response.ok) {
    throw new Error((body.error || "The local app could not complete the request.") +
      (body.request_id ? " Reference " + body.request_id + "." : ""));
  }
  return body;
}

function alertMessage(message = "") {
  const area = $("message");
  area.textContent = message;
  area.hidden = !message;
  lastMessage = message;
}

async function run(operation) {
  if (busy) return;
  busy = true;
  if (lastMessage) alertMessage();
  try {
    await operation();
  } catch (error) {
    alertMessage(error.message || "The local app could not be reached.");
  } finally {
    busy = false;
  }
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

async function refresh() {
  overview = await api("overview");
}

function percent(result) {
  return Math.round(100 * result.correct / result.total);
}

function openSession(id) {
  return run(async () => {
    await showSession(await api("session/" + id), true);
  });
}

function renderProgress() {
  const panel = $("progress");
  const results = overview.results;
  const cards = element("div", undefined, "results");
  for (const mode of ["baseline", "checkpoint"]) {
    const result = results[mode];
    const card = element("section", undefined, "result");
    card.append(element("h3", names[mode]));
    if (result) {
      card.append(element("strong", percent(result) + "%"));
      card.append(element("p", result.correct + "/" + result.total + " correct · " +
        result.unanswered + " unanswered · Target " + result.target + "%"));
      const passed = result.correct * 100 >= result.target * result.total;
      card.append(element("p", passed ? "Target met" : "Below session target", passed ? "good-text" : "secondary"));
      const review = element("button", "Review answers", "quiet");
      review.addEventListener("click", () => openSession(result.id));
      const archive = element("button", "Archive result", "quiet");
      archive.addEventListener("click", () => {
        archiveId = result.id;
        $("archive-dialog").showModal();
      });
      card.append(review, archive);
    } else {
      card.append(element("p", "Awaiting completion", "secondary"));
    }
    cards.append(card);
  }
  panel.replaceChildren(cards);
  const rows = element("div", undefined, "score-table");
  rows.append(element("h3", "Exam domains"));
  for (const [key, domain] of Object.entries(overview.domains)) {
    rows.append(scoreRow(domain.label, "domains", key));
  }
  panel.append(rows);
  const lessonScores = element("details");
  lessonScores.append(element("summary", "Scores by lesson"));
  for (const skill of courseLessons()) {
    lessonScores.append(scoreRow(skill.lesson + " · " + skill.label, "lessons", skill.lesson));
  }
  panel.append(lessonScores);
  if (overview.archived_assessments.length) {
    const archive = element("section", undefined, "practice-history");
    archive.append(element("h3", "Archived assessments"));
    for (const result of overview.archived_assessments) {
      const date = new Date(result.finished * 1000).toLocaleDateString();
      const label = result.series === "pilot" ? "Pilot " + names[result.mode].toLowerCase() : names[result.mode];
      const review = element("button", label + " · " + percent(result) + "% · " + date, "resume");
      review.addEventListener("click", () => openSession(result.id));
      archive.append(review);
    }
    panel.append(archive);
  }
  if (overview.recent_practice.length) {
    const history = element("section", undefined, "practice-history");
    history.append(element("h3", "Recent practice"));
    for (const result of overview.recent_practice) {
      const button = element("button", names[result.mode] + " · " + result.correct + " correct · " +
        result.answered + "/" + result.total + " graded", "resume");
      button.addEventListener("click", () => openSession(result.id));
      history.append(button);
    }
    panel.append(history);
  }
}

function courseLessons() {
  return Object.values(overview.skills).filter((skill) => !skill.legacy)
    .sort((left, right) => left.lesson.localeCompare(right.lesson));
}

function scoreRow(label, grouping, key) {
  const row = element("div", undefined, "score-row");
  row.append(element("strong", label));
  for (const mode of ["baseline", "checkpoint"]) {
    const result = overview.results[mode]?.[grouping][key];
    const score = result?.total ? result.correct + "/" + result.total : "—";
    row.append(element("span", names[mode] + " " + score));
  }
  return row;
}

function populateStudyAreas() {
  for (const [domain, metadata] of Object.entries(overview.domains)) {
    const group = element("optgroup");
    group.label = metadata.label;
    group.append(new Option("All lessons in this domain", "domain:" + domain));
    for (const skill of courseLessons().filter((item) => item.domain === domain)) {
      group.append(new Option(skill.lesson + " · " + skill.label, "lesson:" + skill.lesson));
    }
    $("skill").append(group);
  }
}

function renderAssessmentControls() {
  const mode = $("assessment").value;
  const isAssessment = tab === "assessment";
  const result = overview.results[mode];
  const active = overview.active.some((item) => item.mode === mode && item.series === "course");
  const fresh = overview.fresh_assessments[mode];
  const hasBaseline = overview.results.baseline || overview.archived_assessments.some((item) => item.mode === "baseline" && item.series === "course");
  const needsBaseline = mode === "checkpoint" && !hasBaseline;
  $("retake").hidden = !isAssessment || !result || !fresh;
  $("assessment-status").hidden = !isAssessment;
  if (!isAssessment) {
    $("start").disabled = false;
    return;
  }
  $("start").firstChild.textContent = result ? "Review result " : active ? "Resume set " : "Start set ";
  $("start").disabled = Boolean(needsBaseline || (!result && !active && !fresh));
  $("assessment-status").textContent = needsBaseline ? "Finish the baseline before starting the checkpoint." :
    result && fresh ? "A fresh form is available. Retaking archives your current result." :
    !fresh && !active ? "No complete fresh form remains for this assessment." :
    "Scored sets use 20 questions and reveal explanations after submission.";
}

function renderLobby() {
  $("workspace").hidden = true;
  $("lobby").hidden = false;
  $("target").value = overview.target;
  document.body.classList.remove("compact-view");
  for (const name of tabs) {
    const button = $(name + "-tab");
    if (name === tab) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  }

  const configuration = {
    practice: ["Study session", "Start practice", "Choose a skill and answer a short set at your own pace.", "Start practice"],
    weak: ["Targeted review", "Practice weak areas", "Get fresh or due questions first for skills you missed, needed hints on, or marked with notes.", "Start targeted practice"],
    assessment: ["Independent practice", "Baseline & checkpoint", "Two separate 20-question forms. Take the baseline first, then return after practice to try the checkpoint.", "Open set"],
    progress: ["Results", "Course assessment scores", "Each assessment samples all five exam domains and shows your target when the set began.", ""],
  }[tab];
  $("setup-kicker").textContent = configuration[0];
  $("setup-title").textContent = configuration[1];
  $("setup-description").textContent = configuration[2];
  $("start").firstChild.textContent = configuration[3] + " ";
  $("setup-form").hidden = tab === "progress";
  $("progress").hidden = tab !== "progress";
  $("assessment-field").hidden = tab !== "assessment";
  document.querySelectorAll(".practice-field").forEach((field) => { field.hidden = tab === "assessment"; });

  const active = $("active-sessions");
  active.replaceChildren();
  for (const item of overview.active) {
    const label = item.series === "pilot" ? "pilot " : "";
    const button = element("button", "Resume " + label + names[item.mode].toLowerCase(), "resume");
    button.type = "button";
    button.addEventListener("click", () => openSession(item.id));
    active.append(button);
  }

  const skills = $("skill-list");
  skills.replaceChildren();
  const lessons = courseLessons().map((skill) => {
    const evidence = Object.values(overview.skills).filter((item) => item.lesson === skill.lesson);
    const caption = evidence.some((item) => item.gap) ? "Needs practice" :
      evidence.some((item) => item.due_now) ? "Review due" :
      evidence.some((item) => item.note) ? "Marked" : "";
    return { ...skill, caption };
  });
  for (const skill of lessons.filter((item) => item.caption)) {
    const button = element("button", undefined, "skill-row");
    button.append(element("span", skill.lesson + " · " + skill.label), element("small", skill.caption));
    button.addEventListener("click", () => {
      $("skill").value = "lesson:" + skill.lesson;
      tab = "weak";
      renderLobby();
      $("start").focus();
    });
    skills.append(button);
  }
  if (!skills.children.length) skills.append(element("p", "Missed answers and due reviews appear here.", "secondary"));
  renderAssessmentControls();
  if (tab === "progress") renderProgress();
}

function updateTimer() {
  if (!session || session.timer === "none") {
    $("timer").textContent = "";
    return;
  }
  const now = Date.now() / 1000 + clockOffset;
  const end = session.finished ?? now;
  const seconds = Math.max(0, session.timer === "down" ?
    Math.ceil(session.deadline - end) : Math.floor(end - session.started));
  $("timer").textContent = String(Math.floor(seconds / 60)).padStart(2, "0") + ":" + String(seconds % 60).padStart(2, "0");
  if (!session.finished && session.timer === "down" && seconds === 0 && !busy) {
    const id = session.id;
    run(async () => {
      await showSession(await api("session/" + id));
    });
  }
}

function selection() {
  choices.forEach((button, index) => {
    button.setAttribute("aria-pressed", String(selected === index));
  });
}

function renderSession() {
  const { mode, position, question, summary, navigation, finished, requested } = session;
  const assessment = mode === "baseline" || mode === "checkpoint";
  const skill = overview.skills[question.skill];
  $("lobby").hidden = true;
  $("workspace").hidden = false;
  document.body.classList.toggle("compact-view", $("compact").checked);
  $("finish-now").hidden = Boolean(finished);
  $("session-label").textContent = names[mode] + (finished ? " · Complete" : "");
  $("question-count").textContent = "Question " + (position + 1) + " of " + summary.total;
  $("question-skill").textContent = "Lesson " + skill.lesson + " · " + skill.label;
  $("question-level").textContent = question.level;
  $("question-title").textContent = question.prompt;
  choices.forEach((button, index) => {
    button.querySelector("span").textContent = question.choices[index];
    button.disabled = Boolean(finished || question.feedback);
    button.classList.toggle("right", question.feedback?.answer === index);
    button.classList.toggle("wrong", !!question.feedback && question.status === "answered" && question.choice === index && !question.feedback.correct);
  });
  selection();

  const nav = $("question-nav");
  if (nav.children.length !== navigation.length) {
    nav.replaceChildren();
    navigation.forEach((_, index) => {
      const button = element("button", undefined, "question-link");
      button.addEventListener("click", () => navigate(index));
      nav.append(button);
    });
  }
  navigation.forEach((status, index) => {
    const button = nav.children[index];
    button.textContent = (index + 1) + " " + marks[status];
    button.dataset.status = status;
    button.setAttribute("aria-label", "Question " + (index + 1) + ", " + statusNames[status]);
    if (index === position) button.setAttribute("aria-current", "step");
    else button.removeAttribute("aria-current");
  });
  const saved = navigation.filter((status) => ["draft", "correct", "incorrect"].includes(status)).length;
  const shortage = summary.total < requested ? " · " + summary.total + " fresh or due available" : "";
  $("nav-status").textContent = saved + " of " + summary.total + " saved" + shortage;

  $("feedback-label").textContent = "Feedback";
  $("lesson-link").hidden = assessment && !finished;
  $("lesson-link").href = "/lesson/" + skill.lesson;
  if (question.feedback) {
    $("feedback-label").textContent = question.status !== "answered" ? "Not graded" : question.feedback.correct ? "Correct" : "Review this skill";
    $("feedback-text").textContent = question.feedback.explanation;
  } else if (question.hint) {
    $("feedback-label").textContent = "Hint";
    $("feedback-text").textContent = question.hint;
  } else {
    $("feedback-text").textContent = assessment ? "Explanations appear after you submit." : "Check your answer to see the explanation.";
  }
  if (finished) {
    $("nav-status").textContent = assessment ?
      summary.correct + "/" + summary.total + " correct · " + percent(summary) + "%" :
      summary.correct + " correct · " + summary.answered + "/" + summary.total + " graded · " + summary.hinted + " with hints";
  }

  $("hint").disabled = Boolean(assessment || finished || question.feedback || question.hinted);
  $("note").disabled = Boolean(assessment && !finished);
  $("skip").disabled = Boolean(finished || question.feedback);
  $("previous").disabled = position === 0;
  $("next").disabled = position === summary.total - 1;
  $("check").disabled = false;
  let actionText = assessment ? "Save & next" : "Check answer";
  if (question.feedback || (assessment && position === summary.total - 1)) {
    actionText = position === summary.total - 1 ? "Submit set" : "Continue";
  }
  if (finished) actionText = "View progress";
  $("check").firstChild.textContent = actionText + " ";
  updateTimer();
}

async function showSession(nextSession, focus = false) {
  const changed = session?.id !== nextSession.id || displayedPosition !== nextSession.position;
  const justExpired = session?.id === nextSession.id && !session.finished && nextSession.reason === "time_elapsed";
  session = nextSession;
  displayedPosition = session.position;
  clockOffset = session.now - Date.now() / 1000;
  selected = session.question.choice;
  renderSession();
  const target = new URL(window.location.href);
  target.hash = "session-" + session.id;
  history.replaceState(null, "", target);
  if (focus || changed) $("question-title").focus({ preventScroll: true });
  if (session.finished) {
    if ($("finish-dialog").open) $("finish-dialog").close();
    if ($("note-dialog").open) $("note-dialog").close();
    if (justExpired || (focus && session.reason === "time_elapsed")) alertMessage("Time is up. Your saved answers were kept.");
  }
}

async function perform(action, fields = {}) {
  await showSession(await api("session/" + session.id, { action, position: session.position, ...fields }));
}

function navigate(position) {
  if (!session || position < 0 || position >= session.summary.total || position === session.position) return;
  return run(async () => {
    await perform("open", { position });
    $("question-title").focus({ preventScroll: true });
  });
}

function choose(index) {
  if (busy || choices[index].disabled) return;
  selected = index;
  selection();
  $("check").focus({ preventScroll: true });
  run(() => perform("select", { choice: index }));
}

function showFinish() {
  const assessment = session.mode === "baseline" || session.mode === "checkpoint";
  const counted = assessment ? ["draft", "correct", "incorrect"] : ["correct", "incorrect"];
  const remaining = session.navigation.filter((status) => !counted.includes(status)).length;
  $("finish-detail").textContent = remaining ?
    remaining + " unanswered. You can return to them before submitting." :
    "Your answers are saved. Submit to finish this set.";
  $("finish-dialog").showModal();
}

function primaryAction() {
  if (!session) return;
  if (session.finished) {
    switchTab("progress");
    return;
  }
  const { position, summary, question, mode } = session;
  const assessment = mode === "baseline" || mode === "checkpoint";
  const last = position === summary.total - 1;
  if (question.feedback) {
    if (last) showFinish();
    else navigate(position + 1);
    return;
  }
  if (assessment && last) {
    showFinish();
    return;
  }
  if (selected === null) {
    alertMessage("Choose an answer first, or skip this question.");
    return;
  }
  run(async () => {
    await perform("answer", { choice: selected });
    if (assessment && !session.finished) await perform("open", { position: position + 1 });
    else $("check").focus({ preventScroll: true });
  });
}

function switchTab(name) {
  run(async () => {
    await refresh();
    session = null;
    tab = name;
    history.replaceState(null, "", window.location.pathname);
    renderLobby();
  });
}

function skipQuestion() {
  if ($("skip").disabled) return;
  run(async () => {
    await perform("skip");
    if (session.finished) return;
    if (session.position + 1 < session.summary.total) await perform("open", { position: session.position + 1 });
    else showFinish();
  });
}

function openNote() {
  if ($("note").disabled) return;
  noteSkill = session.question.skill;
  const skill = overview.skills[noteSkill];
  $("note-title").textContent = skill.label + " note";
  $("note-body").value = skill.note;
  $("note-dialog").showModal();
  $("note-body").focus();
}

$("setup-form").addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    const mode = tab === "assessment" ? $("assessment").value : tab;
    await showSession(await api("start", {
      mode,
      retake: event.submitter === $("retake"),
      skill: $("skill").value,
      level: $("level").value,
      count: Number($("count").value),
      timer: $("timer-mode").value,
      minutes: $("timer-mode").value === "down" ? Number($("minutes").value) : 20,
    }), true);
  });
});

$("target").addEventListener("change", () => {
  run(async () => {
    overview = await api("target", { target: Number($("target").value) });
    renderLobby();
  });
});
$("timer-mode").addEventListener("change", () => { $("minutes-field").hidden = $("timer-mode").value !== "down"; });
$("assessment").addEventListener("change", renderAssessmentControls);
$("archive-close").addEventListener("click", () => $("archive-dialog").close());
$("archive-form").addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    overview = await api("archive", { id: archiveId });
    $("archive-dialog").close();
    renderLobby();
    alertMessage("Result archived.");
  });
});
for (const name of tabs) $(name + "-tab").addEventListener("click", () => switchTab(name));
$("back").addEventListener("click", () => switchTab(tab));
$("shortcut-help").addEventListener("click", () => $("help-dialog").showModal());
$("compact").addEventListener("change", () => {
  document.body.classList.toggle("compact-view", $("compact").checked);
  localStorage.setItem("ai103-compact", String($("compact").checked));
});
choices.forEach((button, index) => button.addEventListener("click", () => choose(index)));
$("check").addEventListener("click", primaryAction);
$("skip").addEventListener("click", skipQuestion);
$("previous").addEventListener("click", () => navigate(session.position - 1));
$("next").addEventListener("click", () => navigate(session.position + 1));
$("hint").addEventListener("click", () => run(() => perform("hint")));
$("note").addEventListener("click", openNote);
$("note-close").addEventListener("click", () => $("note-dialog").close());
$("finish-close").addEventListener("click", () => $("finish-dialog").close());
$("finish-now").addEventListener("click", showFinish);
$("note-form").addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    overview = await api("note", { skill: noteSkill, body: $("note-body").value });
    $("note-dialog").close();
    alertMessage("Study note saved.");
  });
});
$("finish-form").addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    await perform("finish");
    if ($("finish-dialog").open) $("finish-dialog").close();
    $("check").focus();
  });
});
$("diagnostics").addEventListener("toggle", async () => {
  if (!$("diagnostics").open) return;
  try {
    const health = await api("health");
    $("health").textContent = "Healthy · " + health.question_count + " questions · " + health.event_count + " recorded events.";
  } catch (error) {
    $("health").textContent = error.message;
  }
});

document.addEventListener("keydown", (event) => {
  if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.altKey ||
      event.target.closest("input, select, textarea, [contenteditable]") ||
      document.querySelector("dialog[open]")) return;
  if (event.key === "?") {
    event.preventDefault();
    $("help-dialog").showModal();
    return;
  }
  if (!session || event.repeat || busy) return;
  const shortcuts = {
    "1": () => choose(0), "2": () => choose(1), "3": () => choose(2), "4": () => choose(3),
    arrowleft: () => navigate(session.position - 1), arrowright: () => navigate(session.position + 1),
    h: () => $("hint").click(), m: openNote, s: skipQuestion,
    enter: () => { if (!event.target.closest("button, a, summary")) primaryAction(); },
  };
  const shortcut = shortcuts[event.key.toLowerCase()];
  if (!shortcut || (event.key === "Enter" && event.target.closest("button, a, summary"))) return;
  event.preventDefault();
  shortcut();
});

setInterval(updateTimer, 350);
run(async () => {
  await refresh();
  populateStudyAreas();
  const compact = localStorage.getItem("ai103-compact") === "true";
  $("compact").checked = compact;
  const id = window.location.hash.match(/^#session-([a-f0-9]{32})$/)?.[1];
  if (id) await showSession(await api("session/" + id), true);
  else renderLobby();
});

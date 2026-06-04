const state = {
  tasks: [],
  currentTask: null,
  currentUser: null,
  users: [],
  tutorHistory: [],
  tutorStarted: false,
  editorDirty: false,
  activeMobileView: "code",
};

const els = {
  activeUser: document.querySelector("#active-user"),
  mobileTaskTitle: document.querySelector("#mobile-task-title"),
  mobileTabs: document.querySelectorAll(".mobile-tab"),
  userSelect: document.querySelector("#user-select"),
  switchUser: document.querySelector("#switch-user"),
  newUser: document.querySelector("#new-user"),
  createUser: document.querySelector("#create-user"),
  languageFilter: document.querySelector("#language-filter"),
  difficultyFilter: document.querySelector("#difficulty-filter"),
  taskListStatus: document.querySelector("#task-list-status"),
  taskList: document.querySelector("#task-list"),
  recommendationStatus: document.querySelector("#recommendation-status"),
  recommendationList: document.querySelector("#recommendation-list"),
  taskMeta: document.querySelector("#task-meta"),
  taskTitle: document.querySelector("#task-title"),
  taskPrompt: document.querySelector("#task-prompt"),
  visibleTests: document.querySelector("#visible-tests"),
  entrypoint: document.querySelector("#entrypoint"),
  editorStatus: document.querySelector("#editor-status"),
  codeEditor: document.querySelector("#code-editor"),
  lineNumbers: document.querySelector("#line-numbers"),
  completionBox: document.querySelector("#completion-box"),
  resetCode: document.querySelector("#reset-code"),
  submitCode: document.querySelector("#submit-code"),
  taskTutor: document.querySelector("#task-tutor"),
  taskTutorPanel: document.querySelector("#task-tutor-panel"),
  taskTutorMeta: document.querySelector("#task-tutor-meta"),
  taskTutorTitle: document.querySelector("#task-tutor-title"),
  taskTutorClose: document.querySelector("#task-tutor-close"),
  taskTutorProvider: document.querySelector("#task-tutor-provider"),
  taskTutorModel: document.querySelector("#task-tutor-model"),
  taskTutorEndpoint: document.querySelector("#task-tutor-endpoint"),
  taskTutorOpenrouterModel: document.querySelector("#task-tutor-openrouter-model"),
  taskTutorQuestion: document.querySelector("#task-tutor-question"),
  taskTutorAsk: document.querySelector("#task-tutor-ask"),
  taskTutorClear: document.querySelector("#task-tutor-clear"),
  taskTutorAnswer: document.querySelector("#task-tutor-answer"),
  runSummary: document.querySelector("#run-summary"),
  runOutput: document.querySelector("#run-output"),
  progressStatus: document.querySelector("#progress-status"),
  progress: document.querySelector("#progress"),
  syntaxLibrary: document.querySelector("#syntax-library"),
};

const completions = {
  python: ["def", "return", "for", "while", "if", "elif", "else", "import", "range", "len", "sum", "min", "max", "list", "dict", "assert"],
  cpp: ["#include <vector>", "#include <string>", "#include <algorithm>", "std::vector", "std::string", "return", "for", "while", "if", "else", "assert"],
};

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || "Request failed");
  }
  return payload;
}

async function boot() {
  document.body.classList.add("mobile-view-code");
  wireEvents();
  setEditorEmptyState();
  try {
    await refreshUsers();
    await refreshTasks({ preserveCurrent: true });
    await Promise.all([refreshProgress(), refreshRecommendations(), refreshLibrary()]);
  } catch (error) {
    showGlobalError(error);
  }
}

function wireEvents() {
  els.mobileTabs.forEach((button) => {
    button.addEventListener("click", () => setMobileView(button.dataset.view));
  });
  els.languageFilter.addEventListener("change", () => refreshTasks({ preserveCurrent: false }));
  els.difficultyFilter.addEventListener("change", () => refreshTasks({ preserveCurrent: false }));
  els.resetCode.addEventListener("click", () => {
    if (state.currentTask) {
      els.codeEditor.value = state.currentTask.starter_code;
      state.editorDirty = false;
      setEditorStatus("Starter restored");
      setRunState("Idle", "neutral", "No submission yet.");
      updateLineNumbers();
    }
  });
  els.submitCode.addEventListener("click", submitCurrent);
  els.taskTutor.addEventListener("click", openTaskTutor);
  els.taskTutorClose.addEventListener("click", () => els.taskTutorPanel.classList.add("hidden"));
  els.taskTutorAsk.addEventListener("click", askTaskTutor);
  els.taskTutorClear.addEventListener("click", () => {
    els.taskTutorQuestion.value = "";
    els.taskTutorQuestion.focus();
  });
  els.taskTutorProvider.addEventListener("change", updateTaskTutorMode);
  els.switchUser.addEventListener("click", switchUser);
  els.createUser.addEventListener("click", createUser);
  els.codeEditor.addEventListener("input", () => {
    state.editorDirty = true;
    updateLineNumbers();
    maybeShowCompletions();
  });
  els.codeEditor.addEventListener("keydown", handleEditorKeydown);
  els.codeEditor.addEventListener("scroll", () => {
    els.lineNumbers.scrollTop = els.codeEditor.scrollTop;
  });
}

async function refreshUsers() {
  setText(els.activeUser, "Loading users...");
  const payload = await api("/api/users");
  state.users = payload.users;
  state.currentUser = payload.current_user;
  setText(els.activeUser, `Active user: ${payload.current_user.username}`);
  replaceChildren(els.userSelect);
  for (const user of payload.users) {
    const option = document.createElement("option");
    option.value = user.username;
    option.textContent = user.username;
    option.selected = user.username === payload.current_user.username;
    els.userSelect.append(option);
  }
}

async function refreshTasks({ preserveCurrent = true } = {}) {
  setText(els.taskListStatus, "Loading tasks...");
  replaceChildren(els.taskList);
  const params = new URLSearchParams();
  if (els.languageFilter.value) params.set("language", els.languageFilter.value);
  if (els.difficultyFilter.value) params.set("difficulty", els.difficultyFilter.value);
  const payload = await api(`/api/tasks?${params}`);
  state.tasks = payload.tasks;
  renderTasks();
  if (!state.tasks.length) {
    setText(els.taskListStatus, "No tasks match these filters.");
    if (!preserveCurrent) setEditorEmptyState();
    return;
  }
  setText(els.taskListStatus, `${state.tasks.length} task${state.tasks.length === 1 ? "" : "s"} available`);
  const currentStillVisible = state.currentTask && state.tasks.some((task) => task.id === state.currentTask.id);
  if (!preserveCurrent || !state.currentTask || !currentStillVisible) {
    await loadTask(state.tasks[0].id, { forceStarter: true });
  }
}

function renderTasks() {
  replaceChildren(els.taskList);
  for (const task of state.tasks) {
    els.taskList.append(createTaskButton(task, { active: state.currentTask?.id === task.id }));
  }
}

function createTaskButton(task, { active = false, recommendation = null } = {}) {
  const item = document.createElement("button");
  item.type = "button";
  item.className = ["task-item", task.status === "completed" ? "done" : "", active ? "active" : ""].filter(Boolean).join(" ");
  item.addEventListener("click", () => loadTask(task.id, { forceStarter: true }));

  const titleLine = document.createElement("div");
  titleLine.className = "task-title-line";
  const title = document.createElement("strong");
  title.textContent = task.title;
  titleLine.append(title);
  if (task.status === "completed") {
    titleLine.append(chip("Done", "good"));
  }

  const meta = document.createElement("div");
  meta.className = "task-meta-row";
  meta.append(
    chip(sourceLabel(task), "accent"),
    chip(task.language),
    chip(`L${task.difficulty_level}`),
    chip(task.difficulty || "unknown"),
  );

  const topics = document.createElement("div");
  topics.className = "chip-row";
  for (const topic of (task.topics || task.concepts || []).slice(0, 4)) {
    topics.append(chip(topic));
  }

  item.append(titleLine, meta, topics);
  if (recommendation) {
    const reason = document.createElement("em");
    reason.className = "task-reason";
    reason.textContent = `${recommendation.reason_codes.join(", ")} | score ${recommendation.score}`;
    item.append(reason);
  }
  return item;
}

async function loadTask(taskId, { forceStarter = false } = {}) {
  setEditorStatus("Loading task...");
  try {
    const payload = await api(`/api/tasks/${taskId}`);
    const wasSameTask = state.currentTask?.id === payload.task.id;
    state.currentTask = payload.task;
    els.taskMeta.textContent = `${sourceLabel(payload.task)} | ${payload.task.language} | ${payload.task.difficulty} | level ${payload.task.difficulty_level}`;
    els.taskTitle.textContent = payload.task.title;
    els.mobileTaskTitle.textContent = payload.task.title;
    els.taskPrompt.textContent = payload.task.prompt || "No problem statement was provided by the source. Use the visible tests to infer the expected behavior.";
    els.visibleTests.textContent = payload.task.visible_tests.join("\n\n");
    els.entrypoint.textContent = payload.task.entrypoint;
    if (forceStarter || !wasSameTask || !state.editorDirty) {
      els.codeEditor.value = payload.task.starter_code;
      state.editorDirty = false;
    }
    setRunState("Idle", "neutral", "No submission yet.");
    setEditorStatus(state.editorDirty ? "Unsaved practice code" : "Ready");
    state.tutorHistory = loadTaskTutorHistory(payload.task.id);
    state.tutorStarted = state.tutorHistory.length > 0;
    els.taskTutorPanel.classList.add("hidden");
    updateLineNumbers();
    renderTasks();
    setMobileView(window.matchMedia("(max-width: 820px)").matches ? "code" : state.activeMobileView);
  } catch (error) {
    setEditorStatus("Task load failed");
    setRunState("Error", "bad", error.message);
  }
}

async function submitCurrent() {
  if (!state.currentTask) return;
  els.submitCode.disabled = true;
  setEditorStatus("Running in Docker...");
  setRunState("Running", "warn", "Running tests. The first run can take longer while Docker prepares the image.");
  try {
    const payload = await api("/api/submit", {
      method: "POST",
      body: JSON.stringify({ task_id: state.currentTask.id, code: els.codeEditor.value }),
    });
    const result = payload.result;
    state.editorDirty = false;
    setEditorStatus(result.passed ? "Passed" : "Failed");
    renderResult(result, payload.unlocked);
    await Promise.all([
      refreshTasks({ preserveCurrent: true }),
      refreshProgress(),
      refreshRecommendations(),
      refreshLibrary(),
    ]);
  } catch (error) {
    setEditorStatus("Error");
    setRunState("Error", "bad", error.message);
  } finally {
    els.submitCode.disabled = false;
  }
}

function renderResult(result, unlocked) {
  setRunSummary(result.passed ? "Passed" : "Failed", result.passed ? "good" : "bad");
  replaceChildren(els.runOutput);
  const lines = [
    `${result.passed ? "Passed" : "Failed"} | phase: ${result.phase} | ${result.duration_ms} ms`,
    result.error ? `Error: ${result.error}` : "",
    unlocked?.length ? `Unlocked: ${unlocked.join(", ")}` : "",
    result.stdout ? `stdout:\n${result.stdout}` : "",
    result.stderr ? `stderr:\n${result.stderr}` : "",
  ].filter(Boolean);
  els.runOutput.textContent = lines.join("\n\n");
  els.runOutput.className = result.passed ? "pass" : "fail";
}

async function refreshProgress() {
  setProgressState("Loading", "neutral");
  const payload = await api("/api/progress");
  setProgressState("Ready", "good");
  replaceChildren(els.progress);

  const summary = document.createElement("div");
  summary.className = "progress-summary";
  summary.append(
    metric(payload.completed_tasks, `of ${payload.available_tasks} available`),
    metric(payload.attempts, "attempts"),
  );
  els.progress.append(summary);

  if (payload.mastery.length) {
    const list = document.createElement("ul");
    list.className = "simple-list";
    for (const row of payload.mastery.slice(0, 8)) {
      const item = document.createElement("li");
      item.textContent = `${row.topic}: ${row.completions}/${row.attempts}, score ${row.score}`;
      list.append(item);
    }
    els.progress.append(list);
  } else {
    els.progress.append(emptyText("Complete a task to build topic mastery."));
  }
}

async function refreshRecommendations() {
  setText(els.recommendationStatus, "Loading recommendations...");
  replaceChildren(els.recommendationList);
  const payload = await api("/api/recommendations");
  if (!payload.recommendations.length) {
    setText(els.recommendationStatus, "Submit a task to build recommendations.");
    return;
  }
  setText(els.recommendationStatus, `${payload.recommendations.length} next step${payload.recommendations.length === 1 ? "" : "s"}`);
  for (const recommendation of payload.recommendations) {
    els.recommendationList.append(createTaskButton(recommendation.task, { recommendation }));
  }
}

async function refreshLibrary() {
  const payload = await api("/api/library");
  replaceChildren(els.syntaxLibrary);
  if (!payload.syntax_library.length) {
    els.syntaxLibrary.append(emptyText("Syntax you use will appear here."));
    return;
  }
  const list = document.createElement("ul");
  list.className = "simple-list";
  for (const item of payload.syntax_library.slice(0, 8)) {
    const li = document.createElement("li");
    li.textContent = `${item.label}: ${item.successful}/${item.seen}`;
    list.append(li);
  }
  els.syntaxLibrary.append(list);
}

async function switchUser() {
  await api("/api/users/switch", {
    method: "POST",
    body: JSON.stringify({ username: els.userSelect.value }),
  });
  state.currentTask = null;
  state.editorDirty = false;
  await refreshUsers();
  await refreshTasks({ preserveCurrent: false });
  await Promise.all([refreshProgress(), refreshRecommendations(), refreshLibrary()]);
}

async function createUser() {
  const username = els.newUser.value.trim();
  if (!username) return;
  await api("/api/users", {
    method: "POST",
    body: JSON.stringify({ username }),
  });
  els.newUser.value = "";
  state.currentTask = null;
  state.editorDirty = false;
  await refreshUsers();
  await refreshTasks({ preserveCurrent: false });
  await Promise.all([refreshProgress(), refreshRecommendations(), refreshLibrary()]);
}

async function openTaskTutor() {
  if (!state.currentTask) return;
  els.taskTutorPanel.classList.remove("hidden");
  els.taskTutorMeta.textContent = `${sourceLabel(state.currentTask)} | ${state.currentTask.language} | ${state.currentTask.difficulty}`;
  els.taskTutorTitle.textContent = `Hint Tutor: ${state.currentTask.title}`;
  await loadTaskTutorConfig();
  if (state.tutorStarted) {
    renderTaskTutorTranscript("Loaded saved tutor chat for this problem.");
    els.taskTutorQuestion.placeholder = "Reply to the tutor here, then click Send.";
  } else {
    els.taskTutorQuestion.value = buildTaskTutorPrompt();
    renderTaskTutorTranscript("Edit the prompt if useful, then click Ask. The tutor is instructed not to give the exact solution.");
  }
  updateTaskTutorMode();
  els.taskTutorQuestion.focus();
}

async function loadTaskTutorConfig() {
  try {
    const config = await api("/api/tutor/config");
    els.taskTutorEndpoint.value = config.local?.endpoint || els.taskTutorEndpoint.value;
    els.taskTutorModel.value = config.local?.model || els.taskTutorModel.value;
    els.taskTutorOpenrouterModel.value = config.openrouter?.model || els.taskTutorOpenrouterModel.value;
  } catch {
    els.taskTutorAnswer.textContent = "Tutor config could not be loaded. Check Tutor Setup.";
  }
}

async function askTaskTutor() {
  if (!state.currentTask) return;
  const message = els.taskTutorQuestion.value.trim();
  if (!message) {
    renderTaskTutorTranscript("Type a hint request before asking the tutor.");
    return;
  }
  els.taskTutorAsk.disabled = true;
  els.taskTutorAnswer.textContent = state.tutorStarted ? "Sending..." : "Asking for a hint...";
  try {
    const payload = await api("/api/tutor", {
      method: "POST",
      body: JSON.stringify({
        provider: els.taskTutorProvider.value,
        model: els.taskTutorProvider.value === "openrouter" ? els.taskTutorOpenrouterModel.value : els.taskTutorModel.value,
        endpoint: els.taskTutorEndpoint.value,
        language: state.currentTask.language,
        group: "practice_problem",
        concept: state.currentTask.id,
        title: state.currentTask.title,
        tutorial: state.currentTask.prompt,
        example: els.visibleTests.textContent,
        question: state.tutorStarted ? message : "",
        prompt_override: state.tutorStarted ? "" : message,
        history: state.tutorHistory,
      }),
    });
    state.tutorHistory.push({ role: "user", content: message });
    if (payload.answer) {
      state.tutorHistory.push({ role: "assistant", content: payload.answer });
    }
    state.tutorStarted = true;
    saveTaskTutorHistory();
    renderTaskTutorTranscript(payload.error || "No answer returned. Check the selected provider, endpoint, and model.");
    els.taskTutorQuestion.value = "";
    els.taskTutorQuestion.placeholder = "Reply to the tutor here, then click Send.";
    updateTaskTutorMode();
  } catch (error) {
    renderTaskTutorTranscript(error.message);
  } finally {
    els.taskTutorAsk.disabled = false;
  }
}

function buildTaskTutorPrompt() {
  const code = els.codeEditor.value.trim();
  return [
    "You are a programming tutor helping with a coding practice problem.",
    "Do not provide the exact final solution or complete replacement code.",
    "Help with syntax, relevant concepts, algorithmic strategy, debugging steps, and small illustrative snippets only.",
    "If the learner asks for the answer, redirect them toward the next small step.",
    "",
    `Language: ${state.currentTask.language}`,
    `Problem: ${state.currentTask.title}`,
    `Difficulty: ${state.currentTask.difficulty} level ${state.currentTask.difficulty_level}`,
    `Concepts: ${(state.currentTask.concepts || []).join(", ")}`,
    "",
    `Problem statement:\n${state.currentTask.prompt || "No prompt provided."}`,
    "",
    `Visible tests:\n${els.visibleTests.textContent || "No visible tests."}`,
    "",
    `Current learner code:\n${code || state.currentTask.starter_code}`,
    "",
    "Learner request:\nPlease give me a helpful hint for the next step without giving the exact solution.",
  ].join("\n");
}

function updateTaskTutorMode() {
  els.taskTutorAsk.textContent = state.tutorStarted ? "Send" : "Ask";
  els.taskTutorModel.disabled = els.taskTutorProvider.value !== "local";
  els.taskTutorEndpoint.disabled = els.taskTutorProvider.value !== "local";
  els.taskTutorOpenrouterModel.disabled = els.taskTutorProvider.value !== "openrouter";
}

function renderTaskTutorTranscript(fallback = "") {
  if (!state.tutorHistory.length) {
    els.taskTutorAnswer.textContent = fallback;
    return;
  }
  const transcript = state.tutorHistory
    .map((message, index) => `${message.role === "user" ? "You" : "Tutor"}:\n${visibleTaskTutorMessage(message, index)}`)
    .join("\n\n");
  els.taskTutorAnswer.textContent = fallback ? `${transcript}\n\n${fallback}` : transcript;
}

function visibleTaskTutorMessage(message, index) {
  if (index === 0 && message.role === "user" && message.content.length > 900) {
    return "[edited initial hint prompt]";
  }
  return message.content;
}

function taskTutorStorageKey(taskId = state.currentTask?.id) {
  return `ltwyl.problemTutor.${taskId}`;
}

function loadTaskTutorHistory(taskId) {
  try {
    const parsed = JSON.parse(localStorage.getItem(taskTutorStorageKey(taskId)) || "[]");
    if (!Array.isArray(parsed)) return [];
    return parsed
      .filter((message) => message && ["user", "assistant"].includes(message.role) && message.content)
      .map((message) => ({ role: message.role, content: String(message.content) }));
  } catch {
    return [];
  }
}

function saveTaskTutorHistory() {
  if (!state.currentTask) return;
  localStorage.setItem(taskTutorStorageKey(), JSON.stringify(state.tutorHistory));
}

function handleEditorKeydown(event) {
  if (event.key === "Tab") {
    event.preventDefault();
    insertAtCursor("    ");
  }
  if (event.key === "(") {
    event.preventDefault();
    insertAtCursor("()");
    els.codeEditor.selectionStart -= 1;
    els.codeEditor.selectionEnd -= 1;
  }
  if (event.ctrlKey && event.key === " ") {
    event.preventDefault();
    showCompletions();
  }
}

function insertAtCursor(text) {
  const start = els.codeEditor.selectionStart;
  const end = els.codeEditor.selectionEnd;
  els.codeEditor.value = els.codeEditor.value.slice(0, start) + text + els.codeEditor.value.slice(end);
  els.codeEditor.selectionStart = start + text.length;
  els.codeEditor.selectionEnd = start + text.length;
  state.editorDirty = true;
  updateLineNumbers();
}

function updateLineNumbers() {
  const count = Math.max(1, els.codeEditor.value.split("\n").length);
  els.lineNumbers.textContent = Array.from({ length: count }, (_, index) => index + 1).join("\n");
}

function maybeShowCompletions() {
  const prefix = currentPrefix();
  if (prefix.length < 2) {
    els.completionBox.classList.add("hidden");
    return;
  }
  showCompletions(prefix);
}

function showCompletions(prefix = currentPrefix()) {
  const language = state.currentTask?.language || "python";
  const matches = (completions[language] || []).filter((item) => item.toLowerCase().startsWith(prefix.toLowerCase())).slice(0, 6);
  if (!matches.length) {
    els.completionBox.classList.add("hidden");
    return;
  }
  replaceChildren(els.completionBox);
  for (const match of matches) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = match;
    button.addEventListener("click", () => applyCompletion(prefix, match));
    els.completionBox.append(button);
  }
  els.completionBox.classList.remove("hidden");
}

function applyCompletion(prefix, replacement) {
  const start = els.codeEditor.selectionStart - prefix.length;
  const end = els.codeEditor.selectionStart;
  els.codeEditor.value = els.codeEditor.value.slice(0, start) + replacement + els.codeEditor.value.slice(end);
  els.codeEditor.selectionStart = start + replacement.length;
  els.codeEditor.selectionEnd = start + replacement.length;
  els.completionBox.classList.add("hidden");
  els.codeEditor.focus();
  state.editorDirty = true;
  updateLineNumbers();
}

function currentPrefix() {
  const before = els.codeEditor.value.slice(0, els.codeEditor.selectionStart);
  const match = before.match(/[A-Za-z_:#<][A-Za-z0-9_:<>#]*$/);
  return match ? match[0] : "";
}

function setMobileView(view) {
  state.activeMobileView = view;
  document.body.classList.remove("mobile-view-problems", "mobile-view-code", "mobile-view-progress");
  document.body.classList.add(`mobile-view-${view}`);
  els.mobileTabs.forEach((button) => {
    button.classList.toggle("active", button.dataset.view === view);
  });
}

function setEditorEmptyState() {
  state.currentTask = null;
  els.taskMeta.textContent = "Select a task";
  els.taskTitle.textContent = "Choose a practice problem";
  els.mobileTaskTitle.textContent = "Practice";
  els.taskPrompt.textContent = "Pick a task from the problem list to load its prompt, starter code, and tests.";
  els.visibleTests.textContent = "";
  els.entrypoint.textContent = "solution.py";
  els.codeEditor.value = "";
  state.editorDirty = false;
  setEditorStatus("Ready");
  setRunState("Idle", "neutral", "No submission yet.");
  updateLineNumbers();
}

function setEditorStatus(value) {
  els.editorStatus.textContent = value;
}

function setRunState(label, mood, output) {
  setRunSummary(label, mood);
  els.runOutput.className = "";
  els.runOutput.textContent = output;
}

function setRunSummary(label, mood) {
  els.runSummary.textContent = label;
  els.runSummary.className = `state-pill ${mood}`;
}

function setProgressState(label, mood) {
  els.progressStatus.textContent = label;
  els.progressStatus.className = `state-pill ${mood}`;
}

function showGlobalError(error) {
  setText(els.taskListStatus, "Startup failed.");
  setRunState("Error", "bad", error.message);
}

function chip(text, variant = "") {
  const span = document.createElement("span");
  span.className = ["chip", variant].filter(Boolean).join(" ");
  span.textContent = text;
  return span;
}

function metric(value, label) {
  const box = document.createElement("div");
  box.className = "metric";
  const strong = document.createElement("strong");
  strong.textContent = value;
  const span = document.createElement("span");
  span.textContent = label;
  box.append(strong, span);
  return box;
}

function emptyText(text) {
  const p = document.createElement("p");
  p.className = "meta";
  p.textContent = text;
  return p;
}

function replaceChildren(element, ...children) {
  element.replaceChildren(...children);
}

function setText(element, text) {
  element.textContent = text;
}

function sourceLabel(task) {
  const labels = {
    mbpp: "MBPP",
    exercism_python: "Exercism Python",
    builtin_template_library: "Template Fixture",
    local_authored: "Local Authored",
  };
  return labels[task.source_name] || task.source_name || task.track || "Unknown Source";
}

boot();

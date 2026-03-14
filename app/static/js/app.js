const ui = window.KombeeUI;

const form = document.getElementById("orchestrationForm");
const promptInput = document.getElementById("userPrompt");
const outputSelect = document.getElementById("preferredOutput");
const submitButton = document.getElementById("submitButton");
const clearButton = document.getElementById("clearButton");
const copyButton = document.getElementById("copyButton");
const refreshLogsButton = document.getElementById("refreshLogsButton");
const requestStatus = document.getElementById("requestStatus");
const responseOutput = document.getElementById("responseOutput");
const payloadOutput = document.getElementById("payloadOutput");
const taskTypeValue = document.getElementById("taskTypeValue");
const modelValue = document.getElementById("modelValue");
const retryValue = document.getElementById("retryValue");
const providerValue = document.getElementById("providerValue");
const tokensValue = document.getElementById("tokensValue");
const finishReasonValue = document.getElementById("finishReasonValue");
const classificationTrace = document.getElementById("classificationTrace");
const complexityTrace = document.getElementById("complexityTrace");
const validationTrace = document.getElementById("validationTrace");
const executionTrace = document.getElementById("executionTrace");
const observabilityTrace = document.getElementById("observabilityTrace");
const historyList = document.getElementById("historyList");
const logsList = document.getElementById("logsList");
const logsMeta = document.getElementById("logsMeta");
const tabButtons = [...document.querySelectorAll("[data-tab-target]")];
const tabPanels = [...document.querySelectorAll("[data-tab-panel]")];
const sampleCards = [...document.querySelectorAll(".sample-card")];
const flowSteps = [...document.querySelectorAll(".flow-step")];

const historyState = [];
let flowTimer = null;

const setTab = ui.createTabController({
    buttons: tabButtons,
    panels: tabPanels,
    defaultTab: "response",
});

const logViewer = ui.createLogViewer({
    metaElement: logsMeta,
    listElement: logsList,
    refreshButton: refreshLogsButton,
    source: "backbone",
    limit: 30,
    tabSetter: setTab,
    tabName: "logs",
});

function resetFlow() {
    flowSteps.forEach((step) => {
        step.classList.remove("is-active", "is-done");
    });
}

function startFlowAnimation() {
    resetFlow();
    let index = 0;
    flowTimer = window.setInterval(() => {
        flowSteps.forEach((step, position) => {
            step.classList.toggle("is-active", position === index);
            step.classList.toggle("is-done", position < index);
        });
        index = (index + 1) % flowSteps.length;
    }, 280);
}

function completeFlow() {
    if (flowTimer) {
        window.clearInterval(flowTimer);
        flowTimer = null;
    }
    flowSteps.forEach((step) => {
        step.classList.remove("is-active");
        step.classList.add("is-done");
    });
}

function formatList(items) {
    return items && items.length ? items.join(", ") : "None";
}

function updateTrace(response) {
    const trace = response.response.trace;
    const validation = trace.validation;
    const observability = response.observability;
    const responseMeta = response.response;
    const execution = responseMeta.execution;
    const riskState = trace.risk_check.approved ? "approved" : `blocked: ${formatList(trace.risk_check.issues)}`;

    taskTypeValue.textContent = trace.classification.task_type;
    modelValue.textContent = responseMeta.model_used;
    retryValue.textContent = String(trace.retry_count);
    providerValue.textContent = execution.provider;
    tokensValue.textContent = String(responseMeta.token_usage.total_tokens ?? 0);
    finishReasonValue.textContent = execution.finish_reason || "N/A";

    classificationTrace.textContent =
        `Type: ${trace.classification.task_type}\n` +
        `Confidence: ${trace.classification.confidence}\n` +
        `Why: ${trace.classification.rationale}`;

    complexityTrace.textContent =
        `Complexity: ${trace.complexity.label} (${trace.complexity.score})\n` +
        `Cost policy: ${trace.cost_decision.policy_name}\n` +
        `Premium path: ${trace.cost_decision.use_premium_path}\n` +
        `Risk: ${riskState}\n` +
        `Route: ${trace.route_plan.route_reason}`;

    validationTrace.textContent =
        `Valid: ${validation.is_valid}\n` +
        `Checks: ${formatList(validation.checks_run)}\n` +
        `Errors: ${formatList(validation.errors)}\n` +
        `Context source: ${trace.context.source}\n` +
        `Context snippets: ${trace.context.snippets.length}`;

    executionTrace.textContent =
        `Provider: ${execution.provider}\n` +
        `Fallback used: ${execution.fallback_used}\n` +
        `Fallback reason: ${execution.fallback_reason || "None"}\n` +
        `Finish reason: ${execution.finish_reason || "N/A"}\n` +
        `Raw metadata: ${JSON.stringify(execution.raw_response_metadata || {}, null, 2)}`;

    observabilityTrace.textContent =
        `Request ID: ${observability.request_id}\n` +
        `Timestamp: ${observability.timestamp_utc}\n` +
        `Provider: ${observability.provider}\n` +
        `Fallback used: ${observability.fallback_used}\n` +
        `Fallback reason: ${observability.fallback_reason || "None"}\n` +
        `Retries: ${observability.retries}\n` +
        `Total tokens: ${observability.total_tokens}\n` +
        `Estimated cost: $${observability.estimated_cost_usd}`;
}

function renderHistory() {
    if (!historyState.length) {
        historyList.innerHTML = '<div class="history-empty">No runs captured yet.</div>';
        return;
    }

    historyList.innerHTML = historyState
        .map(
            (item, index) => `
                <article class="history-item">
                    <strong>${ui.escapeHtml(item.taskType)} via ${ui.escapeHtml(item.model)}</strong>
                    <span>${ui.escapeHtml(item.prompt)}</span>
                    <button type="button" data-history-index="${index}">Reload into workspace</button>
                </article>
            `
        )
        .join("");

    historyList.querySelectorAll("[data-history-index]").forEach((button) => {
        button.addEventListener("click", () => {
            const item = historyState[Number(button.dataset.historyIndex)];
            promptInput.value = item.fullPrompt;
            outputSelect.value = item.outputFormat;
            responseOutput.textContent = item.response;
            payloadOutput.textContent = item.payload;
            setTab("response");
        });
    });
}

function pushHistory(payload, response) {
    historyState.unshift({
        prompt: payload.user_prompt.slice(0, 96),
        fullPrompt: payload.user_prompt,
        outputFormat: payload.preferred_output,
        taskType: response.response.trace.classification.task_type,
        model: response.response.model_used,
        response: response.response.content,
        payload: JSON.stringify(response, null, 2),
    });
    historyState.splice(5);
    renderHistory();
}

async function handleSubmit(event) {
    event.preventDefault();
    const payload = {
        user_prompt: promptInput.value.trim(),
        preferred_output: outputSelect.value,
    };

    if (!payload.user_prompt) {
        ui.setStatusChip(requestStatus, "Prompt required", "status-error");
        promptInput.focus();
        return;
    }

    submitButton.disabled = true;
    ui.setStatusChip(requestStatus, "Routing");
    responseOutput.textContent = "Running orchestration request...";
    payloadOutput.textContent = JSON.stringify(payload, null, 2);
    setTab("response");
    startFlowAnimation();

    try {
        const res = await fetch("/api/v1/orchestrate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        if (!res.ok) {
            const errorText = await res.text();
            throw new Error(errorText || `Request failed with status ${res.status}`);
        }

        const data = await res.json();
        responseOutput.textContent = data.response.content;
        payloadOutput.textContent = JSON.stringify(data, null, 2);
        updateTrace(data);
        pushHistory(payload, data);
        completeFlow();

        const modelUsed = data.response.model_used || "";
        const isMock = modelUsed.endsWith("-mock");
        const fallbackReason = data.response.execution.fallback_reason;
        const statusText = isMock
            ? `Mock mode: ${fallbackReason || "provider unavailable"}`
            : data.response.execution.fallback_used
                ? `Completed after key fallback: ${fallbackReason || "primary key failed"}`
                : "Completed";
        ui.setStatusChip(requestStatus, statusText, isMock ? "status-warn" : "status-success");
        await logViewer.load();
    } catch (error) {
        if (flowTimer) {
            window.clearInterval(flowTimer);
            flowTimer = null;
        }
        resetFlow();
        responseOutput.textContent = `Request failed.\n\n${error.message}`;
        ui.setStatusChip(requestStatus, "Request failed", "status-error");
        await logViewer.load();
    } finally {
        submitButton.disabled = false;
    }
}

function handleClear() {
    promptInput.value = "";
    outputSelect.value = "markdown";
    responseOutput.textContent = "No request has been routed yet.";
    payloadOutput.textContent = "Awaiting payload.";
    classificationTrace.textContent = "No trace yet.";
    complexityTrace.textContent = "No trace yet.";
    validationTrace.textContent = "No trace yet.";
    executionTrace.textContent = "No trace yet.";
    observabilityTrace.textContent = "No trace yet.";
    taskTypeValue.textContent = "Waiting";
    modelValue.textContent = "Not selected";
    retryValue.textContent = "0";
    providerValue.textContent = "Unknown";
    tokensValue.textContent = "0";
    finishReasonValue.textContent = "N/A";
    ui.setStatusChip(requestStatus, "Idle");
    resetFlow();
    setTab("response");
}

form.addEventListener("submit", handleSubmit);
clearButton.addEventListener("click", handleClear);
copyButton.addEventListener("click", () => ui.copyText(responseOutput.textContent, {
    button: copyButton,
    successText: "Copied",
    resetText: "Copy Output",
}));

sampleCards.forEach((button) => {
    button.addEventListener("click", () => {
        promptInput.value = button.dataset.prompt;
        outputSelect.value = button.dataset.format;
        promptInput.focus();
    });
});

renderHistory();
logViewer.load();

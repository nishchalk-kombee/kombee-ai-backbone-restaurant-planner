(() => {
    function setStatusChip(element, text, cls = "") {
        if (!element) {
            return;
        }
        element.textContent = text;
        element.className = ["pulse-status", cls].filter(Boolean).join(" ");
    }

    function animateNumber(element, value, formatter = (current) => current.toLocaleString()) {
        if (!element) {
            return;
        }
        const target = Number(value || 0);
        const start = Number(String(element.dataset.current || "0").replace(/,/g, "")) || 0;
        const delta = target - start;
        const duration = 350;
        const startTime = performance.now();

        function frame(now) {
            const progress = Math.min((now - startTime) / duration, 1);
            const current = start + delta * progress;
            element.textContent = formatter(Math.round(current));
            if (progress < 1) {
                window.requestAnimationFrame(frame);
            } else {
                element.dataset.current = String(target);
                element.textContent = formatter(target);
            }
        }

        window.requestAnimationFrame(frame);
    }

    function createTabController({
        buttons,
        panels,
        buttonAttribute = "tabTarget",
        panelAttribute = "tabPanel",
        defaultTab = "",
    }) {
        const buttonList = Array.from(buttons || []);
        const panelList = Array.from(panels || []);

        function setActive(target) {
            buttonList.forEach((button) => {
                button.classList.toggle("active", button.dataset[buttonAttribute] === target);
            });
            panelList.forEach((panel) => {
                panel.classList.toggle("active", panel.dataset[panelAttribute] === target);
            });
        }

        buttonList.forEach((button) => {
            button.addEventListener("click", () => setActive(button.dataset[buttonAttribute]));
        });

        if (defaultTab) {
            setActive(defaultTab);
        }

        return setActive;
    }

    async function copyText(text, {
        button,
        successText = "Copied",
        errorText = "Copy unavailable",
        resetText,
        delay = 1200,
    } = {}) {
        const originalLabel = resetText || button?.dataset.resetText || button?.textContent || "Copy";
        if (button) {
            button.dataset.resetText = originalLabel;
        }

        try {
            if (!navigator.clipboard) {
                throw new Error("Clipboard API unavailable");
            }
            await navigator.clipboard.writeText(text);
            if (button) {
                button.textContent = successText;
                window.setTimeout(() => {
                    button.textContent = originalLabel;
                }, delay);
            }
            return true;
        } catch {
            if (button) {
                button.textContent = errorText;
                window.setTimeout(() => {
                    button.textContent = originalLabel;
                }, delay);
            }
            return false;
        }
    }

    function escapeHtml(value = "") {
        return String(value)
            .replaceAll("&", "&amp;")
            .replaceAll("<", "&lt;")
            .replaceAll(">", "&gt;")
            .replaceAll('"', "&quot;")
            .replaceAll("'", "&#39;");
    }

    function formatLogTimestamp(value) {
        if (!value) {
            return "Unknown time";
        }
        const date = new Date(value);
        if (Number.isNaN(date.getTime())) {
            return value;
        }
        return date.toLocaleString();
    }

    function getLogStatusClass(status) {
        switch ((status || "").toLowerCase()) {
            case "success":
                return "is-success";
            case "retrying":
            case "in_progress":
                return "is-warn";
            case "failed":
            case "error":
                return "is-error";
            default:
                return "";
        }
    }

    function createLogViewer({
        metaElement,
        listElement,
        refreshButton,
        source = "all",
        limit = 30,
        endpoint = "/api/v1/logs",
        tabSetter,
        tabName = "logs",
    }) {
        if (!metaElement || !listElement) {
            return {
                load: async () => ({ available: false, entries: [] }),
            };
        }

        function focusLogs() {
            if (typeof tabSetter === "function") {
                tabSetter(tabName);
            }
        }

        function render(payload) {
            const files = payload.log_files || {};
            const fileNames = Object.keys(files);

            if (!payload.available) {
                metaElement.textContent = fileNames.length
                    ? `No ${source === "all" ? "execution" : source} log file is available yet.`
                    : "No execution log file is available yet.";
                listElement.innerHTML = '<div class="history-empty">No log file available yet.</div>';
                return;
            }

            const sourceLabel = source === "all" ? "execution logs" : `${source} logs`;
            const fileSummary = fileNames.length
                ? ` from ${fileNames.map((name) => `${name}: ${files[name]}`).join(" | ")}`
                : "";
            metaElement.textContent = `${payload.returned_entries} of ${payload.total_available_entries} recent ${sourceLabel}${fileSummary}`;

            if (!payload.entries?.length) {
                listElement.innerHTML = '<div class="history-empty">No matching log entries found.</div>';
                return;
            }

            listElement.innerHTML = payload.entries
                .map((entry) => {
                    const status = entry.status || "unknown";
                    const requestId = entry.request_id ? `${entry.request_id.slice(0, 8)}...` : "n/a";
                    const provider = entry.provider || "n/a";
                    const model = entry.model_used || "n/a";
                    const tokens = entry.total_tokens ?? 0;
                    const cost = entry.estimated_cost_usd == null ? "n/a" : `$${Number(entry.estimated_cost_usd).toFixed(4)}`;
                    const entrySource = entry.source || source;

                    return `
                        <article class="log-item">
                            <div class="log-head">
                                <div>
                                    <strong>${escapeHtml(entry.event || "log_entry")}</strong>
                                    <div class="log-time">${escapeHtml(formatLogTimestamp(entry.timestamp_utc))}</div>
                                </div>
                                <span class="log-chip ${getLogStatusClass(status)}">${escapeHtml(status)}</span>
                            </div>
                            <div class="log-meta-grid">
                                <span>Source ${escapeHtml(entrySource)}</span>
                                <span>Request ${escapeHtml(requestId)}</span>
                                <span>Provider ${escapeHtml(provider)}</span>
                                <span>Model ${escapeHtml(model)}</span>
                                <span>Tokens ${escapeHtml(String(tokens))}</span>
                                <span>Cost ${escapeHtml(cost)}</span>
                            </div>
                            <p class="log-preview">${escapeHtml(entry.preview || "No preview recorded.")}</p>
                        </article>
                    `;
                })
                .join("");
        }

        async function load({ focus = false, filters = {} } = {}) {
            if (refreshButton) {
                refreshButton.disabled = true;
            }

            try {
                const search = new URLSearchParams({
                    source,
                    limit: String(limit),
                });
                Object.entries(filters).forEach(([key, value]) => {
                    if (value != null && value !== "") {
                        search.set(key, String(value));
                    }
                });

                const response = await fetch(`${endpoint}?${search.toString()}`);
                if (!response.ok) {
                    const errorText = await response.text();
                    throw new Error(errorText || `Log request failed with status ${response.status}`);
                }
                const payload = await response.json();
                render(payload);
                if (focus) {
                    focusLogs();
                }
                return payload;
            } catch (error) {
                metaElement.textContent = "Could not load execution logs.";
                listElement.innerHTML = `<div class="history-empty">${escapeHtml(error.message || "Unknown error")}</div>`;
                if (focus) {
                    focusLogs();
                }
                return { available: false, entries: [] };
            } finally {
                if (refreshButton) {
                    refreshButton.disabled = false;
                }
            }
        }

        if (refreshButton) {
            refreshButton.addEventListener("click", () => {
                load({ focus: true });
            });
        }

        return { load };
    }

    window.KombeeUI = {
        animateNumber,
        copyText,
        createLogViewer,
        createTabController,
        escapeHtml,
        formatLogTimestamp,
        getLogStatusClass,
        setStatusChip,
    };
})();

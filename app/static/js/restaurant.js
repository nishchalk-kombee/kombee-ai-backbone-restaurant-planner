const ui = window.KombeeUI;

const statusEndpoint = "/api/v1/restaurant/status";
const usersEndpoint = "/api/v1/restaurant/users";
const planEndpoint = "/api/v1/restaurant/plan";
const uploadEndpoint = "/api/v1/restaurant/plan/upload";
const historyKey = "kombee_restaurant_planner_history";

const userSelect = document.getElementById("userSelect");
const planningDays = document.getElementById("planningDays");
const planningDaysValue = document.getElementById("planningDaysValue");
const includeSummary = document.getElementById("includeSummary");
const menuFile = document.getElementById("menuFile");
const menuText = document.getElementById("menuText");
const dropzone = document.getElementById("dropzone");
const fileNameValue = document.getElementById("fileNameValue");
const planForm = document.getElementById("planForm");
const clearComposer = document.getElementById("clearComposer");
const planningStatusChip = document.getElementById("planningStatusChip");
const dbStatusChip = document.getElementById("dbStatusChip");
const dbConnectionValue = document.getElementById("dbConnectionValue");
const dbMessageValue = document.getElementById("dbMessageValue");
const dbCallout = document.getElementById("dbCallout");
const dbUsersValue = document.getElementById("dbUsersValue");
const dbProductsValue = document.getElementById("dbProductsValue");
const dbOrdersValue = document.getElementById("dbOrdersValue");
const dbRecentValue = document.getElementById("dbRecentValue");
const restaurantSummary = document.getElementById("restaurantSummary");
const restaurantPayload = document.getElementById("restaurantPayload");
const copyPayloadButton = document.getElementById("copyPayloadButton");
const restaurantRefreshLogsButton = document.getElementById("restaurantRefreshLogsButton");
const restaurantLogsMeta = document.getElementById("restaurantLogsMeta");
const restaurantLogsList = document.getElementById("restaurantLogsList");
const planTableBody = document.querySelector("#planTable tbody");
const snippetList = document.getElementById("snippetList");
const priorityCards = document.getElementById("priorityCards");
const dishPills = document.getElementById("dishPills");
const historyList = document.getElementById("historyList");
const dishCountValue = document.getElementById("dishCountValue");
const itemCountValue = document.getElementById("itemCountValue");
const quantityValue = document.getElementById("quantityValue");
const topShortageValue = document.getElementById("topShortageValue");
const dishCatalog = document.getElementById("dishCatalog");
const menuPreviewList = document.getElementById("menuPreviewList");
const menuBuilderDishCount = document.getElementById("menuBuilderDishCount");
const menuBuilderServingCount = document.getElementById("menuBuilderServingCount");
const sampleButtons = Array.from(document.querySelectorAll(".restaurant-sample"));
const filterButtons = Array.from(document.querySelectorAll("[data-builder-filter]"));
const tabButtons = Array.from(document.querySelectorAll("[data-tab-target]"));
const tabPanels = Array.from(document.querySelectorAll("[data-tab-panel]"));

const flowStepIds = ["stepConnect", "stepIngest", "stepRetrieve", "stepForecast", "stepCart"];
const sampleMenus = {
    "north-indian": "Paneer Butter Masala x 18\nButter Naan x 36\nDal Tadka x 20\nVeg Biryani x 15",
    "quick-serve": "Hakka Noodles x 22\nVeg Fried Rice x 18\nCorn Cheese Balls x 16\nMushroom Masala x 14",
    breakfast: "Masala Dosa x 26\nAloo Paratha x 20\nChole Bhature x 16\nButter Naan x 14",
};

const menuCatalog = [
    {
        name: "Paneer Butter Masala",
        category: "signature",
        collection: "North Indian",
        blurb: "Silky paneer curry that anchors dinner-service menus.",
        defaultServings: 18,
        step: 6,
        accent: "#c45f2d",
        glow: "rgba(196, 95, 45, 0.18)",
    },
    {
        name: "Dal Tadka",
        category: "signature",
        collection: "North Indian",
        blurb: "Reliable lentil base for high-volume vegetarian service.",
        defaultServings: 20,
        step: 5,
        accent: "#b36a1d",
        glow: "rgba(179, 106, 29, 0.18)",
    },
    {
        name: "Butter Naan",
        category: "signature",
        collection: "Tandoor",
        blurb: "Fast-moving bread that supports curry-heavy menus.",
        defaultServings: 30,
        step: 10,
        accent: "#c77b3b",
        glow: "rgba(199, 123, 59, 0.16)",
    },
    {
        name: "Veg Biryani",
        category: "signature",
        collection: "Rice Special",
        blurb: "One-pot rice hero that drives dinner and takeaway demand.",
        defaultServings: 18,
        step: 6,
        accent: "#b76b2a",
        glow: "rgba(183, 107, 42, 0.16)",
    },
    {
        name: "Palak Paneer",
        category: "signature",
        collection: "Green Curry",
        blurb: "Paneer and spinach dish for premium vegetarian ordering.",
        defaultServings: 14,
        step: 4,
        accent: "#32735d",
        glow: "rgba(50, 115, 93, 0.16)",
    },
    {
        name: "Mushroom Masala",
        category: "quick-serve",
        collection: "Express Curry",
        blurb: "Quick-grab gravy option that balances rice and bread combos.",
        defaultServings: 14,
        step: 4,
        accent: "#5f7041",
        glow: "rgba(95, 112, 65, 0.16)",
    },
    {
        name: "Hakka Noodles",
        category: "quick-serve",
        collection: "Express Bowl",
        blurb: "High-turnover noodle bowl for delivery and quick combos.",
        defaultServings: 20,
        step: 5,
        accent: "#8f5f22",
        glow: "rgba(143, 95, 34, 0.16)",
    },
    {
        name: "Veg Fried Rice",
        category: "quick-serve",
        collection: "Express Bowl",
        blurb: "Rice-led combo staple that pairs with dry starters.",
        defaultServings: 18,
        step: 5,
        accent: "#7a6c29",
        glow: "rgba(122, 108, 41, 0.16)",
    },
    {
        name: "Corn Cheese Balls",
        category: "quick-serve",
        collection: "Starter",
        blurb: "Fried appetizer that lifts snack and combo ticket value.",
        defaultServings: 16,
        step: 4,
        accent: "#9b6330",
        glow: "rgba(155, 99, 48, 0.16)",
    },
    {
        name: "Masala Dosa",
        category: "breakfast",
        collection: "Breakfast",
        blurb: "South Indian breakfast anchor with strong morning demand.",
        defaultServings: 24,
        step: 6,
        accent: "#aa6a21",
        glow: "rgba(170, 106, 33, 0.16)",
    },
    {
        name: "Aloo Paratha",
        category: "breakfast",
        collection: "Breakfast",
        blurb: "Comfort breakfast dish that performs well in office zones.",
        defaultServings: 18,
        step: 6,
        accent: "#b47a25",
        glow: "rgba(180, 122, 37, 0.16)",
    },
    {
        name: "Chole Bhature",
        category: "breakfast",
        collection: "Breakfast",
        blurb: "Heavy breakfast plate for late-morning rush windows.",
        defaultServings: 16,
        step: 4,
        accent: "#9d5928",
        glow: "rgba(157, 89, 40, 0.16)",
    },
];

const dishAliases = {
    "paneer butter masala": "Paneer Butter Masala",
    pbm: "Paneer Butter Masala",
    "veg biryani": "Veg Biryani",
    biryani: "Veg Biryani",
    "dal tadka": "Dal Tadka",
    "butter naan": "Butter Naan",
    naan: "Butter Naan",
    "masala dosa": "Masala Dosa",
    dosa: "Masala Dosa",
    "chole bhature": "Chole Bhature",
    "hakka noodles": "Hakka Noodles",
    noodles: "Hakka Noodles",
    "veg fried rice": "Veg Fried Rice",
    "fried rice": "Veg Fried Rice",
    "palak paneer": "Palak Paneer",
    "mushroom masala": "Mushroom Masala",
    "corn cheese balls": "Corn Cheese Balls",
    "aloo paratha": "Aloo Paratha",
    paratha: "Aloo Paratha",
};

const aliasEntries = Object.entries(dishAliases).sort((left, right) => right[0].length - left[0].length);
const catalogByName = new Map(menuCatalog.map((dish) => [dish.name, dish]));

let activeBuilderFilter = "all";
let builderState = new Map();
let syncingMenuText = false;

const setActiveTab = ui.createTabController({
    buttons: tabButtons,
    panels: tabPanels,
    defaultTab: "cart",
});

const restaurantLogViewer = ui.createLogViewer({
    metaElement: restaurantLogsMeta,
    listElement: restaurantLogsList,
    refreshButton: restaurantRefreshLogsButton,
    source: "restaurant",
    limit: 30,
    tabSetter: setActiveTab,
    tabName: "logs",
});

function escapeHtml(value) {
    return ui.escapeHtml(value);
}

function resetFlow() {
    flowStepIds.forEach((id) => {
        const element = document.getElementById(id);
        element.classList.remove("is-active", "is-done");
    });
}

function setFlow(activeIndex, completeUntil = -1) {
    flowStepIds.forEach((id, index) => {
        const element = document.getElementById(id);
        element.classList.toggle("is-active", index === activeIndex);
        element.classList.toggle("is-done", index <= completeUntil);
    });
}

function renderCallout(status) {
    if (status.connected && status.schema_ready && status.orders > 0) {
        dbCallout.className = "restaurant-callout";
        dbCallout.textContent = "PostgreSQL is live and ready. Pick a restaurant operator, provide a menu, and generate the next ingredient order cart.";
        return;
    }

    dbCallout.className = "restaurant-callout is-alert";
    dbCallout.innerHTML = `
        ${status.message || "Restaurant planner data is not ready yet."}
        <code>python scripts\\create_restaurant_schema.py
python scripts\\generate_restaurant_data.py --users 10 --products 50000 --orders-per-user 2000 --lookback-days 180 --reset</code>
    `;
}

function renderRows(rows) {
    if (!rows.length) {
        planTableBody.innerHTML = '<tr><td colspan="4">No ingredients need reordering for this planning window.</td></tr>';
        return;
    }

    planTableBody.innerHTML = rows
        .map((row) => `
            <tr title="${escapeHtml(row.notes || "")}">
                <td class="restaurant-ingredient-cell"><strong>${escapeHtml(row.ingredient)}</strong><small>${escapeHtml(row.unit)}</small></td>
                <td>${row.available_stock}</td>
                <td>${row.predicted_required_quantity}</td>
                <td>${row.recommended_order_quantity}</td>
            </tr>
        `)
        .join("");
}

function renderSnippets(snippets) {
    if (!snippets.length) {
        snippetList.innerHTML = '<div class="history-empty">No menu snippets yet.</div>';
        return;
    }

    snippetList.innerHTML = snippets
        .map((snippet) => `<article class="history-item">${escapeHtml(snippet)}</article>`)
        .join("");
}

function renderPriorityCards(rows) {
    if (!rows.length) {
        priorityCards.innerHTML = '<div class="history-empty">Run a restaurant plan to see the highest-priority ingredients.</div>';
        topShortageValue.textContent = "-";
        return;
    }

    topShortageValue.textContent = `${rows[0].ingredient} (${rows[0].recommended_order_quantity})`;
    priorityCards.innerHTML = rows.slice(0, 4).map((row) => `
        <article class="restaurant-priority-card">
            <span>Priority Ingredient</span>
            <strong>${escapeHtml(row.ingredient)}</strong>
            <small>Order ${row.recommended_order_quantity} ${escapeHtml(row.unit)}</small>
            <small>Stock ${row.available_stock} ${escapeHtml(row.unit)}</small>
        </article>
    `).join("");
}

function renderDishes(dishes) {
    if (!dishes.length) {
        dishPills.innerHTML = '<div class="history-empty">No dishes parsed yet.</div>';
        return;
    }

    dishPills.innerHTML = dishes
        .map((dish) => `<div class="restaurant-pill">${escapeHtml(dish.dish_name)} x ${dish.servings}</div>`)
        .join("");
}

function extractServings(line) {
    const match = line.match(/(?:x|serves?|plates?|qty|quantity)\s*[:=-]?\s*(\d+)|(\d+)\s*(?:plates?|servings?)/i);
    if (!match) {
        const trailing = line.match(/[-:]\s*(\d+)\s*$/);
        return trailing ? Math.max(Number(trailing[1]), 1) : 12;
    }

    const value = match[1] || match[2];
    return Math.max(Number(value || 12), 1);
}

function normalizeLine(line) {
    return line.toLowerCase().replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ").trim();
}

function matchCatalogDish(line) {
    const normalized = normalizeLine(line);
    for (const [alias, canonicalName] of aliasEntries) {
        if (normalized.includes(alias)) {
            return catalogByName.get(canonicalName) || null;
        }
    }
    return null;
}

function parseBuilderStateFromText(text) {
    const dishCounts = new Map();
    const lines = String(text || "").split(/\r?\n/).map((line) => line.trim()).filter(Boolean);

    lines.forEach((line) => {
        const matchedDish = matchCatalogDish(line);
        if (!matchedDish) {
            return;
        }
        const nextCount = (dishCounts.get(matchedDish.name) || 0) + extractServings(line);
        dishCounts.set(matchedDish.name, nextCount);
    });

    return dishCounts;
}

function serializeBuilderState() {
    return menuCatalog
        .filter((dish) => builderState.has(dish.name))
        .map((dish) => `${dish.name} x ${builderState.get(dish.name)}`)
        .join("\n");
}

function renderBuilderStats() {
    ui.animateNumber(menuBuilderDishCount, builderState.size);
    const totalServings = Array.from(builderState.values()).reduce((sum, value) => sum + value, 0);
    ui.animateNumber(menuBuilderServingCount, totalServings);
}

function renderPreviewBoard() {
    const selectedDishes = menuCatalog.filter((dish) => builderState.has(dish.name));
    if (!selectedDishes.length) {
        menuPreviewList.innerHTML = '<div class="restaurant-preview-empty">Start with a preset or tap dish cards to build the menu.</div>';
        return;
    }

    menuPreviewList.innerHTML = selectedDishes.map((dish) => {
        const servings = builderState.get(dish.name) || 0;
        return `
            <article class="restaurant-preview-item" data-preview-dish="${escapeHtml(dish.name)}">
                <div class="restaurant-preview-copy">
                    <strong>${escapeHtml(dish.name)}</strong>
                    <span>${escapeHtml(dish.collection)}</span>
                </div>
                <span class="restaurant-preview-qty">${servings}</span>
                <button class="restaurant-preview-remove" type="button" data-preview-action="remove">Remove</button>
            </article>
        `;
    }).join("");
}

function renderDishCatalog() {
    const filteredDishes = menuCatalog.filter((dish) => activeBuilderFilter === "all" || dish.category === activeBuilderFilter);
    dishCatalog.innerHTML = filteredDishes.map((dish) => {
        const servings = builderState.get(dish.name) || 0;
        const isActive = servings > 0;
        return `
            <article class="restaurant-dish-card ${isActive ? "is-active" : ""}" data-dish-name="${escapeHtml(dish.name)}" style="--dish-accent:${dish.accent}; --dish-glow:${dish.glow};">
                <div class="restaurant-dish-head">
                    <span class="restaurant-dish-tag">${escapeHtml(dish.collection)}</span>
                    <span class="restaurant-dish-default">${isActive ? `${servings} covers` : `+${dish.defaultServings} start`}</span>
                </div>
                <div class="restaurant-dish-copy">
                    <h4>${escapeHtml(dish.name)}</h4>
                    <p>${escapeHtml(dish.blurb)}</p>
                </div>
                <div class="restaurant-dish-actions">
                    <button class="restaurant-step-button" type="button" data-builder-action="decrease" ${isActive ? "" : "disabled"}>-</button>
                    <strong class="restaurant-step-value">${servings}</strong>
                    <button class="restaurant-step-button" type="button" data-builder-action="increase">+</button>
                    <button class="restaurant-dish-toggle ${isActive ? "is-secondary" : ""}" type="button" data-builder-action="toggle">${isActive ? "Remove" : "Add dish"}</button>
                </div>
            </article>
        `;
    }).join("");
}

function renderMenuStudio() {
    renderBuilderStats();
    renderPreviewBoard();
    renderDishCatalog();
}

function syncMenuTextFromBuilder() {
    syncingMenuText = true;
    menuText.value = serializeBuilderState();
    syncingMenuText = false;
    renderMenuStudio();
}

function hydrateBuilderFromText(text) {
    builderState = parseBuilderStateFromText(text);
    renderMenuStudio();
}

function updateDishServings(dishName, nextServings) {
    if (!catalogByName.has(dishName)) {
        return;
    }

    if (nextServings <= 0) {
        builderState.delete(dishName);
    } else {
        builderState.set(dishName, nextServings);
    }
    syncMenuTextFromBuilder();
}

function adjustDishServings(dishName, direction) {
    const dish = catalogByName.get(dishName);
    if (!dish) {
        return;
    }

    const current = builderState.get(dishName) || 0;
    if (direction === "toggle") {
        updateDishServings(dishName, current > 0 ? 0 : dish.defaultServings);
        return;
    }

    const delta = direction === "increase" ? dish.step : -dish.step;
    const baseline = current > 0 ? current : dish.defaultServings;
    updateDishServings(dishName, Math.max(baseline + delta, 0));
}

function setBuilderFilter(filterName) {
    activeBuilderFilter = filterName;
    filterButtons.forEach((button) => {
        button.classList.toggle("is-active", button.dataset.builderFilter === filterName);
    });
    renderDishCatalog();
}

function getRunHistory() {
    try {
        return JSON.parse(localStorage.getItem(historyKey) || "[]");
    } catch {
        return [];
    }
}

function saveRunHistory(entry) {
    const history = getRunHistory();
    history.unshift(entry);
    localStorage.setItem(historyKey, JSON.stringify(history.slice(0, 5)));
    renderHistory();
}

function renderHistory() {
    const history = getRunHistory();
    if (!history.length) {
        historyList.innerHTML = '<div class="history-empty">No runs stored yet.</div>';
        return;
    }

    historyList.innerHTML = history.map((entry, index) => `
        <button class="restaurant-history-item" type="button" data-history-index="${index}">
            <strong>${escapeHtml(entry.title)}</strong>
            <span>${escapeHtml(entry.subtitle)}</span>
        </button>
    `).join("");

    historyList.querySelectorAll("[data-history-index]").forEach((button) => {
        button.addEventListener("click", () => {
            const selected = history[Number(button.dataset.historyIndex)];
            if (!selected) {
                return;
            }
            menuText.value = selected.menuText;
            planningDays.value = String(selected.planningDays);
            planningDaysValue.textContent = `${selected.planningDays} days`;
            hydrateBuilderFromText(menuText.value);
            setActiveTab("cart");
        });
    });
}

async function loadUsers() {
    const response = await fetch(usersEndpoint);
    const users = response.ok ? await response.json() : [];
    if (!users.length) {
        userSelect.innerHTML = '<option value="1">No users loaded</option>';
        userSelect.disabled = true;
        return;
    }

    userSelect.disabled = false;
    userSelect.innerHTML = users
        .map((user) => `<option value="${user.user_id}">${user.user_id} - ${escapeHtml(user.name)} (${escapeHtml(user.city)})</option>`)
        .join("");
}

async function loadStatus() {
    const response = await fetch(statusEndpoint);
    const status = response.ok ? await response.json() : {
        connected: false,
        schema_ready: false,
        database_name: "unknown",
        users: 0,
        products: 0,
        orders: 0,
        recent_orders_30d: 0,
        message: "Unable to load restaurant planner data.",
    };

    dbConnectionValue.textContent = status.connected ? (status.schema_ready ? "Connected to PostgreSQL" : "Schema not ready") : "Connection failed";
    dbMessageValue.textContent = status.message || `Live database: ${status.database_name}`;
    ui.setStatusChip(dbStatusChip, status.connected ? (status.schema_ready ? "Ready" : "Schema") : "Offline", status.connected ? (status.schema_ready ? "status-success" : "status-warn") : "status-error");
    renderCallout(status);
    ui.animateNumber(dbUsersValue, status.users);
    ui.animateNumber(dbProductsValue, status.products);
    ui.animateNumber(dbOrdersValue, status.orders);
    ui.animateNumber(dbRecentValue, status.recent_orders_30d);
    await loadUsers();
}

function selectSample(button) {
    sampleButtons.forEach((item) => item.classList.toggle("is-selected", item === button));
    menuText.value = sampleMenus[button.dataset.sample] || "";
    hydrateBuilderFromText(menuText.value);
    setActiveTab("cart");
}

function updateFileLabel(file) {
    fileNameValue.textContent = file ? `${file.name} selected` : "Drop a PDF or TXT menu here, or click to browse";
}

function clearPlanner() {
    menuText.value = "";
    menuFile.value = "";
    updateFileLabel(null);
    restaurantSummary.textContent = "No restaurant plan yet.";
    restaurantPayload.textContent = "Awaiting planner response.";
    renderRows([]);
    renderSnippets([]);
    renderPriorityCards([]);
    renderDishes([]);
    ui.animateNumber(dishCountValue, 0);
    ui.animateNumber(itemCountValue, 0);
    ui.animateNumber(quantityValue, 0);
    topShortageValue.textContent = "-";
    setBuilderFilter("all");
    hydrateBuilderFromText("");
    resetFlow();
    ui.setStatusChip(planningStatusChip, "Idle");
    setActiveTab("cart");
}

async function generatePlan(event) {
    event.preventDefault();
    ui.setStatusChip(planningStatusChip, "Running", "status-warn");
    restaurantSummary.textContent = "Generating restaurant recommendation...";
    restaurantPayload.textContent = "Waiting for planner response...";
    setActiveTab("cart");
    setFlow(0, -1);

    let response;
    try {
        setFlow(1, 0);
        if (menuFile.files.length) {
            const formData = new FormData();
            formData.append("user_id", userSelect.value);
            formData.append("planning_days", planningDays.value);
            formData.append("include_summary", includeSummary.checked ? "true" : "false");
            formData.append("menu_text", menuText.value);
            formData.append("menu_file", menuFile.files[0]);
            response = await fetch(uploadEndpoint, {
                method: "POST",
                body: formData,
            });
        } else {
            response = await fetch(planEndpoint, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    user_id: Number(userSelect.value || 1),
                    planning_days: Number(planningDays.value),
                    menu_text: menuText.value,
                    include_summary: includeSummary.checked,
                }),
            });
        }

        setFlow(3, 2);
        const data = await response.json();
        restaurantPayload.textContent = JSON.stringify(data, null, 2);

        if (!response.ok) {
            throw new Error(data.detail || "Restaurant planning failed.");
        }

        restaurantSummary.textContent = data.backbone_summary || "No summary generated.";
        renderRows(data.rows || []);
        renderSnippets(data.retrieval_snippets || []);
        renderPriorityCards(data.rows || []);
        renderDishes(data.extracted_menu || []);
        ui.animateNumber(dishCountValue, data.totals.dishes_detected || 0);
        ui.animateNumber(itemCountValue, data.totals.ingredients_to_order || 0);
        ui.animateNumber(quantityValue, data.totals.total_recommended_quantity || 0, (value) => value.toLocaleString());
        setFlow(4, 4);
        ui.setStatusChip(planningStatusChip, "Ready", "status-success");
        setActiveTab((data.rows || []).length ? "cart" : "summary");

        saveRunHistory({
            title: `${data.totals.ingredients_to_order || 0} ingredients to order`,
            subtitle: `User ${data.user_id} | ${planningDays.value} days | ${new Date().toLocaleTimeString()}`,
            planningDays: Number(planningDays.value),
            menuText: menuText.value,
        });
        await restaurantLogViewer.load();
    } catch (error) {
        restaurantSummary.textContent = error.message || "Restaurant planning failed.";
        renderRows([]);
        renderSnippets([]);
        renderPriorityCards([]);
        renderDishes([]);
        ui.setStatusChip(planningStatusChip, "Failed", "status-error");
        setFlow(1, 0);
        setActiveTab("payload");
        await restaurantLogViewer.load();
    }
}

sampleButtons.forEach((button) => {
    button.addEventListener("click", () => selectSample(button));
});

filterButtons.forEach((button) => {
    button.addEventListener("click", () => setBuilderFilter(button.dataset.builderFilter || "all"));
});

planningDays.addEventListener("input", () => {
    planningDaysValue.textContent = `${planningDays.value} days`;
});

menuText.addEventListener("input", () => {
    if (syncingMenuText) {
        return;
    }
    hydrateBuilderFromText(menuText.value);
});

menuFile.addEventListener("change", () => updateFileLabel(menuFile.files[0]));
clearComposer.addEventListener("click", clearPlanner);
planForm.addEventListener("submit", generatePlan);
copyPayloadButton.addEventListener("click", () => ui.copyText(restaurantPayload.textContent, {
    button: copyPayloadButton,
    successText: "Copied",
    resetText: "Copy JSON",
}));

dishCatalog.addEventListener("click", (event) => {
    const actionButton = event.target.closest("[data-builder-action]");
    const card = event.target.closest("[data-dish-name]");
    if (!card) {
        return;
    }

    const dishName = card.dataset.dishName;
    if (!dishName) {
        return;
    }

    if (actionButton) {
        adjustDishServings(dishName, actionButton.dataset.builderAction || "toggle");
        return;
    }

    adjustDishServings(dishName, "toggle");
});

menuPreviewList.addEventListener("click", (event) => {
    const actionButton = event.target.closest("[data-preview-action]");
    const row = event.target.closest("[data-preview-dish]");
    if (!actionButton || !row) {
        return;
    }

    const dishName = row.dataset.previewDish;
    if (!dishName) {
        return;
    }

    if (actionButton.dataset.previewAction === "remove") {
        updateDishServings(dishName, 0);
    }
});

["dragenter", "dragover"].forEach((eventName) => {
    dropzone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropzone.classList.add("is-dragover");
    });
});

["dragleave", "drop"].forEach((eventName) => {
    dropzone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropzone.classList.remove("is-dragover");
    });
});

dropzone.addEventListener("drop", (event) => {
    const file = event.dataTransfer?.files?.[0];
    if (!file) {
        return;
    }

    const transfer = new DataTransfer();
    transfer.items.add(file);
    menuFile.files = transfer.files;
    updateFileLabel(file);
});

renderHistory();
loadStatus();
resetFlow();
setBuilderFilter("all");
hydrateBuilderFromText(menuText.value);
restaurantLogViewer.load();

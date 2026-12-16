const form = document.querySelector("#production-form");
const submitButton = form.querySelector("button[type=submit]");
const errorMessage = document.querySelector("#production-error");
const statusMessage = document.querySelector("#production-status");
const history = document.querySelector("#production-history");
const progressBar = document.querySelector("#production-progress");
const countFormat = new Intl.NumberFormat("en-US");
let records = [];

function showMessage(element, message = "") {
    element.textContent = message;
    element.hidden = !message;
}

function showHistoryMessage(message) {
    history.replaceChildren();
    const cell = history.insertRow().insertCell();
    cell.colSpan = 7;
    cell.textContent = message;
}

function renderReport() {
    const latest = records[0];
    const achievement = latest?.achievement ?? 0;
    document.querySelector("#summary-product").textContent = latest?.productName ?? "No product yet";
    document.querySelector("#summary-total").textContent = countFormat.format(latest?.total ?? 0);
    document.querySelector("#summary-defective").textContent = countFormat.format(latest?.defective ?? 0);
    document.querySelector("#summary-good").textContent = countFormat.format(latest?.good ?? 0);
    document.querySelector("#summary-achievement").textContent = `${achievement.toFixed(2)}%`;
    progressBar.style.width = `${achievement}%`;
    progressBar.parentElement.setAttribute("aria-valuenow", String(achievement));

    if (!records.length) {
        showHistoryMessage("No production records available yet.");
        return;
    }

    const rows = document.createDocumentFragment();
    records.forEach((record, index) => {
        const row = document.createElement("tr");
        const cells = [index + 1, record.productionDate, record.productName,
            countFormat.format(record.total), countFormat.format(record.defective),
            countFormat.format(record.good), record.remarks || "–"];
        for (const value of cells) row.insertCell().textContent = value;
        rows.append(row);
    });
    history.replaceChildren(rows);
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (submitButton.disabled) return;

    const fields = form.elements;
    const record = {
        productionDate: fields.productionDate.value,
        productName: fields.productName.value,
        total: fields.totalProduced.valueAsNumber,
        defective: fields.defective.valueAsNumber,
        remarks: fields.remarks.value,
    };

    showMessage(errorMessage);
    showMessage(statusMessage, "Saving production record…");
    submitButton.disabled = true;

    try {
        const response = await fetch(form.action, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(record),
        });
        const data = await response.json().catch(() => null);
        if (!response.ok || !data) {
            showMessage(errorMessage, data?.error || "Could not save the production record. Please try again.");
            showMessage(statusMessage);
            return;
        }

        records.unshift(data);
        renderReport();
        form.reset();
        showMessage(statusMessage, "Production record saved.");
    } catch {
        showMessage(errorMessage, "Could not confirm the save. Refresh and check the history before trying again.");
        showMessage(statusMessage);
    } finally {
        submitButton.disabled = false;
    }
});

async function loadReport() {
    try {
        const response = await fetch(form.action);
        if (!response.ok) throw new Error("Load failed");

        records = await response.json();
        renderReport();
        submitButton.disabled = false;
    } catch {
        showMessage(errorMessage, "Could not load production history. Refresh the page before saving a record.");
        showHistoryMessage("Production history is unavailable.");
    }
}

loadReport();

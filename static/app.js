const form = document.getElementById("expense-form");
const monthInput = document.getElementById("month");
const errorBox = document.getElementById("error");
const money = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });

// Today's date in the browser's own time zone, as YYYY-MM-DD.
function today() {
  const now = new Date();
  return new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
}

// textContent (not innerHTML) keeps typed text from running as HTML.
function element(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

function fillSummary(id, totals) {
  document.getElementById(id).replaceChildren(
    ...Object.entries(totals).map(([name, amount]) => {
      const item = element("li", "");
      item.append(element("span", name), element("strong", money.format(amount)));
      return item;
    })
  );
}

async function api(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error || `Request failed (${response.status})`);
  }
  return response.status === 204 ? null : response.json();
}

async function run(action) {
  errorBox.textContent = "";
  try {
    await action();
  } catch (error) {
    errorBox.textContent = error.message;
  }
}

async function load() {
  const data = await api(`/api/expenses?month=${encodeURIComponent(monthInput.value)}`);

  document.getElementById("rows").replaceChildren(
    ...data.expenses.map((expense) => {
      const row = document.createElement("tr");
      const button = element("button", "Delete", "plain");
      button.addEventListener("click", () =>
        run(async () => {
          if (!confirm(`Delete "${expense.title}"?`)) return;
          await api(`/api/expenses/${expense.id}`, { method: "DELETE" });
          await load();
        })
      );
      const actions = document.createElement("td");
      actions.append(button);
      row.append(
        element("td", expense.date),
        element("td", expense.title),
        element("td", expense.category),
        element("td", money.format(expense.amount), "num"),
        actions
      );
      return row;
    })
  );

  document.getElementById("total").textContent = money.format(data.total);
  document.getElementById("empty").hidden = data.expenses.length > 0;
  fillSummary("by-category", data.by_category);
  fillSummary("by-month", data.by_month);
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    await api("/api/expenses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    form.reset();
    form.elements.date.value = today();
    await load();
  });
});

monthInput.addEventListener("change", () => run(load));
document.getElementById("show-all").addEventListener("click", () => {
  monthInput.value = "";
  run(load);
});

form.elements.date.value = today();
run(load);

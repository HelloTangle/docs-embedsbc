(() => {
  const form = document.getElementById("rtu-budget");
  if (!form) return;

  const results = form.querySelector("dl");
  const status = form.querySelector(".db-status");
  const formatter = new Intl.NumberFormat("en-US", { maximumFractionDigits: 3 });

  function invalid(message) {
    results.hidden = true;
    status.dataset.state = "warning";
    status.textContent = message;
  }

  function update() {
    const fields = form.querySelectorAll("input");
    for (const field of fields) {
      field.setAttribute("aria-invalid", String(!field.validity.valid));
    }
    const bad = form.querySelector("input:invalid");
    if (bad) {
      invalid(bad.labels[0].firstChild.textContent + " — " + bad.validationMessage);
      return;
    }
    const { baud, nodes, registers, extra, timeout, target } =
      Object.fromEntries([...new FormData(form)].map(([key, value]) => [key, Number(value)]));

    // Times are in ms. A function 03 reply carries two bytes per register.
    const character = 11000 / baud;
    const request = 8 * character;
    const wire = request + (5 + 2 * registers) * character;
    const gap = baud <= 19200 ? 3.5 * character : 1.75;
    if (timeout < gap) {
      invalid("The wait before the next request must cover at least one RTU frame gap.");
      return;
    }
    const slot = wire + 2 * gap + extra;
    const normal = nodes * slot;
    const silent = (nodes - 1) * slot + request + timeout;
    const margin = target - silent;
    const values = { wire, gap, slot, normal, silent, margin };

    for (const cell of results.querySelectorAll("[data-value]")) {
      const value = values[cell.dataset.value];
      const text = value !== 0 && Math.abs(value) < 0.001 ? value.toPrecision(3) : formatter.format(value);
      cell.textContent = text + "\u00a0ms";
    }
    results.hidden = false;
    const early = timeout <= gap + extra;
    status.dataset.state = early || normal > target || margin < 0 ? "warning" : "estimate";
    if (early) {
      status.textContent = "The timeout can expire before the first reply bit. Increase the wait or check the response delay.";
    } else if (normal > target) {
      status.textContent = "Even a healthy scan exceeds the target. Review the poll list and per-device delay.";
    } else if (margin < 0) {
      status.textContent = "A healthy scan fits. One silent device pushes the scan over the target.";
    } else {
      status.textContent = "Both schedules fit the target. Flag the missing sample as stale and account for retries separately.";
    }
  }

  form.addEventListener("input", update);
  form.addEventListener("submit", event => event.preventDefault());
  form.addEventListener("reset", () => setTimeout(update, 0));
  form.querySelector("[data-fast]").addEventListener("click", () => {
    form.elements.namedItem("baud").value = 115200;
    update();
  });
  update();
  form.hidden = false;
})();

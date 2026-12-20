(() => {
  const form = document.getElementById("pcie-link");
  if (!form) return;
  const { generation, lanes, up, down } = form.elements;
  const values = form.querySelector("dl");
  const status = form.querySelector(".db-status");
  const rates = [0, 2.5, 5, 8, 16, 32];

  function calculate() {
    const gen = Number(generation.value);
    const efficiency = gen < 3 ? 8 / 10 : 128 / 130;
    const limit = rates[gen] * 1000 * Number(lanes.value) * efficiency / 8;
    for (const field of [up, down]) {
      field.setAttribute("aria-invalid", String(!field.validity.valid));
    }
    values.hidden = !up.validity.valid || !down.validity.valid;
    if (values.hidden) {
      status.dataset.state = "warning";
      status.textContent = "Enter a nonnegative rate in both fields. Use zero for an idle direction.";
      return;
    }
    values.querySelector('[data-value="limit"]').textContent = limit.toLocaleString("en-US", {
      maximumFractionDigits: 2
    }) + " MB/s";
    const blocked = [];
    for (const field of [up, down]) {
      const rate = field.valueAsNumber;
      const percent = rate / limit * 100;
      const share = percent > 99.9 && percent < 100 ? ">99.9%" : percent.toFixed(1) + "%";
      values.querySelector('[data-value="' + field.name + '"]').textContent = share;
      if (rate >= limit) blocked.push(field === up ? "to host" : "from host");
    }
    status.dataset.state = blocked.length ? "warning" : "estimate";
    status.textContent = blocked.length
      ? "Payload " + blocked.join(" and ") + " reaches or exceeds the ceiling. Reduce the rate or use a wider or faster link."
      : "Both directions are below the encoding ceiling. Measure sustained payload with protocol overhead and competing traffic.";
  }

  for (const button of form.querySelectorAll("[data-example]")) {
    button.addEventListener("click", () => {
      const capture = button.dataset.example === "capture";
      generation.value = capture ? "3" : "2";
      lanes.value = "1";
      up.value = capture ? "1440" : "0";
      down.value = capture ? "0" : "373.248";
      calculate();
    });
  }
  form.addEventListener("input", calculate);
  form.addEventListener("submit", event => event.preventDefault());
  calculate();
  form.hidden = false;
})();

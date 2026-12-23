(() => {
  const form = document.getElementById("power-thermal");
  if (!form) return;
  const { idle, active, duty, battery, efficiency, ambient, rtheta, tmax } = form.elements;
  const numericFields = [idle, active, duty, battery, efficiency, ambient, rtheta, tmax];
  const values = form.querySelector("dl");
  const status = form.querySelector(".db-status");

  function fmt(val, digits = 1) {
    return val.toLocaleString("en-US", { maximumFractionDigits: digits });
  }

  function calculate() {
    let valid = true;
    for (const field of numericFields) {
      const val = field.valueAsNumber;
      const ok = field.validity.valid && !Number.isNaN(val);
      field.setAttribute("aria-invalid", String(!ok));
      if (!ok) valid = false;
    }
    if (duty.valueAsNumber < 0 || duty.valueAsNumber > 100) {
      duty.setAttribute("aria-invalid", "true");
      valid = false;
    }
    if (efficiency.valueAsNumber <= 0 || efficiency.valueAsNumber > 100) {
      efficiency.setAttribute("aria-invalid", "true");
      valid = false;
    }
    values.hidden = !valid;
    if (!valid) {
      status.dataset.state = "warning";
      status.textContent = "Enter valid power, duty cycle (0–100%), efficiency (1–100%) and thermal parameters.";
      return;
    }

    const pIdle = idle.valueAsNumber;
    const pActive = active.valueAsNumber;
    const d = duty.valueAsNumber / 100;
    const batWh = battery.valueAsNumber;
    const eff = efficiency.valueAsNumber / 100;
    const tAmb = ambient.valueAsNumber;
    const rth = rtheta.valueAsNumber;
    const tLimit = tmax.valueAsNumber;

    const avgBoardW = pIdle * (1 - d) + pActive * d;
    const avgInputW = avgBoardW / eff;
    const runtimeH = batWh > 0 && avgInputW > 0 ? batWh / avgInputW : 0;
    const steadyTemp = tAmb + pActive * rth;
    const thermalMargin = tLimit - steadyTemp;

    values.querySelector('[data-value="avg"]').textContent = fmt(avgInputW, 2) + " W";
    values.querySelector('[data-value="runtime"]').textContent =
      batWh <= 0 ? "Mains / DC" : (runtimeH >= 240 ? fmt(runtimeH / 24, 1) + " days" : fmt(runtimeH, 1) + " h");
    values.querySelector('[data-value="temp"]').textContent = fmt(steadyTemp, 1) + " °C";
    values.querySelector('[data-value="margin"]').textContent =
      (thermalMargin >= 0 ? "+" : "") + fmt(thermalMargin, 1) + " °C";

    if (thermalMargin < 0) {
      status.dataset.state = "warning";
      status.textContent =
        "Sustained active load (" + fmt(pActive, 1) + " W) exceeds the " + fmt(tLimit, 0) +
        " °C limit by " + fmt(-thermalMargin, 1) +
        " °C. Lower thermal resistance, cap clocks or reduce ambient enclosure temperature.";
    } else if (thermalMargin < 10) {
      status.dataset.state = "warning";
      status.textContent =
        "Thermal margin is tight (" + fmt(thermalMargin, 1) +
        " °C). Verify closed-enclosure steady-state temperature and throttling logs before finalizing the heatsink.";
    } else {
      status.dataset.state = "estimate";
      status.textContent =
        "Average input power is " + fmt(avgInputW, 2) + " W with " + fmt(thermalMargin, 1) +
        " °C thermal headroom under sustained load. Confirm regulator efficiency and transient peaks with a power meter.";
    }
  }

  const presets = {
    gateway: {
      idle: "4.5", active: "14.0", duty: "60",
      battery: "0", efficiency: "88",
      ambient: "45", rtheta: "2.8", tmax: "95"
    },
    handheld: {
      idle: "1.8", active: "7.5", duty: "35",
      battery: "37", efficiency: "85",
      ambient: "30", rtheta: "5.0", tmax: "85"
    }
  };

  for (const button of form.querySelectorAll("[data-example]")) {
    button.addEventListener("click", () => {
      const p = presets[button.dataset.example];
      if (!p) return;
      for (const [k, v] of Object.entries(p)) {
        form.elements[k].value = v;
      }
      calculate();
    });
  }

  form.addEventListener("input", calculate);
  form.addEventListener("submit", event => event.preventDefault());
  calculate();
  form.hidden = false;
})();

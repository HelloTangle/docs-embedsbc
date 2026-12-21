(() => {
  const form = document.getElementById("storage-endurance");
  if (!form) return;
  const { capacity, pe, waf, daily, target } = form.elements;
  const fields = [capacity, pe, waf, daily, target];
  const values = form.querySelector("dl");
  const status = form.querySelector(".db-status");

  function fmtNum(val, digits = 1) {
    return val.toLocaleString("en-US", { maximumFractionDigits: digits });
  }

  function calculate() {
    let valid = true;
    for (const field of fields) {
      const ok = field.validity.valid && field.valueAsNumber > 0;
      field.setAttribute("aria-invalid", String(!ok));
      if (!ok) valid = false;
    }
    values.hidden = !valid;
    if (!valid) {
      status.dataset.state = "warning";
      status.textContent = "Enter positive values for capacity, P/E cycles, WAF, daily host writes and target life.";
      return;
    }

    const capGB = capacity.valueAsNumber;
    const cycles = pe.valueAsNumber;
    const wafVal = waf.valueAsNumber;
    const dailyGB = daily.valueAsNumber;
    const targetYears = target.valueAsNumber;

    const rawTBW = (capGB * cycles) / 1000;
    const hostTBW = rawTBW / wafVal;
    const lifeYears = (hostTBW * 1000) / (dailyGB * 365.25);
    const annualWearPct = (100 / lifeYears);

    values.querySelector('[data-value="raw"]').textContent = fmtNum(rawTBW, 1) + " TBW";
    values.querySelector('[data-value="host"]').textContent = fmtNum(hostTBW, 1) + " TB";
    values.querySelector('[data-value="years"]').textContent =
      lifeYears >= 100 ? ">100 years" : fmtNum(lifeYears, 1) + " years";
    values.querySelector('[data-value="wear"]').textContent =
      annualWearPct > 100 ? ">100%/yr" : fmtNum(annualWearPct, 1) + "%/yr";

    if (lifeYears < targetYears) {
      status.dataset.state = "warning";
      status.textContent =
        "Estimated life (" + fmtNum(lifeYears, 1) + " years) falls short of the " +
        fmtNum(targetYears, 1) + "-year target. Increase capacity, use pSLC / higher-TBW media, or reduce small-block write amplification.";
    } else if (lifeYears < targetYears * 1.5) {
      status.dataset.state = "warning";
      status.textContent =
        "Estimated life (" + fmtNum(lifeYears, 1) + " years) clears the target with thin margin. Track real EXT_CSD or SMART wear bands against host writes before locking the SKU.";
    } else {
      status.dataset.state = "estimate";
      status.textContent =
        "Estimated life (" + fmtNum(lifeYears, 1) + " years) leaves comfortable margin against the " +
        fmtNum(targetYears, 1) + "-year target. Validate actual WAF on the shipping filesystem and logging workload.";
    }
  }

  const presets = {
    emmc: { capacity: "32", pe: "3000", waf: "3.0", daily: "10", target: "5" },
    nvme: { capacity: "256", pe: "3000", waf: "1.5", daily: "259.2", target: "5" }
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

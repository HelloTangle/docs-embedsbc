(() => {
  const form = document.getElementById("edge-ai-ram");
  if (!form) return;
  const {
    params, bits, overhead, os, runtime, loader, activations, buffers, usable
  } = form.elements;
  const numericFields = [params, overhead, os, runtime, loader, activations, buffers, usable];
  const values = form.querySelector("dl");
  const status = form.querySelector(".db-status");

  function fmtMiB(val) {
    return val.toLocaleString("en-US", { maximumFractionDigits: 1 }) + " MiB";
  }

  function calculate() {
    let valid = true;
    for (const field of numericFields) {
      const ok = field.validity.valid && field.valueAsNumber >= 0;
      field.setAttribute("aria-invalid", String(!ok));
      if (!ok) valid = false;
    }
    const usableVal = usable.valueAsNumber;
    if (usableVal <= 0 || Number.isNaN(usableVal)) {
      usable.setAttribute("aria-invalid", "true");
      valid = false;
    }
    values.hidden = !valid;
    if (!valid) {
      status.dataset.state = "warning";
      status.textContent = "Enter nonnegative values for all allocations and a positive usable RAM budget.";
      return;
    }

    const rawBytes = params.valueAsNumber * 1e6 * Number(bits.value) / 8;
    const weightsMiB = (rawBytes / 1048576) * (1 + overhead.valueAsNumber / 100);
    const persistentMiB = os.valueAsNumber + runtime.valueAsNumber + weightsMiB;
    const startupPeak = persistentMiB + loader.valueAsNumber;
    const steadyPeak = persistentMiB + activations.valueAsNumber + buffers.valueAsNumber;
    const staggeredPeak = Math.max(startupPeak, steadyPeak);
    const overlappedPeak = persistentMiB + loader.valueAsNumber + activations.valueAsNumber + buffers.valueAsNumber;
    const headroom = usableVal - staggeredPeak;

    const staggeredPct = (staggeredPeak / usableVal) * 100;
    const overlappedPct = (overlappedPeak / usableVal) * 100;

    values.querySelector('[data-value="weights"]').textContent = fmtMiB(weightsMiB);
    values.querySelector('[data-value="staggered"]').textContent =
      fmtMiB(staggeredPeak) + " (" + staggeredPct.toFixed(1) + "%)";
    values.querySelector('[data-value="overlapped"]').textContent =
      fmtMiB(overlappedPeak) + " (" + overlappedPct.toFixed(1) + "%)";
    values.querySelector('[data-value="headroom"]').textContent =
      (headroom >= 0 ? "+" : "") + fmtMiB(headroom);

    if (staggeredPeak > usableVal) {
      status.dataset.state = "warning";
      status.textContent =
        "Even with staggered startup, peak usage exceeds usable RAM by " +
        fmtMiB(staggeredPeak - usableVal) +
        ". Quantize weights further, trim buffers or move to a larger memory SKU.";
    } else if (overlappedPeak > usableVal) {
      status.dataset.state = "warning";
      status.textContent =
        "Overlapping model loading with capture and inference exceeds usable RAM by " +
        fmtMiB(overlappedPeak - usableVal) +
        ". Release the loader workspace before starting streaming and verify with cgroup memory.peak.";
    } else if (staggeredPct >= 85) {
      status.dataset.state = "warning";
      status.textContent =
        "Staggered peak uses " + staggeredPct.toFixed(1) +
        "% of usable RAM, leaving tight headroom for page cache, DMA-BUF fragmentation and live model updates.";
    } else {
      status.dataset.state = "estimate";
      status.textContent =
        "Both staggered (" + fmtMiB(staggeredPeak) + ") and overlapped (" + fmtMiB(overlappedPeak) +
        ") peaks fit inside the usable RAM budget. Verify actual resident set and reserved device heaps on Linux.";
    }
  }

  const presets = {
    vision: {
      params: "50", bits: "8", overhead: "68",
      os: "320", runtime: "180", loader: "240",
      activations: "152", buffers: "48", usable: "1024"
    },
    slm: {
      params: "1500", bits: "4", overhead: "15",
      os: "380", runtime: "260", loader: "420",
      activations: "512", buffers: "64", usable: "3800"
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

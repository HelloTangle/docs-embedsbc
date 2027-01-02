(() => {
  const form = document.getElementById("offline-buffer");
  if (!form) return;
  const { streams, bitrateMbps, metaKBs, outageHours, uplinkMbps, storageGB } = form.elements;
  const numericFields = [streams, bitrateMbps, metaKBs, outageHours, uplinkMbps, storageGB];
  const values = form.querySelector("dl");
  const status = form.querySelector(".db-status");

  function fmt(val, digits = 2) {
    return val.toLocaleString("en-US", { maximumFractionDigits: digits });
  }

  function formatDuration(hours) {
    if (!Number.isFinite(hours)) return "Never drains";
    if (hours < 1) return fmt(hours * 60, 1) + " min";
    if (hours >= 48) return fmt(hours / 24, 1) + " days";
    return fmt(hours, 2) + " h";
  }

  function calculate() {
    let valid = true;
    for (const field of numericFields) {
      const val = field.valueAsNumber;
      const ok = field.validity.valid && !Number.isNaN(val);
      field.setAttribute("aria-invalid", String(!ok));
      if (!ok) valid = false;
    }
    values.hidden = !valid;
    if (!valid) {
      status.dataset.state = "warning";
      status.textContent = "Enter valid stream count, bitrates, outage hours, uplink speed and storage quota.";
      return;
    }

    const nStreams = streams.valueAsNumber;
    const perStreamMbps = bitrateMbps.valueAsNumber;
    const extraKBs = metaKBs.valueAsNumber;
    const hours = outageHours.valueAsNumber;
    const upMbps = uplinkMbps.valueAsNumber;
    const capGB = storageGB.valueAsNumber;

    // Decimal units: 1 MB = 1e6 bytes, 1 GB = 1e9 bytes
    const ingestMBs = (nStreams * perStreamMbps) / 8 + extraKBs / 1000;
    const backlogGB = (ingestMBs * hours * 3600) / 1000;
    const headroomGB = capGB - backlogGB;
    const uplinkMBs = upMbps / 8;
    // Decimal inputs can differ by a rounding error even at equal rates.
    const difference = uplinkMBs - ingestMBs;
    const tolerance = 4 * Number.EPSILON * Math.max(uplinkMBs, ingestMBs);
    const netDrainMBs = Math.abs(difference) <= tolerance ? 0 : difference;
    const drainHours = netDrainMBs > 0 ? (backlogGB * 1000) / (netDrainMBs * 3600) : Infinity;

    values.querySelector('[data-value="ingest"]').textContent = fmt(ingestMBs, 2) + " MB/s";
    values.querySelector('[data-value="backlog"]').textContent = fmt(backlogGB, 2) + " GB";
    values.querySelector('[data-value="headroom"]').textContent =
      (headroomGB >= 0 ? "+" : "") + fmt(headroomGB, 2) + " GB";
    values.querySelector('[data-value="drain"]').textContent = formatDuration(drainHours);

    if (backlogGB > capGB) {
      status.dataset.state = "warning";
      status.textContent =
        "Outage backlog (" + fmt(backlogGB, 2) + " GB) exceeds the " + fmt(capGB, 1) +
        " GB local quota by " + fmt(backlogGB - capGB, 2) +
        " GB. Increase reserved flash, lower recording bitrate, or enforce ring-buffer eviction.";
    } else if (netDrainMBs === 0) {
      status.dataset.state = "warning";
      status.textContent =
        "Upload and live ingest match. The " + fmt(backlogGB, 2) +
        " GB backlog stays constant. Increase upload capacity or reduce incoming data to clear it.";
    } else if (netDrainMBs < 0) {
      status.dataset.state = "warning";
      status.textContent =
        "Upload capacity is below live ingest. The backlog keeps growing after reconnect. " +
        "Increase upload capacity or reduce incoming data to clear it.";
    } else if (drainHours > hours * 2) {
      status.dataset.state = "warning";
      status.textContent =
        "Backlog fits in local storage (" + fmt(headroomGB, 2) + " GB margin), but clearing it takes " +
        formatDuration(drainHours) + " at " + fmt(netDrainMBs, 2) +
        " MB/s net drain. Verify cellular upload stability and retry overhead.";
    } else {
      status.dataset.state = "estimate";
      status.textContent =
        "Local ingest is " + fmt(ingestMBs, 2) + " MB/s (" + fmt(backlogGB, 2) +
        " GB over " + fmt(hours, 1) + " h, leaving " + fmt(headroomGB, 2) +
        " GB margin). At " + fmt(upMbps, 1) + " Mbit/s sustained uplink, backlog clears in " +
        formatDuration(drainHours) + ".";
    }
  }

  const presets = {
    cam5g: {
      streams: "3", bitrateMbps: "8", metaKBs: "50",
      outageHours: "4", uplinkMbps: "40", storageGB: "64"
    },
    iot24h: {
      streams: "1", bitrateMbps: "0.05", metaKBs: "10",
      outageHours: "24", uplinkMbps: "2", storageGB: "4"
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
  form.addEventListener("change", calculate);
  form.addEventListener("submit", event => event.preventDefault());
  calculate();
  form.hidden = false;
})();

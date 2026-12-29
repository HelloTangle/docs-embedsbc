(() => {
  const form = document.getElementById("can-fd-busload");
  if (!form) return;
  const { mode, idType, arbRate, dataRate, payload, fps, stuff } = form.elements;
  const numericFields = [arbRate, dataRate, fps, stuff];
  const values = form.querySelector("dl");
  const status = form.querySelector(".db-status");

  function fmt(val, digits = 1) {
    return val.toLocaleString("en-US", { maximumFractionDigits: digits });
  }

  function syncModeControls() {
    const isClassical = mode.value === "classical";
    const isFdNoBrs = mode.value === "fd-nobrs";
    dataRate.disabled = isClassical || isFdNoBrs;
    if (isClassical || isFdNoBrs) {
      dataRate.value = arbRate.value;
    }
    for (const opt of payload.options) {
      const bytes = Number(opt.value);
      opt.disabled = isClassical && bytes > 8;
    }
    if (isClassical && Number(payload.value) > 8) {
      payload.value = "8";
    }
  }

  function calculate() {
    syncModeControls();
    let valid = true;
    for (const field of numericFields) {
      if (field.disabled) {
        field.setAttribute("aria-invalid", "false");
        continue;
      }
      const val = field.valueAsNumber;
      const ok = field.validity.valid && !Number.isNaN(val);
      field.setAttribute("aria-invalid", String(!ok));
      if (!ok) valid = false;
    }
    if (stuff.valueAsNumber < 0 || stuff.valueAsNumber > 25) {
      stuff.setAttribute("aria-invalid", "true");
      valid = false;
    }
    values.hidden = !valid;
    if (!valid) {
      status.dataset.state = "warning";
      status.textContent = "Enter valid bit rates, frame rate and bit-stuffing overhead (0–25%).";
      return;
    }

    const rArb = arbRate.valueAsNumber * 1000; // kbit/s -> bit/s
    const rData = (mode.value === "fd-brs" ? dataRate.valueAsNumber : arbRate.valueAsNumber) * 1000;
    const bytes = Number(payload.value);
    const rateFps = fps.valueAsNumber;
    const stuffFactor = 1 + stuff.valueAsNumber / 100;
    const isExt = idType.value === "29";

    let frameTimeSec = 0;
    if (mode.value === "classical") {
      // ISO 11898-1 Classical CAN: 47 bits (11-bit ID) or 67 bits (29-bit ID) + payload
      // Stuffing applies from SOF through CRC (excludes 13 bits of CRC del, ACK, EOF, IFS)
      const unstuffedTail = 13;
      const baseTotal = (isExt ? 67 : 47) + bytes * 8;
      const stuffedBits = (baseTotal - unstuffedTail) * stuffFactor + unstuffedTail;
      frameTimeSec = stuffedBits / rArb;
    } else {
      // ISO 11898-1 CAN FD: arbitration + tail at rArb; ESI, DLC, data, CRC at rData
      const arbStuffable = isExt ? 36 : 16; // SOF through res (before BRS rate switch)
      const arbTail = 13; // CRC del, ACK, ACK del, EOF (7), IFS (3)
      const arbBits = arbStuffable * stuffFactor + arbTail;
      // Data phase: ESI(1) + DLC(4) + payload(8*bytes) + stuff count(4) + CRC(17 or 21) + fixed stuff bits(6 or 7)
      const crcAndFixed = bytes <= 16 ? (4 + 17 + 6) : (4 + 21 + 7);
      const dataStuffable = 5 + bytes * 8;
      const dataBits = dataStuffable * stuffFactor + crcAndFixed;
      frameTimeSec = arbBits / rArb + dataBits / rData;
    }

    const frameUs = frameTimeSec * 1e6;
    const busLoadPct = frameTimeSec * rateFps * 100;
    const maxFps = frameTimeSec > 0 ? 1 / frameTimeSec : 0;
    const throughputKBs = (bytes * rateFps) / 1000;

    values.querySelector('[data-value="frametime"]').textContent = fmt(frameUs, 1) + " µs";
    values.querySelector('[data-value="busload"]').textContent = fmt(busLoadPct, 1) + "%";
    values.querySelector('[data-value="throughput"]').textContent = fmt(throughputKBs, 1) + " kB/s";
    values.querySelector('[data-value="maxfps"]').textContent = fmt(maxFps, 0) + " fps";

    if (busLoadPct > 100) {
      status.dataset.state = "warning";
      status.textContent =
        "Traffic exceeds 100% bus capacity (" + fmt(busLoadPct, 1) +
        "%). Raise the data bit rate, pack more bytes per CAN FD frame, or split nodes across a second bus.";
    } else if (busLoadPct > 70) {
      status.dataset.state = "warning";
      status.textContent =
        "Bus load is high (" + fmt(busLoadPct, 1) +
        "%). Low-priority IDs may experience arbitration delays and jitter. Verify worst-case latency with candump and canbusload on the target bus.";
    } else {
      status.dataset.state = "estimate";
      status.textContent =
        "Estimated bus load is " + fmt(busLoadPct, 1) + "% (" + fmt(frameUs, 1) +
        " µs/frame, max " + fmt(maxFps, 0) +
        " fps). Confirm actual transceiver timing, error counters and bus load with canbusload on Linux.";
    }
  }

  const presets = {
    fd2m: {
      mode: "fd-brs", idType: "11", arbRate: "500", dataRate: "2000",
      payload: "64", fps: "500", stuff: "12"
    },
    classic500k: {
      mode: "classical", idType: "11", arbRate: "500", dataRate: "500",
      payload: "8", fps: "2000", stuff: "12"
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

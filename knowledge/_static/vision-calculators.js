(() => {
  const form = document.querySelector("form[data-vision]");
  if (!form) return;

  // Per-stream packet counts. The duty factor is shared by the aggregate link.
  function camera({ width, height, fps, bits, streams, lanes, limit, duty, lineExtra, frameExtra }) {
    const group = bits === 10 || bits === 14 ? 4 : bits === 12 ? 2 : 1;
    if (width % group) {
      return { error: "Use a transmitted width in groups of " + group + " pixels for this RAW packing." };
    }
    const payload = width * height * bits * fps * streams / 1e6;
    const overhead = (lineExtra * height + frameExtra) * 8 * fps * streams / 1e6;
    const average = (payload + overhead) / lanes;
    const required = average * 100 / duty;
    const margin = limit - required;
    return {
      values: { payload, overhead, average, required, frequency: required / 2, margin },
      warning: margin <= 0,
      note: margin < 0 ? "Over the lane limit. Check a lower rate mode or more wired lanes."
        : margin === 0 ? "At the lane limit with no allowance for variation."
        : "Within the assumed lane budget. Check actual link settings and coincident line bursts."
    };
  }

  function buffers({ width, height, format, stride, count, pools, held, fps }) {
    const planar = format === "nv12" || format === "p010";
    if (planar && (width % 2 || height % 2)) {
      return { error: "Use even width and height for this 4:2:0 layout." };
    }
    if (format === "raw10" && width % 4) {
      return { error: "Packed RAW10 needs groups of four pixels per row." };
    }
    const row = width * { nv12: 1, p010: 2, raw10: 1.25, raw16: 2, rgb: 3, xrgb: 4 }[format];
    const pitch = stride || row;
    if (pitch < row) return { error: "Stride must be at least " + row + " bytes per row." };
    if (held > count) return { error: "Held buffers cannot exceed the number in one pool." };
    const rows = planar ? height * 1.5 : height;
    const bytes = pitch * rows;
    const all = count * pools;
    const free = count - held;
    return {
      values: {
        pitch, bytes, frame: bytes / 2 ** 20, total: bytes * all / 2 ** 20,
        padding: (pitch - row) * rows * all / 2 ** 20, duration: free * 1000 / fps
      },
      warning: free === 0,
      note: free === 0 ? "No reusable buffer remains. Capture can stall even with free system RAM."
        : free + " free per pool. The interval assumes no releases and regular arrivals. Check driver reserves."
    };
  }

  function ddr({ bytes, streams, capture, encode, display, copies, mt, bus, efficiency, other }) {
    // All full-frame rates are per stream except the combined display read rate.
    const writes = bytes * streams * (capture + copies) / 1e6;
    const reads = bytes * (streams * (encode + copies) + display) / 1e6;
    const demand = writes + reads + other;
    const peak = mt * bus / 8;
    const available = peak * efficiency / 100;
    const balance = available - demand;
    return {
      values: { writes, reads, demand, peak, available, balance },
      warning: balance <= 0,
      note: balance <= 0 ? "No estimated headroom. Check copies and concurrent work before increasing the rate."
        : "Positive average headroom. Check bursts and compare with measured read and write traffic."
    };
  }

  const calculators = { camera, buffers, ddr };
  const presets = {
    camera: { width: 1920, height: 1080, fps: 60, bits: 10, streams: 2, lanes: 2,
      limit: 1250, duty: 95, lineExtra: 8, frameExtra: 256 },
    buffers: { width: 1920, height: 1080, format: "nv12", stride: "", count: 6, pools: 2, held: 2, fps: 60 },
    ddr: { bytes: 3110400, streams: 2, capture: 60, encode: 60, display: 60, copies: 0,
      mt: 1600, bus: 16, efficiency: 60, other: 995.328 }
  };
  const kind = form.dataset.vision;
  const results = form.querySelector("dl");
  const status = form.querySelector(".db-status");
  const number = new Intl.NumberFormat("en-US", { maximumFractionDigits: 3 });

  function update() {
    const params = {};
    let error = "";
    for (const field of form.querySelectorAll("input, select")) {
      field.setAttribute("aria-invalid", String(!field.validity.valid));
      if (!field.validity.valid && !error) {
        error = field.labels[0].firstChild.textContent + " — " + field.validationMessage;
      }
      params[field.name] = field.name === "format" ? field.value : Number(field.value);
    }
    const result = error ? { error } : calculators[kind](params);
    results.hidden = Boolean(result.error);
    status.dataset.state = result.error || result.warning ? "warning" : "estimate";
    status.textContent = result.error || result.note;
    if (result.error) return;
    for (const cell of results.querySelectorAll("[data-value]")) {
      const value = result.values[cell.dataset.value];
      const formatted = value !== 0 && Math.abs(value) < 0.001 ? value.toPrecision(3) : number.format(value);
      cell.textContent = formatted + "\u00a0" + cell.dataset.unit;
    }
  }

  form.addEventListener("input", update);
  form.addEventListener("submit", event => event.preventDefault());
  form.addEventListener("reset", () => setTimeout(update, 0));
  form.querySelector("[data-preset]").addEventListener("click", () => {
    for (const [key, value] of Object.entries(presets[kind])) {
      form.elements.namedItem(key).value = value;
    }
    update();
  });
  update();
  form.hidden = false;
})();

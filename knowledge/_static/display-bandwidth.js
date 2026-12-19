(() => {
  const form = document.getElementById("display-budget");
  if (!form) return;
  const fields = form.elements;
  const results = form.querySelector("dl");
  const status = form.querySelector(".db-status");

  function warn(message) {
    results.hidden = true;
    status.dataset.state = "warning";
    status.textContent = message;
  }

  function update() {
    for (const field of form.querySelectorAll("input")) {
      if (!field.validity.valid) {
        return warn(field.labels[0].firstChild.textContent + " — " + field.validationMessage);
      }
    }
    const { width, height, ht, vt, hz, bits, bytes, lanes, rate } =
      Object.fromEntries([...new FormData(form)].map(([key, value]) => [key, Number(value)]));
    if (ht < width || vt < height) {
      return warn("Each total must include the active area. Check horizontal and vertical blanking.");
    }
    if (fields.bits.value === "18" && width % 4 !== 0) {
      return warn("Packed RGB666 needs four-pixel groups. Check padding or choose another wire format.");
    }
    const clock = ht * vt * hz;
    const active = width * height * hz;
    const frame = width * height * bytes;
    const lineUs = 1e6 / (vt * hz);
    const sendUs = width * bits / (lanes * rate);
    const spare = lineUs - sendUs;
    if (![clock * bits, frame * hz, sendUs, lineUs].every(Number.isFinite)) {
      return warn("Check the units. The requested timing exceeds the calculation range.");
    }

    const values = {
      clock: [clock / 1e6, "MHz"],
      payload: [active * bits / 1e9, "Gb/s"],
      memory: [frame * hz / 1e6, "MB/s"],
      average: [active * bits / lanes / 1e6, "Mb/s"],
      raster: [clock * bits / lanes / 1e6, "Mb/s"],
      frame: [frame / 2 ** 20, "MiB"],
    };
    for (const cell of results.querySelectorAll("[data-value]")) {
      const [value, unit] = values[cell.dataset.value];
      cell.textContent = value.toLocaleString("en-US", { maximumSignificantDigits: 6 }) + " " + unit;
    }
    results.hidden = false;
    status.dataset.state = spare > 0 ? "estimate" : "warning";
    const timing = "Payload takes " + sendUs.toFixed(2) + " µs of a " + lineUs.toFixed(2) + " µs line. ";
    status.textContent = timing + (spare > 0
      ? spare.toFixed(2) + " µs remains before overhead. Check packet timing and PHY transitions."
      : "No room for overhead. Increase lane capacity or revise the timing.");
  }

  form.addEventListener("input", update);
  form.addEventListener("submit", event => event.preventDefault());
  // The reset event fires before the browser restores the default field values.
  form.addEventListener("reset", () => setTimeout(update, 0));
  form.querySelector("[data-mode=hd]").addEventListener("click", () => {
    fields.width.value = 1280;
    fields.height.value = 720;
    fields.ht.value = 1650;
    fields.vt.value = 750;
    fields.hz.value = 60;
    update();
  });
  update();
  form.hidden = false;
})();

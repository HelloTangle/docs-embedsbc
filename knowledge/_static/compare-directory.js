(() => {
  const panel = document.querySelector("#compare-filter");
  if (!panel) return;

  const input = panel.querySelector("input");
  const clear = panel.querySelector("button");
  const status = panel.querySelector('[role="status"]');
  const normalize = value => value.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  const compact = value => value.toLowerCase().replace(/[^a-z0-9]/g, "");

  const groups = Array.from(document.querySelectorAll("section .toctree-wrapper"), group => {
    const caption = group.querySelector(".caption")?.textContent ?? "";
    const items = Array.from(group.querySelectorAll("li.toctree-l1"), item => {
      const link = item.querySelector("a");
      const slug = (link?.getAttribute("href") ?? "").replace(/\.html$/, "");
      const text = caption + " " + item.textContent + " " + slug;
      return { item, norm: normalize(text), comp: compact(text) };
    });
    return { group, items };
  });
  if (!groups.length || groups.some(({ items }) => !items.length)) return;

  function filter() {
    const tokens = normalize(input.value).split(/\s+/).filter(Boolean);
    let count = 0;
    for (const { group, items } of groups) {
      let matches = 0;
      for (const { item, norm, comp } of items) {
        const ok = tokens.every(tok => norm.includes(tok) || comp.includes(tok));
        item.hidden = !ok;
        if (ok) matches++;
      }
      group.hidden = !matches;
      count += matches;
    }
    clear.disabled = !input.value;
    status.textContent = count
      ? count + (count === 1 ? " comparison" : " comparisons")
      : "No matching comparisons. Try another SoC, vendor or interface keyword.";
  }

  input.addEventListener("input", filter);
  clear.addEventListener("click", () => {
    input.value = "";
    filter();
    input.focus();
  });
  window.addEventListener("pageshow", filter);
  filter();
  panel.hidden = false;
})();

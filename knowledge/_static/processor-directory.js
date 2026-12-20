(() => {
  const panel = document.querySelector("#processor-filter");
  if (!panel) return;

  const input = panel.querySelector("input");
  const clear = panel.querySelector("button");
  const status = panel.querySelector('[role="status"]');
  const normalize = value => value.toLowerCase().replace(/[^a-z0-9]/g, "");
  const groups = Array.from(document.querySelectorAll("#find-a-processor .toctree-wrapper"), group => {
    const vendor = group.querySelector(".caption")?.textContent ?? "";
    const models = Array.from(group.querySelectorAll("li.toctree-l1"), item => {
      const slug = item.querySelector("a").getAttribute("href").replace(/\.html$/, "");
      return { item, keys: [vendor + item.textContent, slug].map(normalize) };
    });
    return { group, models };
  });
  if (!groups.length || groups.some(({ models }) => !models.length)) return;

  function filter() {
    const query = normalize(input.value);
    let count = 0;
    for (const { group, models } of groups) {
      let matches = 0;
      for (const { item, keys } of models) {
        item.hidden = !keys.some(key => key.includes(query));
        if (!item.hidden) matches++;
      }
      group.hidden = !matches;
      count += matches;
    }
    clear.disabled = !input.value;
    status.textContent = count
      ? count + (count === 1 ? " profile" : " profiles")
      : "No matching profiles. Try a shorter model name or clear the filter.";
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

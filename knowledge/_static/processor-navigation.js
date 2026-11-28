for (const navigation of document.querySelectorAll(".bd-docs-nav")) {
  const list = navigation.querySelector(".list-caption");
  const groups = Array.from(list?.querySelectorAll(":scope > li > details") ?? []);
  if (groups.length < 2) continue;

  const button = document.createElement("button");
  button.type = "button";
  button.className = "btn btn-sm soc-sidebar-toggle";

  function updateLabel() {
    const action = groups.every(group => group.open) ? "Collapse all" : "Expand all";
    button.textContent = action;
    button.setAttribute("aria-label", action + " SoC groups");
  }

  button.addEventListener("click", () => {
    const shouldOpen = groups.some(group => !group.open);
    for (const group of groups) group.open = shouldOpen;
    updateLabel();
  });
  for (const group of groups) group.addEventListener("toggle", updateLabel);

  updateLabel();
  list.before(button);
}

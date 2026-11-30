const featuredList = document.getElementById("featured-soc-list");
const featuredControls = document.querySelector(".docs-home-featured-controls");

if (featuredList && featuredControls && featuredList.children.length > 1) {
  const [previous, next] = featuredControls.querySelectorAll("button");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  function updateControls() {
    const end = featuredList.scrollWidth - featuredList.clientWidth;
    featuredControls.hidden = end <= 1;
    previous.setAttribute("aria-disabled", featuredList.scrollLeft <= 1);
    next.setAttribute("aria-disabled", featuredList.scrollLeft >= end - 1);
  }

  featuredControls.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button || button.getAttribute("aria-disabled") === "true") return;

    const [first, second] = featuredList.children;
    const step = second.offsetLeft - first.offsetLeft;
    featuredList.scrollBy({
      left: step * Number(button.dataset.socScroll),
      behavior: reducedMotion.matches ? "instant" : "smooth",
    });
  });
  featuredList.addEventListener("scroll", updateControls, { passive: true });
  new ResizeObserver(updateControls).observe(featuredList);
  updateControls();
}

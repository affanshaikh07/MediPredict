/**
 * Responsive site navigation controller using one semantic <nav> tree.
 * Toggles .is-wide based on actual header row fit and synchronizes popover state.
 */
(function () {
  "use strict";

  const header = document.querySelector(".site-header");
  const inner = document.querySelector(".header-inner");
  const menu = document.getElementById("site-menu");

  if (!header || !inner || !menu) {
    return;
  }

  // Conditional popover polyfill for older browsers lacking native Popover API
  if (!Object.hasOwn(HTMLElement.prototype, "popover")) {
    const script = document.createElement("script");
    script.src = "https://unpkg.com/@oddbird/popover-polyfill@0.4.2/dist/popover.min.js";
    script.defer = true;
    document.head.appendChild(script);
  }

  let lastMeasuredWidth = 0;

  function syncNavLayout() {
    const currentWidth = header.clientWidth;
    const isCurrentlyWide = header.classList.contains("is-wide");

    // Avoid thrashing when already collapsed unless the header grew
    if (!isCurrentlyWide && currentWidth <= lastMeasuredWidth && lastMeasuredWidth !== 0) {
      return;
    }

    const wasOpen = menu.matches(":popover-open");
    header.classList.add("is-measuring");

    // Measure inline state
    menu.removeAttribute("popover");
    header.classList.add("is-wide");

    const fitsInline = inner.scrollWidth <= inner.clientWidth;

    if (!fitsInline) {
      header.classList.remove("is-wide");
      menu.setAttribute("popover", "auto");
      if (wasOpen && typeof menu.showPopover === "function") {
        try {
          menu.showPopover();
        } catch (_err) {
          // Ignore if already open or polyfill still loading
        }
      }
    }

    lastMeasuredWidth = currentWidth;
    requestAnimationFrame(() => {
      header.classList.remove("is-measuring");
    });
  }

  if (typeof ResizeObserver !== "undefined") {
    const observer = new ResizeObserver(() => {
      syncNavLayout();
    });
    observer.observe(header);
    observer.observe(menu);
  } else {
    window.addEventListener("resize", syncNavLayout);
  }

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(syncNavLayout);
  }

  syncNavLayout();
})();

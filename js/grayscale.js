/*!
 * Adapted from the Start Bootstrap - Grayscale Bootstrap Theme (http://startbootstrap.com)
 * Code licensed under the Apache License v2.0.
 * For details, see http://www.apache.org/licenses/LICENSE-2.0.
 */
(function () {
  "use strict";

  const SCROLL_DURATION = 1500;

  // Shrink the fixed navbar once the page has scrolled past the top.
  const fixedNav = document.querySelector(".navbar-fixed-top");

  function collapseNavbar() {
    fixedNav.classList.toggle("top-nav-collapse", window.scrollY > 50);
  }

  if (fixedNav) {
    window.addEventListener("scroll", collapseNavbar);
    collapseNavbar();
  }

  // Open and close the mobile menu.
  document.querySelectorAll(".navbar-toggle").forEach(function (toggle) {
    const menu = document.querySelector(toggle.dataset.target);
    if (!menu) return;

    toggle.addEventListener("click", function () {
      const open = menu.classList.toggle("in");
      toggle.setAttribute("aria-expanded", open);
      menu.setAttribute("aria-expanded", open);
    });

    // Following a link closes the menu. The toggle is only visible on small screens.
    menu.querySelectorAll("ul li a").forEach(function (link) {
      link.addEventListener("click", function () {
        if (toggle.offsetWidth > 0) toggle.click();
      });
    });
  });

  // Light up each timeline stop as it scrolls into view.
  const timeline = document.querySelector(".timeline");

  if (timeline && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        entry.target.classList.toggle("is-reached", entry.isIntersecting);
      });
    }, { rootMargin: "100000px 0px -45% 0px" }); // The tall top margin counts stops already scrolled past.

    timeline.classList.add("is-rolling");
    Array.from(timeline.children).forEach(function (stop) { observer.observe(stop); });
  }

  // Ease to in-page anchors. Links to other pages navigate as usual.
  function easeInOutExpo(t) {
    if (t <= 0) return 0;
    if (t >= 1) return 1;
    return t < 0.5
      ? Math.pow(2, 20 * t - 10) / 2
      : 1 - Math.pow(2, 10 - 20 * t) / 2;
  }

  let scrollFrame;

  function scrollToElement(element) {
    const start = window.scrollY;
    const distance = element.getBoundingClientRect().top;
    const startTime = performance.now();

    cancelAnimationFrame(scrollFrame);

    (function step() {
      const progress = Math.min((performance.now() - startTime) / SCROLL_DURATION, 1);
      window.scrollTo(window.scrollX, start + distance * easeInOutExpo(progress));
      if (progress < 1) scrollFrame = requestAnimationFrame(step);
    })();
  }

  document.querySelectorAll('a.page-scroll[href^="#"]').forEach(function (link) {
    link.addEventListener("click", function (event) {
      const target = document.getElementById(link.getAttribute("href").slice(1));
      if (!target) return;
      event.preventDefault();
      scrollToElement(target);
    });
  });
})();

/**
 * Centralized Drik Ganita Methodology Constant for HoliKabHai.co.in
 * Hydrates [data-methodology="text"] across / and /about/#methodology.
 */
window.holiMethodology = {
  text: "Methodology: Timings calculated using standard Drik Ganita (Purnimanta Panchang) astronomical parameters adjusted for local city sunrise/sunset (IST).",
  anchor: "/about/#methodology"
};

(function hydrateMethodology() {
  function apply() {
    var m = window.holiMethodology;
    if (!m) return;
    document.querySelectorAll("[data-methodology]").forEach(function (el) {
      var key = el.getAttribute("data-methodology");
      if (m[key]) el.textContent = m[key];
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", apply);
  } else {
    apply();
  }
})();

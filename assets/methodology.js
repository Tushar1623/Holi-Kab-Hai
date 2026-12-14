/**
 * Centralized Methodology Constant for HoliKabHai.co.in (mirrors site.config.json)
 * Hydrates [data-methodology="text"] across / and /about/#methodology.
 */
window.holiMethodology = {
  city_muhurat_verified: false,
  text: "Timings are based on Purnimanta Panchang sunset/Bhadra calculations for IST; city-wise figures are under final Drik Ganita verification.",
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

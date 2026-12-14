/**
 * Centralized Author Configuration & E-E-A-T Hydrator for HoliKabHai.co.in
 * Fill in every TODO field below with real, verifiable details.
 */
window.authorConfig = {
  name: "[YOUR FULL NAME]",                 // TODO: fill in
  role: "[YOUR ROLE, e.g. Founder & Researcher, Hindu Panchang & Festival Calendar]", // TODO
  bio: "[2–3 sentence bio: your background and how you research Muhurat timings]",   // TODO
  credentials: ["[credential 1]", "[credential 2]"],  // TODO: list real credentials only
  profileUrl: "/about/",                    // or your personal page
  sameAs: [
    "[LinkedIn URL]",                       // TODO
    "[Twitter/X or other profile URL]"      // TODO
  ],
  email: "[contact email]"                  // TODO, optional
};

(function hydrateAuthor() {
  function apply() {
    var a = window.authorConfig;
    if (!a) return;
    var origin = window.location.origin.replace(/\/+$/, "");
    var absProfile = /^https?:\/\//i.test(a.profileUrl) ? a.profileUrl : origin + a.profileUrl;

    document.querySelectorAll("[data-author]").forEach(function (el) {
      var key = el.getAttribute("data-author");
      if (a[key]) el.textContent = a[key];
    });

    document.querySelectorAll(".author-bio-box").forEach(function (box) {
      box.innerHTML =
        '<strong>About <span class="author-bio-name"></span></strong>' +
        '<div class="author-bio-role" style="font-size:.82rem;color:var(--purple,#6b21a8);font-weight:600;margin:2px 0 6px"></div>' +
        '<p style="margin:0 0 6px">Researches Hindu Panchang and festival calendar timings. <span class="author-bio-text"></span></p>' +
        '<a href="' + a.profileUrl + '">Editorial &amp; Drik Ganita Methodology &rarr;</a>';
      box.querySelector(".author-bio-name").textContent = a.name;
      box.querySelector(".author-bio-role").textContent = a.role;
      box.querySelector(".author-bio-text").textContent = a.bio.indexOf("[") === 0 ? "" : a.bio;
    });

    // Sync Article / BlogPosting / WebPage JSON-LD author to Person from config
    document.querySelectorAll('script[type="application/ld+json"]').forEach(function (s) {
      if (!s.textContent.trim()) return;
      try {
        var obj = JSON.parse(s.textContent);
        if (obj && (obj["@type"] === "Article" || obj["@type"] === "BlogPosting" || obj["@type"] === "WebPage")) {
          obj.author = {
            "@type": "Person",
            "name": a.name,
            "jobTitle": a.role,
            "url": absProfile,
            "sameAs": a.sameAs
          };
          if (obj.publisher) {
            obj.publisher = {
              "@type": "Organization",
              "name": "HoliKabHai",
              "url": origin + "/"
            };
          }
          s.textContent = JSON.stringify(obj);
        }
      } catch (e) {}
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", apply);
  } else {
    apply();
  }
})();

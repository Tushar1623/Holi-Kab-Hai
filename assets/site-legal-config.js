/**
 * Centralized Legal & Entity Configuration for HoliKabHai.co.in
 * Hydrates all [data-legal="..."] elements and JSON-LD schemas across all pages.
 */
window.siteLegalConfig = {
  brandName: "HoliKabHai.co.in",
  siteUrl: "https://holikabhai.co.in",
  entityType: "Individual", // or "Sole Proprietorship" / "Private Limited"
  operatorLegalName: "Tushar Shaw", // Replace with registered entity name if applicable
  postalAddress: "REPLACE_WITH_FULL_STREET_AND_PINCODE, Kolkata, West Bengal, India",
  jurisdictionCityState: "Kolkata, West Bengal, India",
  contactEmail: "contact@holikabhai.co.in", // Replace with your active inbox
  grievanceOfficerName: "Tushar Shaw", // Or designated Grievance Officer
  grievanceOfficerDesignation: "Grievance Officer & Site Administrator",
  grievanceOfficerEmail: "grievance@holikabhai.co.in", // Can match contactEmail
  grievanceRedressalSla: "Within 7 working days of receipt (and no later than 30 days under DPDP Act rules)",
  supportResponseSla: "Within 48–72 business hours",
  effectiveDate: "2026-01-01",
  effectiveDateFormatted: "January 1, 2026",
  lastUpdatedDate: "2026-12-12",
  lastUpdatedFormatted: "December 12, 2026",
  adsensePublisherId: "ca-pub-3330152306250508",
  analyticsId: "GT-55XB934X"
};

(function hydrateLegalDom() {
  function isUnfilled(val) {
    return !val || typeof val !== "string" || /^\[.*\]$/.test(val.trim()) || val.indexOf("REPLACE_WITH_") === 0;
  }

  function applyConfig() {
    var cfg = window.siteLegalConfig;
    if (!cfg) return;
    var origin = (cfg.siteUrl || window.location.origin).replace(/\/+$/, "");

    // 1. Hydrate all [data-legal="key"] text nodes
    document.querySelectorAll("[data-legal]").forEach(function (el) {
      var key = el.getAttribute("data-legal");
      if (!isUnfilled(cfg[key])) {
        el.textContent = cfg[key];
      }
    });

    // 2. Hydrate mailto links [data-legal-mailto] and [data-legal-email]
    document.querySelectorAll("[data-legal-mailto], [data-legal-email]").forEach(function (el) {
      var key = el.getAttribute("data-legal-mailto") || el.getAttribute("data-legal-email");
      var email = cfg[key];
      if (!isUnfilled(email)) {
        if (el.tagName === "A") {
          el.setAttribute("href", "mailto:" + email);
        }
        el.textContent = email;
      }
    });

    // 3. Hydrate dynamic copyright year
    var currentYear = String(new Date().getFullYear());
    document.querySelectorAll("[data-legal-year]").forEach(function (el) {
      el.textContent = currentYear;
    });

    // 4. Inject connected Organization / Person JSON-LD
    var orgScript = document.getElementById("schema-organization");
    if (orgScript && !isUnfilled(cfg.operatorLegalName)) {
      var orgSchema = {
        "@context": "https://schema.org",
        "@type": cfg.entityType === "Individual" ? "Person" : "Organization",
        "@id": origin + "/#organization",
        "name": cfg.operatorLegalName,
        "alternateName": cfg.brandName,
        "url": origin + "/",
        "email": cfg.contactEmail,
        "address": {
          "@type": "PostalAddress",
          "streetAddress": cfg.postalAddress,
          "addressLocality": "Kolkata",
          "addressRegion": "West Bengal",
          "addressCountry": "IN"
        },
        "contactPoint": [
          {
            "@type": "ContactPoint",
            "contactType": "customer support",
            "email": cfg.contactEmail,
            "availableLanguage": ["English", "Hindi", "Bengali", "Marathi", "Gujarati"]
          },
          {
            "@type": "ContactPoint",
            "contactType": "Grievance Officer (DPDP Act 2023)",
            "name": cfg.grievanceOfficerName,
            "email": cfg.grievanceOfficerEmail
          }
        ]
      };
      orgScript.textContent = JSON.stringify(orgSchema);
    }

    var aboutScript = document.getElementById("schema-about");
    if (aboutScript) {
      aboutScript.textContent = JSON.stringify({
        "@context": "https://schema.org",
        "@type": "AboutPage",
        "@id": origin + "/about/#webpage",
        "url": origin + "/about/",
        "name": "About " + cfg.brandName,
        "inLanguage": "en-IN",
        "isPartOf": { "@id": origin + "/#website" },
        "mainEntity": { "@id": origin + "/#organization" },
        "publisher": { "@id": origin + "/#organization" }
      });
    }

    var contactScript = document.getElementById("schema-contact");
    if (contactScript) {
      contactScript.textContent = JSON.stringify({
        "@context": "https://schema.org",
        "@type": "ContactPage",
        "@id": origin + "/contact/#webpage",
        "url": origin + "/contact/",
        "name": "Contact " + cfg.brandName,
        "inLanguage": "en-IN",
        "isPartOf": { "@id": origin + "/#website" },
        "mainEntity": { "@id": origin + "/#organization" },
        "publisher": { "@id": origin + "/#organization" }
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", applyConfig);
  } else {
    applyConfig();
  }
})();

window.siteLegalConfig = {
  operatorLegalName: "[YOUR LEGAL ENTITY OR FULL NAME]",
  brandName: "[YOUR SITE/BRAND NAME]",
  siteUrl: "[YOUR FULL URL]",
  contactEmail: "[YOUR CONTACT EMAIL]",
  grievanceOfficerName: "[NAME]",
  grievanceOfficerEmail: "[EMAIL]",
  postalAddress: "[FULL POSTAL ADDRESS]",
  jurisdictionCityState: "[CITY, STATE, INDIA]",
  effectiveDate: "[YYYY-MM-DD]",
  lastUpdatedDate: "[YYYY-MM-DD]"
};

(function applySiteLegalConfig() {
  var cfg = window.siteLegalConfig || {};
  var baseUrl = (cfg.siteUrl && cfg.siteUrl.indexOf("[") !== 0)
    ? cfg.siteUrl.replace(/\/+$/, "")
    : window.location.origin;
  var currentYear = String(new Date().getFullYear());

  document.querySelectorAll("[data-legal-year]").forEach(function (el) {
    el.textContent = currentYear;
  });

  document.querySelectorAll("[data-legal]").forEach(function (el) {
    var key = el.getAttribute("data-legal");
    if (cfg[key]) {
      el.textContent = cfg[key];
    }
  });
  document.querySelectorAll("[data-legal-email]").forEach(function (el) {
    var key = el.getAttribute("data-legal-email");
    var email = cfg[key] || "";
    if (email) {
      el.textContent = email;
      if (el.tagName === "A") {
        el.setAttribute("href", "mailto:" + email);
      }
    }
  });
  document.querySelectorAll("[data-legal-url]").forEach(function (el) {
    var key = el.getAttribute("data-legal-url");
    var url = cfg[key] || "";
    if (url && el.tagName === "A") {
      el.setAttribute("href", url);
      if (!el.textContent.trim()) {
        el.textContent = url;
      }
    }
  });

  var orgSchema = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "@id": baseUrl + "/#organization",
    "name": cfg.brandName,
    "legalName": cfg.operatorLegalName,
    "url": baseUrl + "/",
    "email": cfg.contactEmail,
    "address": {
      "@type": "PostalAddress",
      "streetAddress": cfg.postalAddress,
      "addressCountry": "IN"
    },
    "contactPoint": [
      {
        "@type": "ContactPoint",
        "contactType": "customer support",
        "email": cfg.contactEmail,
        "url": baseUrl + "/contact/"
      },
      {
        "@type": "ContactPoint",
        "contactType": "grievance officer",
        "name": cfg.grievanceOfficerName,
        "email": cfg.grievanceOfficerEmail,
        "url": baseUrl + "/privacy-policy/"
      }
    ]
  };

  var orgEl = document.getElementById("schema-organization");
  if (orgEl) {
    orgEl.textContent = JSON.stringify(orgSchema);
  }

  var aboutEl = document.getElementById("schema-about");
  if (aboutEl) {
    aboutEl.textContent = JSON.stringify({
      "@context": "https://schema.org",
      "@type": "AboutPage",
      "@id": baseUrl + "/about/#webpage",
      "url": baseUrl + "/about/",
      "name": "About " + cfg.brandName,
      "inLanguage": "en-IN",
      "isPartOf": { "@id": baseUrl + "/#website" },
      "mainEntity": { "@id": baseUrl + "/#organization" },
      "publisher": { "@id": baseUrl + "/#organization" }
    });
  }

  var contactEl = document.getElementById("schema-contact");
  if (contactEl) {
    contactEl.textContent = JSON.stringify({
      "@context": "https://schema.org",
      "@type": "ContactPage",
      "@id": baseUrl + "/contact/#webpage",
      "url": baseUrl + "/contact/",
      "name": "Contact " + cfg.brandName,
      "inLanguage": "en-IN",
      "isPartOf": { "@id": baseUrl + "/#website" },
      "mainEntity": { "@id": baseUrl + "/#organization" },
      "publisher": { "@id": baseUrl + "/#organization" }
    });
  }
})();

/* GENERATED from data/holi-calendar.json — DO NOT EDIT DIRECTLY.
 * Edit data/holi-calendar.json then run: python scripts/sync_holi_calendar.py
 */
(function () {
  "use strict";

  var years = [
  {
    "year": 2026,
    "holikaDahan": "2026-03-03",
    "rangwaliHoli": "2026-03-04",
    "status": "confirmed",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2027,
    "holikaDahan": "2027-03-21",
    "rangwaliHoli": "2027-03-22",
    "status": "confirmed",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2028,
    "holikaDahan": "2028-03-10",
    "rangwaliHoli": "2028-03-11",
    "status": "confirmed",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2029,
    "holikaDahan": "2029-02-28",
    "rangwaliHoli": "2029-03-01",
    "status": "confirmed",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2030,
    "holikaDahan": "2030-03-19",
    "rangwaliHoli": "2030-03-20",
    "status": "confirmed",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2031,
    "holikaDahan": "2031-03-08",
    "rangwaliHoli": "2031-03-09",
    "status": "confirmed",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2032,
    "holikaDahan": "2032-02-25",
    "rangwaliHoli": "2032-02-26",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2033,
    "holikaDahan": "2033-03-15",
    "rangwaliHoli": "2033-03-16",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2034,
    "holikaDahan": "2034-03-05",
    "rangwaliHoli": "2034-03-06",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2035,
    "holikaDahan": "2035-03-23",
    "rangwaliHoli": "2035-03-24",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2036,
    "holikaDahan": "2036-03-11",
    "rangwaliHoli": "2036-03-12",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2037,
    "holikaDahan": "2037-03-01",
    "rangwaliHoli": "2037-03-02",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2038,
    "holikaDahan": "2038-02-19",
    "rangwaliHoli": "2038-02-20",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2039,
    "holikaDahan": "2039-03-10",
    "rangwaliHoli": "2039-03-11",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2040,
    "holikaDahan": "2040-02-29",
    "rangwaliHoli": "2040-03-01",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2041,
    "holikaDahan": "2041-03-18",
    "rangwaliHoli": "2041-03-19",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2042,
    "holikaDahan": "2042-03-08",
    "rangwaliHoli": "2042-03-09",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2043,
    "holikaDahan": "2043-02-26",
    "rangwaliHoli": "2043-02-27",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2044,
    "holikaDahan": "2044-03-15",
    "rangwaliHoli": "2044-03-16",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2045,
    "holikaDahan": "2045-03-05",
    "rangwaliHoli": "2045-03-06",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  },
  {
    "year": 2046,
    "holikaDahan": "2046-03-24",
    "rangwaliHoli": "2046-03-25",
    "status": "projected",
    "source": "drikpanchang-new-delhi"
  }
];

  function parseISO(iso) {
    var p = String(iso).split("-");
    return new Date(Date.UTC(parseInt(p[0], 10), parseInt(p[1], 10) - 1, parseInt(p[2], 10)));
  }

  function fmt(iso, opts) {
    opts = opts || {};
    var d = parseISO(iso);
    var locale = opts.locale || "en-IN";
    var fmtOpts = { timeZone: "Asia/Kolkata" };
    if (opts.weekday) fmtOpts.weekday = opts.weekday;
    if (opts.month) fmtOpts.month = opts.month;
    fmtOpts.day = "numeric";
    if (opts.year) fmtOpts.year = "numeric";
    return new Intl.DateTimeFormat(locale, fmtOpts).format(d);
  }

  function weekday(iso, style, locale) {
    var d = parseISO(iso);
    return new Intl.DateTimeFormat(locale || "en-IN", {
      timeZone: "Asia/Kolkata",
      weekday: style || "long"
    }).format(d);
  }

  function targetTimestamp(year) {
    var entry = years.find(function (r) { return r.year === year; });
    if (!entry) return null;
    return entry.rangwaliHoli + "T00:00:00+05:30";
  }

  function upcoming(now) {
    var ref = now instanceof Date ? now : new Date();
    var idx = years.findIndex(function (r) {
      return new Date(r.rangwaliHoli + "T00:00:00+05:30") > ref;
    });
    if (idx === -1) idx = years.length - 1;
    var next = years[idx];
    var after = idx + 1 < years.length ? years[idx + 1] : null;
    return { next: next, after: after };
  }

  window.holiCalendar = {
    years: years,
    parseISO: parseISO,
    fmt: fmt,
    weekday: weekday,
    targetTimestamp: targetTimestamp,
    upcoming: upcoming
  };
})();

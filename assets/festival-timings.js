/**
 * Centralized Festival Dates, Tithi, Bhadra & Muhurat Data for HoliKabHai.co.in
 * Hydrates all [data-timing], [data-timing-time], and [data-timing-block] elements on /.
 */
window.festivalTimings = {
  festivalYear: 2027,
  nextYear: 2028,
  holikaDahanDate: "2027-03-21",
  holikaDahanFormatted: "Sunday, March 21, 2027",
  holikaDahanShort: "Sun, Mar 21",
  holikaDahanDayMonth: "March 21",
  rangwaliHoliDate: "2027-03-22",
  rangwaliHoliFormatted: "Monday, March 22, 2027",
  rangwaliHoliShort: "Mar 22, Mon",
  rangwaliHoliDayMonth: "March 22",
  nextHoli2028Date: "2028-03-11",
  nextHoli2028Formatted: "Saturday, March 11, 2028",

  purnimaBeginsISO: "2027-03-21T18:21+05:30",
  purnimaBeginsDisplay: "March 21, 6:21 PM IST",
  purnimaBeginsTimeline: "Sun, Mar 21 — 6:21 PM IST",
  purnimaBeginsTimeOnly: "6:21 PM IST",

  purnimaEndsISO: "2027-03-22T16:13+05:30",
  purnimaEndsDisplay: "March 22, 4:13 PM IST",
  purnimaEndsTimeline: "Mon, Mar 22 — 4:13 PM IST",
  purnimaEndsTimeOnly: "4:13 PM IST",

  pradoshMuhuratISO: "2027-03-21T18:33+05:30",
  pradoshBeginsTimeline: "Sun, Mar 21 — 6:33 PM IST",
  pradoshEndsISO: "2027-03-21T20:55+05:30",
  pradoshEndsTimeline: "Sun, Mar 21 — 8:55 PM IST",
  pradoshWindow: "6:33 PM to 8:55 PM IST",
  pradoshEndTime: "8:55 PM IST",

  bhadraPunchhaWindow: "1:26 AM–2:31 AM",
  bhadraMukhaWindow: "2:31 AM–4:20 AM",
  bhadraEndTime: "5:14 AM IST",
  afterBhadraWindow: "5:14 AM–6:23 AM",

  sunriseISO: "2027-03-22T06:00+05:30",
  sunriseTimeline: "Mon, Mar 22 — Sunrise IST",

  cityMuhurats: [
    { city: "New Delhi", pradosh: "6:33 PM – 8:55 PM", afterBhadra: "5:14 AM – 6:23 AM" },
    { city: "Mumbai", pradosh: "6:50 PM – 9:12 PM", afterBhadra: "5:14 AM – 6:41 AM" },
    { city: "Kolkata", pradosh: "6:21 PM – 8:10 PM", afterBhadra: "5:14 AM – 5:39 AM" },
    { city: "Lucknow", pradosh: "6:21 PM – 8:40 PM", afterBhadra: "5:14 AM – 6:09 AM" },
    { city: "Patna", pradosh: "6:21 PM – 8:23 PM", afterBhadra: "5:14 AM – 5:52 AM" },
    { city: "Jaipur", pradosh: "6:38 PM – 9:00 PM", afterBhadra: "5:14 AM – 6:29 AM" }
  ],

  lastVerifiedDate: "2026-12-12",
  lastVerifiedFormatted: "December 12, 2026",
  methodologyNote:
    "Methodology: Timings follow standard Indian Standard Time (IST) astronomical Panchang calculations (New Delhi reference coordinates) and may vary by a few minutes based on local sunrise and city coordinates."
};

(function hydrateFestivalTimings() {
  function applyTimings() {
    var ft = window.festivalTimings;
    if (!ft) return;

    document.querySelectorAll("[data-timing]").forEach(function (el) {
      var key = el.getAttribute("data-timing");
      if (ft[key] !== undefined) {
        el.textContent = ft[key];
      }
    });

    document.querySelectorAll("[data-timing-time]").forEach(function (el) {
      var spec = el.getAttribute("data-timing-time");
      var parts = spec.split(":");
      var isoKey = parts[0];
      var textKey = parts[1];
      if (ft[isoKey]) el.setAttribute("datetime", ft[isoKey]);
      if (textKey && ft[textKey]) el.textContent = ft[textKey];
    });

    var blocks = {
      "quick-answer": function () {
        var cal = window.holiCalendar;
        var nextEntry = cal && cal.years ? cal.years.find(function (r) { return r.year === ft.nextYear; }) : null;
        var nextDate = nextEntry ? nextEntry.rangwaliHoli : ft.nextHoli2028Date;
        var nextFormatted = nextEntry && cal.fmt
          ? cal.fmt(nextDate, { weekday: "long", month: "long", year: true, locale: "en-US" })
          : ft.nextHoli2028Formatted;
        return (
          '<strong>Quick Answer:</strong> ' +
          '<time datetime="' + ft.rangwaliHoliDate + '"><strong>Holi ' + ft.festivalYear + " = " + ft.rangwaliHoliFormatted + "</strong></time>" +
          ' &nbsp;&middot;&nbsp; ' +
          '<time datetime="' + nextDate + '"><strong>Holi ' + ft.nextYear + " = " + nextFormatted + "</strong></time><br>" +
          "<strong>Holika Dahan Muhurat " + ft.festivalYear + ":</strong> Purnima Tithi begins " +
          '<time datetime="' + ft.purnimaBeginsISO + '"><strong>' + ft.purnimaBeginsDisplay + "</strong></time> &rarr; Ends " +
          '<time datetime="' + ft.purnimaEndsISO + '"><strong>' + ft.purnimaEndsDisplay + "</strong></time>. " +
          'New Delhi Pradosh muhurat = <time datetime="' + ft.pradoshMuhuratISO + '">' + ft.pradoshWindow + " on " + ft.holikaDahanDayMonth + "</time>. " +
          "Bhadra Punchha: " + ft.bhadraPunchhaWindow + " (Mar 22); Bhadra Mukha: " + ft.bhadraMukhaWindow +
          " (Mar 22) (Bhadra concludes at " + ft.bhadraEndTime + " per Panchang calculations); New Delhi after-Bhadra window: " +
          ft.afterBhadraWindow + " (Mar 22). Times vary by city; check your local Panchang." +
          ' <a href="#astro" style="color:var(--purple);font-size:.85rem;margin-left:8px;text-decoration:none">&rarr; Full Calculation Explained</a>'
        );
      },
      "city-muhurat-rows": function () {
        return ft.cityMuhurats
          .map(function (row) {
            return "<tr><td>" + row.city + "</td><td>" + row.pradosh + "</td><td>" + row.afterBhadra + "</td></tr>";
          })
          .join("");
      },
      "timeline-pradosh-begins": function () {
        return (
          "<strong>Pradosh Kaal Muhurat Begins (New Delhi).</strong> Pradosh Kaal commences at sunset while Purnima Tithi is active. " +
          "The New Delhi Pradosh muhurat window is " + ft.pradoshWindow + " on " + ft.holikaDahanDayMonth + ". Times vary by city; check your local Panchang."
        );
      },
      "timeline-pradosh-closes": function () {
        return (
          "<strong>Pradosh Muhurat Closes (New Delhi).</strong> The New Delhi Pradosh window ends at " + ft.pradoshEndTime + ". " +
          "Later on " + ft.rangwaliHoliDayMonth + ": Bhadra Punchha is " + ft.bhadraPunchhaWindow + " and Bhadra Mukha is " + ft.bhadraMukhaWindow +
          " (Bhadra concludes at " + ft.bhadraEndTime + " per Panchang calculations); the New Delhi after-Bhadra window is " + ft.afterBhadraWindow + " IST."
        );
      },
      "faq-holi-2027": function () {
        return (
          "<strong>Holi " + ft.festivalYear + " (Rangwali Holi) date is " + ft.rangwaliHoliFormatted + ".</strong> " +
          "Holika Dahan is on the evening of " + ft.holikaDahanFormatted + ". " +
          "Phalguna Purnima begins at " + ft.purnimaBeginsTimeOnly + " on " + ft.holikaDahanDayMonth +
          " and ends at " + ft.purnimaEndsTimeOnly + " on " + ft.rangwaliHoliDayMonth + ". " +
          "The New Delhi Pradosh muhurat is " + ft.pradoshWindow + " on " + ft.holikaDahanDayMonth + ", " + ft.festivalYear + " " +
          "(Bhadra Punchha: " + ft.bhadraPunchhaWindow + " and Bhadra Mukha: " + ft.bhadraMukhaWindow + " on " + ft.rangwaliHoliDayMonth +
          "; Bhadra concludes at " + ft.bhadraEndTime + " per Panchang calculations; New Delhi after-Bhadra window: " + ft.afterBhadraWindow + " on " + ft.rangwaliHoliDayMonth + "). " +
          "Times vary by city; check your local Panchang."
        );
      },
      "faq-when-2027": function () {
        return (
          "<strong>Holi " + ft.festivalYear + " date is " + ft.rangwaliHoliFormatted + ".</strong> " +
          "Holika Dahan falls on " + ft.holikaDahanFormatted + " (verified against Drik Panchang)."
        );
      }
    };

    document.querySelectorAll("[data-timing-block]").forEach(function (el) {
      var key = el.getAttribute("data-timing-block");
      if (blocks[key]) {
        el.innerHTML = blocks[key]();
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", applyTimings);
  } else {
    applyTimings();
  }
})();

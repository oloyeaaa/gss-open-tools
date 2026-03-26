// GSS Google Maps Lead Scraper - Content Script
// Extracts business details from Google Maps search results
// Designed for the daily outreach workflow: search, extract, email

(function () {
  "use strict";

  var DEBUG = true;
  function log() { if (DEBUG) console.log.apply(console, ["[GSS Maps]"].concat(Array.from(arguments))); }

  var collectedLeads = [];
  var panelVisible = false;

  // -- Business Data Extraction --

  function isSponsored(item) {
    var text = item.innerText || "";
    // Google Maps marks ads with "Sponsored" or "Ad" labels
    if (/\bSponsored\b/.test(text)) return true;
    // Check for ad-specific attributes
    if (item.querySelector("[data-text='Sponsored'], [aria-label*='Sponsored']")) return true;
    // Check parent and child elements for ad markers
    var adMarkers = item.querySelectorAll("span");
    for (var i = 0; i < adMarkers.length; i++) {
      var spanText = (adMarkers[i].innerText || "").trim();
      if (spanText === "Sponsored" || spanText === "Ad") return true;
    }
    return false;
  }

  function extractFromSearchResults() {
    var leads = [];
    var seen = {};
    var skippedSponsored = 0;

    // Google Maps search results are inside role="feed"
    var resultItems = document.querySelectorAll("div[role='feed'] > div, div.Nv2PK");

    resultItems.forEach(function (item) {
      if (isSponsored(item)) { skippedSponsored++; return; }
      var lead = extractBusinessFromCard(item);
      if (lead && lead.name && !seen[lead.name]) {
        seen[lead.name] = true;
        leads.push(lead);
      }
    });

    // Fallback: try aria-label links
    if (leads.length === 0) {
      document.querySelectorAll("a[aria-label]").forEach(function (link) {
        var label = link.getAttribute("aria-label");
        if (!label || label.length < 3 || label.length > 100) return;
        if (/directions|search|menu|sign in/i.test(label)) return;

        var parent = findBusinessContainer(link);
        if (parent) {
          if (isSponsored(parent)) { skippedSponsored++; return; }
          var lead = extractBusinessFromCard(parent);
          if (lead && lead.name && !seen[lead.name]) {
            seen[lead.name] = true;
            leads.push(lead);
          }
        }
      });
    }

    if (skippedSponsored > 0) log("Skipped " + skippedSponsored + " sponsored results");
    log("Extracted " + leads.length + " businesses from search results");
    return leads;
  }

  function findBusinessContainer(el) {
    var current = el;
    for (var i = 0; i < 10; i++) {
      if (!current.parentElement) break;
      current = current.parentElement;
      if (current.offsetHeight > 80 && current.offsetHeight < 500) {
        var text = current.innerText || "";
        if (text.includes("(") || text.includes("stars") || /\d{4,}/.test(text)) {
          return current;
        }
      }
    }
    return null;
  }

  function extractBusinessFromCard(card) {
    var text = card.innerText || "";
    var lines = text.split("\n").map(function (l) { return l.trim(); }).filter(Boolean);

    if (lines.length < 2) return null;

    var lead = {
      name: "",
      rating: "",
      reviews: "",
      category: "",
      address: "",
      phone: "",
      website: "",
      hours: ""
    };

    // Name: first meaningful link with aria-label
    var nameLink = card.querySelector("a[aria-label]");
    if (nameLink) {
      lead.name = nameLink.getAttribute("aria-label").trim();
    } else {
      var firstLine = lines[0];
      if (firstLine && firstLine.length < 80 && !/^\d/.test(firstLine)) {
        lead.name = firstLine;
      }
    }

    // Rating + review count
    var ratingMatch = text.match(/(\d\.\d)\s*\((\d[\d,]*)\)/);
    if (ratingMatch) {
      lead.rating = ratingMatch[1];
      lead.reviews = ratingMatch[2].replace(",", "");
    } else {
      var ratingAlt = text.match(/(\d\.\d)\s*stars?\s*(\d[\d,]*)\s*reviews?/i);
      if (ratingAlt) {
        lead.rating = ratingAlt[1];
        lead.reviews = ratingAlt[2].replace(",", "");
      }
    }

    // Category
    for (var i = 0; i < lines.length; i++) {
      var line = lines[i];
      if (line.length > 3 && line.length < 40 && line !== lead.name) {
        if (!/^\d/.test(line) && !line.includes("(") && !line.includes("Open") && !line.includes("Closed")) {
          if (!lead.category) lead.category = line;
        }
      }
    }

    // Address: UK postcodes or road patterns
    for (var j = 0; j < lines.length; j++) {
      if (/[A-Z]{1,2}\d{1,2}\s*\d[A-Z]{2}/i.test(lines[j]) || /\b(road|street|lane|avenue|drive|way|close|place|crescent|terrace|park|house)\b/i.test(lines[j])) {
        lead.address = lines[j];
        break;
      }
    }

    // Phone: UK phone pattern
    for (var k = 0; k < lines.length; k++) {
      var phoneMatch = lines[k].match(/(0\d{2,4}\s?\d{3,4}\s?\d{3,4}|\+44\s?\d{2,4}\s?\d{3,4}\s?\d{3,4})/);
      if (phoneMatch) {
        lead.phone = phoneMatch[1].trim();
        break;
      }
    }

    // Website: external links
    var linkEls = card.querySelectorAll("a[href]");
    linkEls.forEach(function (linkEl) {
      var href = linkEl.getAttribute("href") || "";
      if (href.includes("http") && !href.includes("google.com") && !href.includes("maps")) {
        try {
          var url = new URL(href);
          lead.website = url.origin;
        } catch (e) {
          // skip
        }
      }
    });

    // Hours
    for (var m = 0; m < lines.length; m++) {
      if (/^(open|closed|opens at|closes at)/i.test(lines[m].trim())) {
        lead.hours = lines[m].trim();
        break;
      }
    }

    return lead;
  }

  // -- Extract from Detail Panel (single business view) --

  function extractFromDetailPanel() {
    var lead = {
      name: "",
      rating: "",
      reviews: "",
      category: "",
      address: "",
      phone: "",
      website: "",
      hours: ""
    };

    var h1 = document.querySelector("h1");
    if (h1) lead.name = h1.innerText.trim();

    var ratingEl = document.querySelector("span[aria-label*='stars']");
    if (ratingEl) {
      var match = ratingEl.getAttribute("aria-label").match(/([\d.]+)\s*stars?/);
      if (match) lead.rating = match[1];
    }

    var reviewEl = document.querySelector("button[aria-label*='reviews']");
    if (reviewEl) {
      var revMatch = reviewEl.getAttribute("aria-label").match(/([\d,]+)\s*reviews?/);
      if (revMatch) lead.reviews = revMatch[1].replace(",", "");
    }

    var categoryEl = document.querySelector("button[jsaction*='category']");
    if (categoryEl) lead.category = categoryEl.innerText.trim();

    // Address, phone, website from info section
    var infoButtons = document.querySelectorAll("button[data-tooltip], button[aria-label]");
    infoButtons.forEach(function (btn) {
      var label = btn.getAttribute("aria-label") || btn.getAttribute("data-tooltip") || "";
      var btnText = (btn.innerText || "").trim();

      if (/address/i.test(label) || /[A-Z]{1,2}\d{1,2}\s*\d[A-Z]{2}/i.test(btnText)) {
        if (!lead.address) lead.address = btnText;
      }
      if (/phone/i.test(label) || /^0\d{2,4}\s?\d{3,4}/.test(btnText)) {
        if (!lead.phone) lead.phone = btnText;
      }
    });

    var websiteLink = document.querySelector("a[data-tooltip='Open website'], a[aria-label*='website']");
    if (websiteLink) {
      lead.website = websiteLink.getAttribute("href") || "";
    }

    var hoursEl = document.querySelector("div[aria-label*='hours'], button[aria-label*='hours']");
    if (hoursEl) {
      var hoursLabel = hoursEl.getAttribute("aria-label") || hoursEl.innerText || "";
      lead.hours = hoursLabel.substring(0, 100);
    }

    if (lead.name) {
      log("Extracted detail: " + lead.name);
      return lead;
    }
    return null;
  }

  // -- Panel UI --

  function createPanel() {
    if (document.getElementById("gss-maps-panel")) return;

    var panel = document.createElement("div");
    panel.id = "gss-maps-panel";
    panel.innerHTML = [
      '<div class="gss-maps-header">',
      '  <span class="gss-maps-title">GSS LEAD SCRAPER</span>',
      '  <div class="gss-maps-header-actions">',
      '    <span class="gss-maps-count">0 leads</span>',
      '    <button class="gss-maps-close">&times;</button>',
      '  </div>',
      '</div>',
      '<div class="gss-maps-actions">',
      '  <button class="gss-maps-btn primary" id="gss-scan-btn">Scan Visible</button>',
      '  <button class="gss-maps-btn primary" id="gss-scan-all-btn">Scan All (scroll)</button>',
      '  <button class="gss-maps-btn secondary" id="gss-scan-detail-btn">Scan This Business</button>',
      '  <button class="gss-maps-btn email" id="gss-find-emails-btn">Find Emails</button>',
      '</div>',
      '<div class="gss-maps-table-wrap">',
      '  <table class="gss-maps-table">',
      '    <thead>',
      '      <tr>',
      '        <th><input type="checkbox" id="gss-select-all" checked></th>',
      '        <th>Name</th>',
      '        <th>Email</th>',
      '        <th>Category</th>',
      '        <th>Rating</th>',
      '        <th>Phone</th>',
      '        <th>Website</th>',
      '        <th>Address</th>',
      '      </tr>',
      '    </thead>',
      '    <tbody id="gss-leads-body"></tbody>',
      '  </table>',
      '  <div class="gss-maps-empty" id="gss-empty-state">Search for businesses on Google Maps, then click "Scan Results" to extract leads.</div>',
      '</div>',
      '<div class="gss-maps-footer">',
      '  <button class="gss-maps-btn primary" id="gss-export-btn">Export CSV</button>',
      '  <button class="gss-maps-btn secondary" id="gss-copy-btn">Copy to Clipboard</button>',
      '  <button class="gss-maps-btn danger" id="gss-clear-btn">Clear</button>',
      '</div>'
    ].join("\n");

    document.body.appendChild(panel);

    document.getElementById("gss-scan-btn").addEventListener("click", scanResults);
    document.getElementById("gss-scan-all-btn").addEventListener("click", scanAllWithScroll);
    document.getElementById("gss-scan-detail-btn").addEventListener("click", scanDetail);
    document.getElementById("gss-find-emails-btn").addEventListener("click", findAllEmails);
    document.getElementById("gss-export-btn").addEventListener("click", exportCSV);
    document.getElementById("gss-copy-btn").addEventListener("click", copyToClipboard);
    document.getElementById("gss-clear-btn").addEventListener("click", clearLeads);
    panel.querySelector(".gss-maps-close").addEventListener("click", togglePanel);
    document.getElementById("gss-select-all").addEventListener("change", toggleSelectAll);

    panelVisible = true;
    log("Panel created");
  }

  function togglePanel() {
    var panel = document.getElementById("gss-maps-panel");
    if (panel) {
      if (panelVisible) {
        panel.style.display = "none";
        panelVisible = false;
      } else {
        panel.style.display = "flex";
        panelVisible = true;
      }
    } else {
      createPanel();
    }
  }

  function updateTable() {
    var tbody = document.getElementById("gss-leads-body");
    var empty = document.getElementById("gss-empty-state");
    var count = document.querySelector(".gss-maps-count");

    if (!tbody) return;

    tbody.innerHTML = "";
    count.textContent = collectedLeads.length + " leads";

    if (collectedLeads.length === 0) {
      empty.style.display = "block";
      return;
    }

    empty.style.display = "none";

    collectedLeads.forEach(function (lead, idx) {
      var tr = document.createElement("tr");
      var websiteCell = lead.website
        ? '<a href="' + escapeHtml(lead.website) + '" target="_blank" class="gss-link">' + escapeHtml(lead.website.replace(/https?:\/\//, "")) + "</a>"
        : "-";
      var ratingCell = lead.rating ? lead.rating + " (" + lead.reviews + ")" : "-";
      var emailCell = "";
      if (lead.emailStatus === "searching") {
        emailCell = '<span class="gss-email-searching">searching...</span>';
      } else if (lead.email) {
        emailCell = '<span class="gss-email-found">' + escapeHtml(lead.email) + "</span>";
      } else if (lead.emailStatus === "not_found") {
        emailCell = '<span class="gss-email-none">none found</span>';
      } else {
        emailCell = "-";
      }

      tr.innerHTML = [
        '<td><input type="checkbox" class="gss-lead-check" data-idx="' + idx + '" checked></td>',
        '<td class="gss-name-cell">' + escapeHtml(lead.name) + "</td>",
        "<td>" + emailCell + "</td>",
        "<td>" + escapeHtml(lead.category) + "</td>",
        "<td>" + ratingCell + "</td>",
        "<td>" + escapeHtml(lead.phone) + "</td>",
        "<td>" + websiteCell + "</td>",
        "<td>" + escapeHtml(lead.address) + "</td>"
      ].join("");
      tbody.appendChild(tr);
    });
  }

  // -- Actions --

  function scanResults() {
    var newLeads = extractFromSearchResults();
    var existingNames = {};
    collectedLeads.forEach(function (l) { existingNames[l.name] = true; });

    var added = 0;
    newLeads.forEach(function (lead) {
      if (!existingNames[lead.name]) {
        collectedLeads.push(lead);
        added++;
      }
    });

    updateTable();
    log("Added " + added + " new leads (" + (newLeads.length - added) + " duplicates skipped)");

    var btn = document.getElementById("gss-scan-btn");
    btn.textContent = "Scanned (" + added + " new)";
    setTimeout(function () { btn.textContent = "Scan Results"; }, 2000);
  }

  async function scanAllWithScroll() {
    var btn = document.getElementById("gss-scan-all-btn");
    btn.disabled = true;

    // Find the scrollable results panel
    var scrollContainer = document.querySelector("div[role='feed']");
    if (!scrollContainer) {
      // Try parent of feed
      scrollContainer = document.querySelector("div.m6QErb[aria-label]");
    }
    if (!scrollContainer) {
      // Broader fallback: find the scrollable panel in the left sidebar
      var candidates = document.querySelectorAll("div[tabindex='-1']");
      for (var c = 0; c < candidates.length; c++) {
        if (candidates[c].scrollHeight > candidates[c].clientHeight && candidates[c].offsetWidth > 200) {
          scrollContainer = candidates[c];
          break;
        }
      }
    }

    if (!scrollContainer) {
      btn.textContent = "No results panel found";
      btn.disabled = false;
      setTimeout(function () { btn.textContent = "Scan All (scroll)"; }, 2000);
      return;
    }

    var maxScrolls = 8; // Up to ~160 results (20 per scroll)
    var previousCount = 0;
    var noNewResultsCount = 0;

    for (var round = 0; round < maxScrolls; round++) {
      // Scan current visible results
      scanResults();
      btn.textContent = "Scrolling... (" + collectedLeads.length + " leads)";

      // Check if we got new results
      if (collectedLeads.length === previousCount) {
        noNewResultsCount++;
        if (noNewResultsCount >= 2) {
          log("No new results after 2 scrolls, stopping");
          break;
        }
      } else {
        noNewResultsCount = 0;
      }
      previousCount = collectedLeads.length;

      // Scroll down to load more
      scrollContainer.scrollTop = scrollContainer.scrollHeight;

      // Also try scrolling the feed itself
      var feed = scrollContainer.querySelector("div[role='feed']") || scrollContainer;
      feed.scrollTop = feed.scrollHeight;

      // Wait for new results to load
      await new Promise(function (r) { setTimeout(r, 2000); });
    }

    // Final scan after last scroll
    scanResults();

    btn.disabled = false;
    btn.textContent = "Done (" + collectedLeads.length + " leads)";
    setTimeout(function () { btn.textContent = "Scan All (scroll)"; }, 3000);
    log("Scan All complete: " + collectedLeads.length + " total leads");
  }

  function scanDetail() {
    var lead = extractFromDetailPanel();
    if (lead) {
      var exists = collectedLeads.some(function (l) { return l.name === lead.name; });
      if (!exists) {
        collectedLeads.push(lead);
        updateTable();
        var btn = document.getElementById("gss-scan-detail-btn");
        btn.textContent = "Added";
        setTimeout(function () { btn.textContent = "Scan This Business"; }, 1500);
      } else {
        var btn2 = document.getElementById("gss-scan-detail-btn");
        btn2.textContent = "Already added";
        setTimeout(function () { btn2.textContent = "Scan This Business"; }, 1500);
      }
    }
  }

  function getSelectedLeads() {
    var checks = document.querySelectorAll(".gss-lead-check");
    var selected = [];
    checks.forEach(function (check) {
      if (check.checked) {
        selected.push(collectedLeads[parseInt(check.dataset.idx)]);
      }
    });
    return selected.length > 0 ? selected : collectedLeads;
  }

  function leadsToCSV(leads) {
    var headers = ["Name", "Email", "Category", "Rating", "Reviews", "Phone", "Website", "Address", "Hours"];
    var rows = leads.map(function (l) {
      return [
        csvEscape(l.name),
        csvEscape(l.email || ""),
        csvEscape(l.category),
        l.rating,
        l.reviews,
        csvEscape(l.phone),
        csvEscape(l.website),
        csvEscape(l.address),
        csvEscape(l.hours)
      ].join(",");
    });
    return headers.join(",") + "\n" + rows.join("\n");
  }

  function exportCSV() {
    var leads = getSelectedLeads();
    if (leads.length === 0) return;

    var csv = leadsToCSV(leads);
    var blob = new Blob([csv], { type: "text/csv" });
    var url = URL.createObjectURL(blob);

    var a = document.createElement("a");
    a.href = url;
    a.download = "gss-leads-" + new Date().toISOString().split("T")[0] + ".csv";
    a.click();
    URL.revokeObjectURL(url);

    log("Exported " + leads.length + " leads to CSV");
  }

  function copyToClipboard() {
    var leads = getSelectedLeads();
    if (leads.length === 0) return;

    var csv = leadsToCSV(leads);
    navigator.clipboard.writeText(csv).then(function () {
      var btn = document.getElementById("gss-copy-btn");
      btn.textContent = "Copied";
      setTimeout(function () { btn.textContent = "Copy to Clipboard"; }, 1500);
    });
  }

  function clearLeads() {
    collectedLeads = [];
    updateTable();
  }

  function toggleSelectAll() {
    var checked = document.getElementById("gss-select-all").checked;
    document.querySelectorAll(".gss-lead-check").forEach(function (cb) { cb.checked = checked; });
  }

  // -- Email Finding --

  async function findAllEmails() {
    var btn = document.getElementById("gss-find-emails-btn");
    var leadsWithWebsite = collectedLeads.filter(function (l) {
      return l.website && !l.email && l.emailStatus !== "not_found";
    });

    if (leadsWithWebsite.length === 0) {
      btn.textContent = "No websites to check";
      setTimeout(function () { btn.textContent = "Find Emails"; }, 2000);
      return;
    }

    btn.disabled = true;
    var total = leadsWithWebsite.length;
    var found = 0;
    var checked = 0;

    for (var i = 0; i < leadsWithWebsite.length; i++) {
      var lead = leadsWithWebsite[i];
      lead.emailStatus = "searching";
      checked++;
      btn.textContent = "Checking " + checked + "/" + total + "...";
      updateTable();

      try {
        var result = await new Promise(function (resolve) {
          chrome.runtime.sendMessage(
            { action: "findEmail", website: lead.website },
            function (response) { resolve(response || { email: "" }); }
          );
        });

        if (result.email) {
          lead.email = result.email;
          lead.emailStatus = "found";
          lead.allEmails = result.allEmails || [];
          found++;
          log("Found email for " + lead.name + ": " + result.email);
        } else {
          lead.emailStatus = "not_found";
          log("No email found for " + lead.name + (result.error ? " (" + result.error + ")" : ""));
        }
      } catch (err) {
        lead.emailStatus = "not_found";
        log("Error finding email for " + lead.name + ": " + err.message);
      }

      updateTable();

      // Small delay between requests to be respectful
      if (i < leadsWithWebsite.length - 1) {
        await new Promise(function (r) { setTimeout(r, 1000); });
      }
    }

    btn.disabled = false;
    btn.textContent = "Found " + found + "/" + total + " emails";
    setTimeout(function () { btn.textContent = "Find Emails"; }, 3000);
  }

  // -- Helpers --

  function escapeHtml(str) {
    if (!str) return "";
    var div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
  }

  function csvEscape(str) {
    if (!str) return "";
    if (str.includes(",") || str.includes('"') || str.includes("\n")) {
      return '"' + str.replace(/"/g, '""') + '"';
    }
    return str;
  }

  // -- Floating Trigger Button --

  function createTrigger() {
    if (document.getElementById("gss-maps-trigger")) return;

    var btn = document.createElement("button");
    btn.id = "gss-maps-trigger";
    btn.textContent = "GSS";
    btn.title = "GSS Lead Scraper";
    btn.addEventListener("click", togglePanel);
    document.body.appendChild(btn);
    log("Trigger button created");
  }

  // -- Init --

  function init() {
    log("Initializing Google Maps Lead Scraper...");
    setTimeout(createTrigger, 2000);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

})();

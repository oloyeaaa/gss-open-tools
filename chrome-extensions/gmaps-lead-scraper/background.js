// GSS Google Maps Lead Scraper - Background Service Worker
// Fetches business websites and scrapes for email addresses

chrome.runtime.onMessage.addListener(function (request, sender, sendResponse) {
  if (request.action === "findEmail") {
    findEmailFromWebsite(request.website)
      .then(function (result) { sendResponse(result); })
      .catch(function (err) { sendResponse({ email: "", error: err.message }); });
    return true; // keep channel open for async
  }
});

async function findEmailFromWebsite(baseUrl) {
  if (!baseUrl) return { email: "", error: "No website" };

  // Normalise URL
  var url = baseUrl;
  if (!url.startsWith("http")) url = "https://" + url;

  // Pages to check, in priority order
  var pagesToCheck = [
    "/contact",
    "/contact-us",
    "/about",
    "/about-us",
    "/get-in-touch",
    "/enquiries",
    "/team",
    "/our-team",
    "/" // homepage last
  ];

  var allEmails = [];

  for (var i = 0; i < pagesToCheck.length; i++) {
    var pageUrl = url.replace(/\/+$/, "") + pagesToCheck[i];

    try {
      var response = await fetch(pageUrl, {
        method: "GET",
        headers: { "Accept": "text/html" },
        signal: AbortSignal.timeout(8000)
      });

      if (!response.ok) continue;

      var html = await response.text();
      var emails = extractEmailsFromHTML(html, url);

      if (emails.length > 0) {
        allEmails = allEmails.concat(emails);
        // If we found emails, pick the best one and return
        var best = pickBestEmail(allEmails);
        if (best) return { email: best, source: pagesToCheck[i], allEmails: dedup(allEmails) };
      }
    } catch (e) {
      // timeout, network error, CORS - skip this page
      continue;
    }
  }

  // If we found any emails across all pages
  if (allEmails.length > 0) {
    return { email: pickBestEmail(allEmails), allEmails: dedup(allEmails) };
  }

  return { email: "", error: "No email found" };
}

function extractEmailsFromHTML(html, baseUrl) {
  var emails = [];

  // Pattern 1: mailto: links (most reliable)
  var mailtoRegex = /mailto:([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})/gi;
  var match;
  while ((match = mailtoRegex.exec(html)) !== null) {
    emails.push(match[1].toLowerCase());
  }

  // Pattern 2: Plain text email addresses
  var emailRegex = /\b([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})\b/g;
  while ((match = emailRegex.exec(html)) !== null) {
    var email = match[1].toLowerCase();
    // Filter out common false positives
    if (!isJunkEmail(email)) {
      emails.push(email);
    }
  }

  // Pattern 3: Obfuscated emails (common patterns)
  // "info [at] domain [dot] com" or "info(at)domain.com"
  var obfuscatedRegex = /\b([a-zA-Z0-9._%+\-]+)\s*[\[\(]\s*at\s*[\]\)]\s*([a-zA-Z0-9.\-]+)\s*[\[\(]\s*dot\s*[\]\)]\s*([a-zA-Z]{2,})\b/gi;
  while ((match = obfuscatedRegex.exec(html)) !== null) {
    emails.push((match[1] + "@" + match[2] + "." + match[3]).toLowerCase());
  }

  return dedup(emails);
}

function isJunkEmail(email) {
  // Filter out image files, CSS, JS, and common non-contact emails
  var junkPatterns = [
    /\.(png|jpg|jpeg|gif|svg|css|js|webp)$/i,
    /@(example|test|localhost|sentry|wixpress|wordpress|w3\.org)/i,
    /^(noreply|no-reply|mailer-daemon|postmaster|webmaster|root@)/i,
    /@.*\.(png|jpg|gif)/i,
    /[{}]/  // template variables
  ];

  for (var i = 0; i < junkPatterns.length; i++) {
    if (junkPatterns[i].test(email)) return true;
  }
  return false;
}

function pickBestEmail(emails) {
  if (emails.length === 0) return "";
  if (emails.length === 1) return emails[0];

  // Priority order: specific contact emails > generic > personal-looking
  var priorities = [
    /^(enquiries|enquiry)/,
    /^(contact)/,
    /^(hello)/,
    /^(info)/,
    /^(office)/,
    /^(admin)/,
    /^(reception)/,
    /^(mail)/,
    /^(team)/
  ];

  for (var p = 0; p < priorities.length; p++) {
    for (var e = 0; e < emails.length; e++) {
      if (priorities[p].test(emails[e])) return emails[e];
    }
  }

  // If no generic match, return the first one that looks like a person
  // (has a name-like prefix, not a number string)
  for (var i = 0; i < emails.length; i++) {
    var prefix = emails[i].split("@")[0];
    if (/^[a-z]+[.\-]?[a-z]+$/i.test(prefix)) return emails[i];
  }

  return emails[0];
}

function dedup(arr) {
  var seen = {};
  return arr.filter(function (item) {
    if (seen[item]) return false;
    seen[item] = true;
    return true;
  });
}

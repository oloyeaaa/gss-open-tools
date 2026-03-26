// GSS LinkedIn Comment Assist — Content Script
// Detects LinkedIn posts, injects trigger button, shows comment panel
//
// Strategy: LinkedIn changes class names constantly, so we detect posts
// structurally — find the Like/Comment/Repost action buttons that every
// post has, then walk up to the post container.

(function () {
  'use strict';

  const DEBUG = true;
  function log(...args) { if (DEBUG) console.log('[GSS]', ...args); }

  let lastRequestTime = 0;
  const COOLDOWN_MS = 3000;

  // ─── Post Detection (Structural) ─────────────────────────────────

  // Find all "action bar" containers — the row of buttons with Like, Comment, Repost, Send.
  // These are the most stable structural element in LinkedIn's feed.
  function findActionBars() {
    const bars = [];

    // Strategy 1: Find buttons whose aria-label or span text contains "Like" or "Comment"
    // and get their common parent container (the action bar)
    const allButtons = document.querySelectorAll('button');

    const likeButtons = [];
    allButtons.forEach(btn => {
      const label = btn.getAttribute('aria-label') || '';
      const text = btn.innerText || '';
      // LinkedIn uses "Like" as aria-label on the reaction button
      // Also check for the text content in child spans
      if (
        /^like$/i.test(label.trim()) ||
        /^like$/i.test(text.trim()) ||
        label.toLowerCase().includes('like') && !label.toLowerCase().includes('unlike')
      ) {
        likeButtons.push(btn);
      }
    });

    log(`Found ${likeButtons.length} Like buttons`);

    likeButtons.forEach(likeBtn => {
      // The action bar is the parent that contains Like + Comment + Repost buttons
      // Walk up to find it — usually 1-3 levels up
      let actionBar = likeBtn.parentElement;
      for (let i = 0; i < 5; i++) {
        if (!actionBar) break;
        // Check if this container has multiple buttons (Like, Comment, Repost, Send)
        const buttons = actionBar.querySelectorAll('button');
        if (buttons.length >= 3) {
          bars.push({ actionBar, likeBtn });
          break;
        }
        actionBar = actionBar.parentElement;
      }
    });

    return bars;
  }

  // Walk up from the action bar to find the post container.
  // The post container is a large ancestor element that holds the author, text, and actions.
  function findPostContainer(actionBar) {
    let el = actionBar;
    for (let i = 0; i < 15; i++) {
      if (!el.parentElement) break;
      el = el.parentElement;

      // Post containers tend to be large block elements
      // with a data-urn attribute (if we're lucky) or a substantial size
      if (el.dataset.urn && el.dataset.urn.includes('activity')) {
        return el;
      }

      // Heuristic: the post container is usually the first ancestor that has
      // a significantly taller height (contains author + text + actions)
      // and is a direct child of the feed scroll container
      if (el.offsetHeight > 200 && el.offsetWidth > 400) {
        // Check if this element has text content that looks like a post
        // (has more text than just buttons)
        const textLength = el.innerText?.length || 0;
        if (textLength > 100) {
          return el;
        }
      }
    }

    // Fallback: just return a few levels up from the action bar
    let fallback = actionBar;
    for (let i = 0; i < 8; i++) {
      if (fallback.parentElement) fallback = fallback.parentElement;
      if (fallback.offsetHeight > 200) return fallback;
    }
    return fallback;
  }

  // Extract post author and text using structural heuristics
  function extractPostContent(postEl) {
    let author = '';
    let text = '';

    // Author: Usually the first link to a profile (linkedin.com/in/)
    const profileLinks = postEl.querySelectorAll('a[href*="/in/"]');
    for (const link of profileLinks) {
      const linkText = link.innerText?.trim();
      // Author name is short (2-60 chars), no line breaks
      if (linkText && linkText.length > 1 && linkText.length < 60 && !linkText.includes('\n')) {
        author = linkText;
        break;
      }
    }

    // Post text: Find the largest block of readable text in the post.
    // LinkedIn wraps post content in a span[dir="ltr"] or a div with the post text.
    // Use leaf-text extraction to find the longest text block.
    const candidates = [];

    // Try specific selectors first
    const specificSelectors = [
      'span[dir="ltr"]',
      'div[dir="ltr"]',
      '.break-words',
      '[data-test-id="main-feed-activity-content"]'
    ];

    for (const sel of specificSelectors) {
      postEl.querySelectorAll(sel).forEach(el => {
        const t = el.innerText?.trim();
        if (t && t.length > 30) {
          candidates.push({ el, text: t, len: t.length });
        }
      });
    }

    // If specific selectors found nothing, use a broad search for long text blocks
    if (candidates.length === 0) {
      postEl.querySelectorAll('div, p, span').forEach(el => {
        // Only leaf-ish elements (few or no child block elements)
        const blocks = el.querySelectorAll('div, p');
        if (blocks.length > 3) return;

        const t = el.innerText?.trim();
        if (t && t.length > 50 && t.length < 5000) {
          // Exclude action bar text
          if (/^(Like|Comment|Repost|Send|Share)\b/i.test(t)) return;
          candidates.push({ el, text: t, len: t.length });
        }
      });
    }

    // Pick the longest candidate that isn't the entire post text
    candidates.sort((a, b) => b.len - a.len);
    for (const c of candidates) {
      // Skip if this is the entire post element's text (too much noise)
      if (c.len > (postEl.innerText?.length || 0) * 0.8) continue;
      text = c.text;
      break;
    }

    // If still no text, take the best candidate anyway
    if (!text && candidates.length > 0) {
      text = candidates[0].text;
    }

    log(`Extracted — Author: "${author?.substring(0, 30)}", Text: "${text?.substring(0, 80)}..."`);
    return { author, text };
  }

  // ─── Comment Reply Detection ───────────────────────────────────────

  // Find individual comments under posts. Comments have "Reply" and "Like" buttons.
  function findComments() {
    const comments = [];
    const allButtons = document.querySelectorAll('button');

    allButtons.forEach(btn => {
      const label = btn.getAttribute('aria-label') || '';
      const text = (btn.innerText || '').trim();

      // LinkedIn comment "Reply" buttons
      if (/^reply$/i.test(text) || /reply/i.test(label)) {
        // Skip if this is inside our GSS panel
        if (btn.closest('.gss-panel')) return;

        // Walk up to find the comment container
        let commentEl = btn.parentElement;
        for (let i = 0; i < 8; i++) {
          if (!commentEl) break;
          // A comment container typically has the commenter's name + text + action buttons
          // and is smaller than a post (< 400px tall usually)
          const height = commentEl.offsetHeight || 0;
          if (height > 60 && height < 600) {
            // Verify it has profile link + text content
            const hasProfile = commentEl.querySelector('a[href*="/in/"]');
            const textLen = (commentEl.innerText || '').length;
            if (hasProfile && textLen > 20) {
              comments.push({ commentEl, replyBtn: btn });
              break;
            }
          }
          commentEl = commentEl.parentElement;
        }
      }
    });

    return comments;
  }

  // Extract content from a single comment element
  function extractCommentContent(commentEl) {
    let author = '';
    let text = '';

    // Author: first profile link
    const profileLink = commentEl.querySelector('a[href*="/in/"]');
    if (profileLink) {
      const linkText = profileLink.innerText?.trim();
      if (linkText && linkText.length > 1 && linkText.length < 60 && !linkText.includes('\n')) {
        author = linkText;
      }
    }

    // Comment text: find span[dir="ltr"] or the longest text block that isn't the author
    const candidates = [];
    commentEl.querySelectorAll('span[dir="ltr"], span.break-words, div[dir="ltr"]').forEach(el => {
      const t = el.innerText?.trim();
      if (t && t.length > 5 && t !== author) {
        candidates.push(t);
      }
    });

    // Pick longest candidate
    if (candidates.length > 0) {
      candidates.sort((a, b) => b.length - a.length);
      text = candidates[0];
    }

    // Fallback: get all text, remove author name and button text
    if (!text) {
      const fullText = commentEl.innerText || '';
      const lines = fullText.split('\n').map(l => l.trim()).filter(l =>
        l.length > 5 &&
        l !== author &&
        !/^(Like|Reply|Report|reactions?)$/i.test(l) &&
        !/^\d+ (like|reply|reaction)/i.test(l)
      );
      text = lines.join(' ').substring(0, 1000);
    }

    return { author, text };
  }

  // Find the parent post of a comment to provide context
  function findParentPostContent(commentEl) {
    // Walk up until we find the post container (large element with post action bar)
    let el = commentEl;
    for (let i = 0; i < 20; i++) {
      if (!el.parentElement) break;
      el = el.parentElement;
      if (el.dataset.gssProcessed === 'true' || (el.dataset.urn && el.dataset.urn.includes('activity'))) {
        return extractPostContent(el);
      }
      // Heuristic: post containers are large
      if (el.offsetHeight > 400 && el.offsetWidth > 400) {
        const textLen = (el.innerText || '').length;
        if (textLen > 200) {
          return extractPostContent(el);
        }
      }
    }
    return { author: '', text: '' };
  }

  // ─── Button Injection ─────────────────────────────────────────────

  function injectButton(actionBar) {
    // Check if already injected
    if (actionBar.querySelector('.gss-trigger-btn')) return;

    const postEl = findPostContainer(actionBar);
    if (!postEl) return;

    // Mark as processed
    if (postEl.dataset.gssProcessed) return;
    postEl.dataset.gssProcessed = 'true';

    const btn = document.createElement('button');
    btn.className = 'gss-trigger-btn';
    btn.textContent = 'GSS';
    btn.title = 'GSS Comment Assist';
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      togglePanel(postEl, actionBar);
    });

    // Insert at the end of the action bar
    actionBar.appendChild(btn);
    log('Injected GSS button on post');
  }

  function injectCommentButton(commentEl, replyBtn) {
    // Check if already injected
    if (commentEl.querySelector('.gss-trigger-btn')) return;
    if (commentEl.dataset.gssCommentProcessed) return;
    commentEl.dataset.gssCommentProcessed = 'true';

    const btn = document.createElement('button');
    btn.className = 'gss-trigger-btn gss-trigger-btn-comment';
    btn.textContent = 'GSS';
    btn.title = 'GSS Reply Assist';
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      toggleReplyPanel(commentEl, replyBtn);
    });

    // Insert next to the Reply button
    replyBtn.parentNode.insertBefore(btn, replyBtn.nextSibling);
    log('Injected GSS button on comment');
  }

  // ─── Comment Panel ────────────────────────────────────────────────

  function togglePanel(postEl, actionBar) {
    const existing = postEl.querySelector('.gss-panel');
    if (existing) {
      existing.remove();
      return;
    }
    createPanel(postEl, actionBar);
  }

  function createPanel(postEl, actionBar) {
    const { author, text } = extractPostContent(postEl);

    const panel = document.createElement('div');
    panel.className = 'gss-panel';
    panel.innerHTML = `
      <div class="gss-panel-header">
        <span class="gss-panel-title">GSS COMMENT ASSIST</span>
        <button class="gss-close-btn">&times;</button>
      </div>
      <div class="gss-post-preview">${author ? `<strong>${escapeHtml(author)}</strong>: ` : ''}${escapeHtml((text || '').substring(0, 150))}${(text || '').length > 150 ? '...' : ''}</div>
      <div class="gss-styles">
        <button class="gss-style-btn" data-style="agree">Agree</button>
        <button class="gss-style-btn" data-style="addValue">Add Value</button>
        <button class="gss-style-btn" data-style="question">Question</button>
        <button class="gss-style-btn" data-style="challenge">Challenge</button>
        <button class="gss-style-btn" data-style="witty">Witty</button>
      </div>
      <div class="gss-loading">Generating...</div>
      <div class="gss-error"></div>
      <div class="gss-result">
        <textarea class="gss-textarea" placeholder="Your comment will appear here..."></textarea>
        <div class="gss-warning"></div>
        <div class="gss-actions">
          <button class="gss-action-btn primary gss-insert-btn">Insert</button>
          <button class="gss-action-btn secondary gss-copy-btn">Copy</button>
          <button class="gss-action-btn secondary gss-regen-btn">Regenerate</button>
        </div>
      </div>
    `;

    // Store post data on the panel
    panel.dataset.author = author;
    panel.dataset.postText = text;
    panel.dataset.activeStyle = '';

    // Event: Close
    panel.querySelector('.gss-close-btn').addEventListener('click', () => panel.remove());

    // Event: Style buttons
    panel.querySelectorAll('.gss-style-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        panel.querySelectorAll('.gss-style-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        panel.dataset.activeStyle = btn.dataset.style;
        generateComment(panel);
      });
    });

    // Event: Regenerate
    panel.querySelector('.gss-regen-btn').addEventListener('click', () => {
      if (panel.dataset.activeStyle) {
        generateComment(panel);
      }
    });

    // Event: Copy
    panel.querySelector('.gss-copy-btn').addEventListener('click', () => {
      const textarea = panel.querySelector('.gss-textarea');
      navigator.clipboard.writeText(textarea.value).then(() => {
        const copyBtn = panel.querySelector('.gss-copy-btn');
        copyBtn.textContent = 'Copied';
        setTimeout(() => { copyBtn.textContent = 'Copy'; }, 1500);
      });
    });

    // Event: Insert into LinkedIn comment box
    panel.querySelector('.gss-insert-btn').addEventListener('click', () => {
      const textarea = panel.querySelector('.gss-textarea');
      insertIntoCommentBox(postEl, textarea.value);
    });

    // Insert panel after the action bar
    actionBar.parentNode.insertBefore(panel, actionBar.nextSibling);
  }

  // ─── Reply Panel (for comments) ────────────────────────────────────

  function toggleReplyPanel(commentEl, replyBtn) {
    const existing = commentEl.querySelector('.gss-panel');
    if (existing) {
      existing.remove();
      return;
    }
    createReplyPanel(commentEl, replyBtn);
  }

  function createReplyPanel(commentEl, replyBtn) {
    const comment = extractCommentContent(commentEl);
    const post = findParentPostContent(commentEl);

    const panel = document.createElement('div');
    panel.className = 'gss-panel gss-panel-reply';
    panel.innerHTML = `
      <div class="gss-panel-header">
        <span class="gss-panel-title">GSS REPLY ASSIST</span>
        <button class="gss-close-btn">&times;</button>
      </div>
      <div class="gss-post-preview">${comment.author ? `<strong>${escapeHtml(comment.author)}</strong>: ` : ''}${escapeHtml((comment.text || '').substring(0, 150))}${(comment.text || '').length > 150 ? '...' : ''}</div>
      <div class="gss-styles">
        <button class="gss-style-btn" data-style="agree">Agree</button>
        <button class="gss-style-btn" data-style="addValue">Add Value</button>
        <button class="gss-style-btn" data-style="question">Question</button>
        <button class="gss-style-btn" data-style="challenge">Challenge</button>
        <button class="gss-style-btn" data-style="witty">Witty</button>
      </div>
      <div class="gss-loading">Generating...</div>
      <div class="gss-error"></div>
      <div class="gss-result">
        <textarea class="gss-textarea" placeholder="Your reply will appear here..."></textarea>
        <div class="gss-warning"></div>
        <div class="gss-actions">
          <button class="gss-action-btn primary gss-insert-btn">Insert</button>
          <button class="gss-action-btn secondary gss-copy-btn">Copy</button>
          <button class="gss-action-btn secondary gss-regen-btn">Regenerate</button>
        </div>
      </div>
    `;

    // Store data — includes both comment and parent post context
    panel.dataset.isReply = 'true';
    panel.dataset.commentAuthor = comment.author;
    panel.dataset.commentText = comment.text;
    panel.dataset.postAuthor = post.author;
    panel.dataset.postText = post.text;
    panel.dataset.activeStyle = '';

    // Event: Close
    panel.querySelector('.gss-close-btn').addEventListener('click', () => panel.remove());

    // Event: Style buttons
    panel.querySelectorAll('.gss-style-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        panel.querySelectorAll('.gss-style-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        panel.dataset.activeStyle = btn.dataset.style;
        generateComment(panel);
      });
    });

    // Event: Regenerate
    panel.querySelector('.gss-regen-btn').addEventListener('click', () => {
      if (panel.dataset.activeStyle) generateComment(panel);
    });

    // Event: Copy
    panel.querySelector('.gss-copy-btn').addEventListener('click', () => {
      const textarea = panel.querySelector('.gss-textarea');
      navigator.clipboard.writeText(textarea.value).then(() => {
        const copyBtn = panel.querySelector('.gss-copy-btn');
        copyBtn.textContent = 'Copied';
        setTimeout(() => { copyBtn.textContent = 'Copy'; }, 1500);
      });
    });

    // Event: Insert — click the Reply button first to open reply box, then insert
    panel.querySelector('.gss-insert-btn').addEventListener('click', () => {
      const textarea = panel.querySelector('.gss-textarea');
      // Click LinkedIn's Reply button to open the reply editor
      replyBtn.click();
      setTimeout(() => {
        // Find the most recently opened contenteditable (the reply box)
        const allEditable = document.querySelectorAll('div[contenteditable="true"]');
        const replyBox = allEditable[allEditable.length - 1];
        if (replyBox) {
          insertText(replyBox, textarea.value);
        } else {
          log('Could not find reply box');
        }
      }, 800);
    });

    // Insert panel at the bottom of the comment
    commentEl.appendChild(panel);
  }

  // ─── AI Generation ────────────────────────────────────────────────

  async function generateComment(panel) {
    const now = Date.now();
    if (now - lastRequestTime < COOLDOWN_MS) {
      showError(panel, `Please wait ${Math.ceil((COOLDOWN_MS - (now - lastRequestTime)) / 1000)}s`);
      return;
    }
    lastRequestTime = now;

    const style = panel.dataset.activeStyle;
    const isReply = panel.dataset.isReply === 'true';

    // Build the appropriate prompt based on whether this is a post comment or a reply
    let stylePrompt;
    if (isReply) {
      const commentText = panel.dataset.commentText;
      const commentAuthor = panel.dataset.commentAuthor;
      const postAuthor = panel.dataset.postAuthor;
      const postText = panel.dataset.postText;

      if (!commentText) {
        showError(panel, 'Could not read comment content.');
        return;
      }

      stylePrompt = window.GSS_REPLY_PROMPTS[style]
        .replace('{commentAuthor}', commentAuthor || 'Someone')
        .replace('{commentText}', (commentText || '').substring(0, 2000))
        .replace('{postAuthor}', postAuthor || 'Someone')
        .replace('{postText}', (postText || '').substring(0, 1500));
    } else {
      const author = panel.dataset.author;
      const postText = panel.dataset.postText;

      if (!postText) {
        showError(panel, 'Could not read post content. Try refreshing the page.');
        return;
      }

      stylePrompt = window.GSS_STYLE_PROMPTS[style]
        .replace('{author}', author || 'Someone')
        .replace('{postText}', (postText || '').substring(0, 3000));
    }

    // Show loading
    showLoading(panel, true);
    hideError(panel);
    hideResult(panel);

    try {
      const response = await chrome.runtime.sendMessage({
        action: 'generate',
        author: isReply ? panel.dataset.commentAuthor : panel.dataset.author,
        postText: isReply ? panel.dataset.commentText : panel.dataset.postText,
        style,
        systemPrompt: window.GSS_SYSTEM_PROMPT,
        stylePrompt: stylePrompt
      });

      showLoading(panel, false);

      if (response.error) {
        showError(panel, response.error);
        return;
      }

      const comment = response.comment;
      showResult(panel, comment);
      checkBannedWords(panel, comment);

    } catch (err) {
      showLoading(panel, false);
      showError(panel, err.message || 'Failed to generate comment');
    }
  }

  function checkBannedWords(panel, text) {
    const lower = text.toLowerCase();
    const found = window.GSS_BANNED_WORDS.filter(word => {
      const regex = new RegExp(`\\b${word}\\b`, 'i');
      return regex.test(lower);
    });

    const warningEl = panel.querySelector('.gss-warning');
    if (found.length > 0) {
      warningEl.textContent = `Banned word detected: ${found.join(', ')}. Edit before posting.`;
      warningEl.classList.add('visible');
    } else {
      warningEl.classList.remove('visible');
    }
  }

  // ─── UI Helpers ───────────────────────────────────────────────────

  function showLoading(panel, show) {
    panel.querySelector('.gss-loading').classList.toggle('visible', show);
  }

  function showError(panel, msg) {
    const el = panel.querySelector('.gss-error');
    el.textContent = msg;
    el.classList.add('visible');
  }

  function hideError(panel) {
    panel.querySelector('.gss-error').classList.remove('visible');
  }

  function showResult(panel, text) {
    const resultEl = panel.querySelector('.gss-result');
    const textarea = panel.querySelector('.gss-textarea');
    textarea.value = text;
    resultEl.classList.add('visible');
  }

  function hideResult(panel) {
    panel.querySelector('.gss-result').classList.remove('visible');
  }

  // ─── Comment Box Insertion ────────────────────────────────────────

  function insertIntoCommentBox(postEl, commentText) {
    if (!commentText) return;

    // Find and click the Comment button to open the comment box
    const allButtons = postEl.querySelectorAll('button');
    let commentBtn = null;
    allButtons.forEach(btn => {
      const label = btn.getAttribute('aria-label') || '';
      const text = btn.innerText || '';
      if (/comment/i.test(label) || /^comment$/i.test(text.trim())) {
        commentBtn = btn;
      }
    });
    if (commentBtn) commentBtn.click();

    // Wait for comment box to render, then insert
    setTimeout(() => {
      // Find the contenteditable comment editor
      let commentBox = postEl.querySelector(
        'div[role="textbox"][contenteditable="true"], ' +
        '.ql-editor[contenteditable="true"], ' +
        'div[contenteditable="true"][aria-label*="comment" i], ' +
        'div[contenteditable="true"][aria-label*="Add a comment" i]'
      );

      // Broader fallback: last contenteditable on the page
      if (!commentBox) {
        const allEditable = document.querySelectorAll('div[contenteditable="true"]');
        commentBox = allEditable[allEditable.length - 1];
      }

      if (!commentBox) {
        log('Could not find comment box');
        return;
      }

      insertText(commentBox, commentText);
    }, 800);
  }

  function insertText(editorEl, text) {
    editorEl.focus();

    // Try execCommand first (most compatible with LinkedIn's editor)
    try {
      // Select all existing content
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(editorEl);
      selection.removeAllRanges();
      selection.addRange(range);

      // Insert the text
      document.execCommand('insertText', false, text);
    } catch (e) {
      // Fallback: set innerHTML directly
      editorEl.innerHTML = `<p>${escapeHtml(text)}</p>`;
    }

    // Dispatch events so LinkedIn's internal state updates
    editorEl.dispatchEvent(new Event('input', { bubbles: true }));
    editorEl.dispatchEvent(new Event('change', { bubbles: true }));
    log('Inserted comment into editor');
  }

  function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

  // ─── Main: Scan + Observe ─────────────────────────────────────────

  function processAllPosts() {
    // Inject on posts
    const bars = findActionBars();
    let injectedPosts = 0;
    bars.forEach(({ actionBar }) => {
      if (!actionBar.querySelector('.gss-trigger-btn')) {
        injectButton(actionBar);
        injectedPosts++;
      }
    });
    if (injectedPosts > 0) log(`Injected ${injectedPosts} new post buttons (${bars.length} total posts)`);

    // Inject on comments
    const comments = findComments();
    let injectedComments = 0;
    comments.forEach(({ commentEl, replyBtn }) => {
      if (!commentEl.dataset.gssCommentProcessed) {
        injectCommentButton(commentEl, replyBtn);
        injectedComments++;
      }
    });
    if (injectedComments > 0) log(`Injected ${injectedComments} new comment buttons (${comments.length} total comments)`);
  }

  // Wait for LinkedIn's SPA to fully render
  function init() {
    log('Initializing...');
    // Initial scan with delay (LinkedIn loads content async)
    setTimeout(processAllPosts, 1500);
    setTimeout(processAllPosts, 3000);
    setTimeout(processAllPosts, 5000);

    // Watch for new posts (infinite scroll, SPA navigation)
    let debounceTimer = null;
    const observer = new MutationObserver(() => {
      if (debounceTimer) clearTimeout(debounceTimer);
      debounceTimer = setTimeout(processAllPosts, 500);
    });

    observer.observe(document.body, { childList: true, subtree: true });
    log('Observer started');
  }

  // Start when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

})();

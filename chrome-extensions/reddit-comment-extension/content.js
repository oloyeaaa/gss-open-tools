// GSS Reddit Comment Assist — Content Script
// Detects Reddit posts and comments, injects GSS trigger button, shows comment panel
//
// Reddit uses a Shreddit web component architecture. Posts are <shreddit-post> elements,
// comments are <shreddit-comment> elements. This is more stable than LinkedIn's DOM.

(function () {
  'use strict';

  const DEBUG = true;
  function log(...args) { if (DEBUG) console.log('[GSS]', ...args); }

  let lastRequestTime = 0;
  const COOLDOWN_MS = 3000;

  // ── Subreddit Detection ──────────────────────────────────────────

  function getSubreddit() {
    const match = window.location.pathname.match(/\/r\/([^/]+)/);
    return match ? match[1] : 'unknown';
  }

  // ── Post Detection ───────────────────────────────────────────────

  function findPosts() {
    const posts = [];

    // New Reddit: <shreddit-post> custom elements
    document.querySelectorAll('shreddit-post').forEach(post => {
      posts.push({
        el: post,
        title: post.getAttribute('post-title') || '',
        author: post.getAttribute('author') || '',
        permalink: post.getAttribute('permalink') || '',
        contentText: extractPostText(post)
      });
    });

    // Fallback: article elements or div[data-testid="post-container"]
    if (posts.length === 0) {
      document.querySelectorAll('div[data-testid="post-container"], article').forEach(el => {
        const titleEl = el.querySelector('h1, h3, [data-testid="post-title"]');
        const authorEl = el.querySelector('a[href*="/user/"]');
        posts.push({
          el,
          title: titleEl?.innerText?.trim() || '',
          author: authorEl?.innerText?.replace('u/', '').trim() || '',
          permalink: '',
          contentText: extractPostText(el)
        });
      });
    }

    return posts;
  }

  function extractPostText(postEl) {
    // Try shreddit text-body first
    const textBody = postEl.querySelector('[slot="text-body"], [data-test-id="post-content"], .RichTextJSON-root, .md');
    if (textBody) {
      const text = textBody.innerText?.trim();
      if (text && text.length > 10) return text;
    }

    // For link/image posts, the title IS the content
    // Try to get any paragraph or div text within the post
    const candidates = [];
    postEl.querySelectorAll('p, div[id*="post-rtjson"]').forEach(el => {
      const t = el.innerText?.trim();
      if (t && t.length > 20 && t.length < 5000) {
        candidates.push(t);
      }
    });

    if (candidates.length > 0) {
      candidates.sort((a, b) => b.length - a.length);
      return candidates[0];
    }

    return '';
  }

  // ── Comment Detection ────────────────────────────────────────────

  function findComments() {
    const comments = [];

    // New Reddit: <shreddit-comment> custom elements
    document.querySelectorAll('shreddit-comment').forEach(comment => {
      const author = comment.getAttribute('author') || '';
      const textEl = comment.querySelector('[slot="comment"], .md, .RichTextJSON-root, div[data-testid="comment"]');
      const text = textEl?.innerText?.trim() || '';

      if (text.length > 5) {
        comments.push({ el: comment, author, text });
      }
    });

    // Fallback: div[data-testid="comment"]
    if (comments.length === 0) {
      document.querySelectorAll('div[data-testid="comment"]').forEach(el => {
        const authorEl = el.querySelector('a[href*="/user/"]');
        const textEl = el.querySelector('.md, .RichTextJSON-root, p');
        comments.push({
          el,
          author: authorEl?.innerText?.replace('u/', '').trim() || '',
          text: textEl?.innerText?.trim() || ''
        });
      });
    }

    return comments;
  }

  // ── Get Parent Post Context (for comment replies) ────────────────

  function getPostContext() {
    // On a post page, the main post is usually the first shreddit-post
    const post = document.querySelector('shreddit-post');
    if (post) {
      return {
        title: post.getAttribute('post-title') || '',
        author: post.getAttribute('author') || '',
        text: extractPostText(post)
      };
    }

    // Fallback
    const titleEl = document.querySelector('h1, [data-testid="post-title"]');
    const authorEl = document.querySelector('a[href*="/user/"]');
    return {
      title: titleEl?.innerText?.trim() || '',
      author: authorEl?.innerText?.replace('u/', '').trim() || '',
      text: ''
    };
  }

  // ── Button Injection ─────────────────────────────────────────────

  function injectPostButton(post) {
    if (post.el.dataset.gssProcessed) return;
    post.el.dataset.gssProcessed = 'true';

    // Find the action bar (upvote/comment/share buttons area)
    const actionBar = post.el.querySelector(
      'shreddit-post-overflow-menu, [slot="credit-bar"], ' +
      'div[data-test-id="post-footer"], ' +
      'div[class*="flat-list"], ' +
      '.action-bar'
    )?.parentElement || post.el;

    // Try to find a more specific action area
    const shareBtn = post.el.querySelector('button[aria-label*="hare"], shreddit-post-share-button');
    const targetParent = shareBtn?.parentElement || actionBar;

    const btn = document.createElement('button');
    btn.className = 'gss-trigger-btn';
    btn.textContent = 'GSS';
    btn.title = 'GSS Comment Assist';
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      togglePostPanel(post, targetParent);
    });

    targetParent.appendChild(btn);
    log(`Injected GSS button on post: "${post.title.substring(0, 40)}..."`);
  }

  function injectCommentButton(comment) {
    if (comment.el.dataset.gssCommentProcessed) return;
    comment.el.dataset.gssCommentProcessed = 'true';

    // Find comment action area (reply/share buttons)
    const replyBtn = comment.el.querySelector(
      'button[aria-label*="eply"], ' +
      'button[data-testid="comment-reply-button"], ' +
      'shreddit-comment-action-row button'
    );

    const actionRow = replyBtn?.parentElement ||
      comment.el.querySelector('shreddit-comment-action-row, div[class*="flat-list"]') ||
      comment.el;

    const btn = document.createElement('button');
    btn.className = 'gss-trigger-btn gss-trigger-btn-comment';
    btn.textContent = 'GSS';
    btn.title = 'GSS Reply Assist';
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      toggleCommentPanel(comment, actionRow);
    });

    actionRow.appendChild(btn);
    log(`Injected GSS button on comment by u/${comment.author}`);
  }

  // ── Post Comment Panel ───────────────────────────────────────────

  function togglePostPanel(post, actionBar) {
    const existing = post.el.querySelector('.gss-panel');
    if (existing) { existing.remove(); return; }
    createPostPanel(post, actionBar);
  }

  function createPostPanel(post, actionBar) {
    const subreddit = getSubreddit();

    const panel = document.createElement('div');
    panel.className = 'gss-panel';
    panel.innerHTML = `
      <div class="gss-panel-header">
        <span class="gss-panel-title">GSS COMMENT ASSIST</span>
        <span class="gss-panel-sub">r/${escapeHtml(subreddit)}</span>
        <button class="gss-close-btn">&times;</button>
      </div>
      <div class="gss-post-preview"><strong>${escapeHtml(post.author)}</strong>: ${escapeHtml((post.title || '').substring(0, 120))}${(post.title || '').length > 120 ? '...' : ''}</div>
      <div class="gss-styles">
        <button class="gss-style-btn" data-style="helpful">Helpful</button>
        <button class="gss-style-btn" data-style="experience">Experience</button>
        <button class="gss-style-btn" data-style="question">Question</button>
        <button class="gss-style-btn" data-style="challenge">Challenge</button>
        <button class="gss-style-btn" data-style="detailed">Detailed</button>
      </div>
      <div class="gss-loading">Generating...</div>
      <div class="gss-error"></div>
      <div class="gss-result">
        <textarea class="gss-textarea" placeholder="Your comment will appear here..."></textarea>
        <div class="gss-warning"></div>
        <div class="gss-actions">
          <button class="gss-action-btn primary gss-copy-btn">Copy</button>
          <button class="gss-action-btn secondary gss-regen-btn">Regenerate</button>
        </div>
      </div>
    `;

    // Store data
    panel.dataset.subreddit = subreddit;
    panel.dataset.title = post.title;
    panel.dataset.author = post.author;
    panel.dataset.postText = post.contentText || post.title;
    panel.dataset.activeStyle = '';

    // Events
    panel.querySelector('.gss-close-btn').addEventListener('click', () => panel.remove());

    panel.querySelectorAll('.gss-style-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        panel.querySelectorAll('.gss-style-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        panel.dataset.activeStyle = btn.dataset.style;
        generateComment(panel);
      });
    });

    panel.querySelector('.gss-regen-btn').addEventListener('click', () => {
      if (panel.dataset.activeStyle) generateComment(panel);
    });

    panel.querySelector('.gss-copy-btn').addEventListener('click', () => {
      const textarea = panel.querySelector('.gss-textarea');
      navigator.clipboard.writeText(textarea.value).then(() => {
        const copyBtn = panel.querySelector('.gss-copy-btn');
        copyBtn.textContent = 'Copied';
        setTimeout(() => { copyBtn.textContent = 'Copy'; }, 1500);
      });
    });

    // Insert after action bar
    actionBar.parentNode.insertBefore(panel, actionBar.nextSibling);
  }

  // ── Comment Reply Panel ──────────────────────────────────────────

  function toggleCommentPanel(comment, actionRow) {
    const existing = comment.el.querySelector('.gss-panel');
    if (existing) { existing.remove(); return; }
    createCommentPanel(comment, actionRow);
  }

  function createCommentPanel(comment, actionRow) {
    const subreddit = getSubreddit();
    const post = getPostContext();

    const panel = document.createElement('div');
    panel.className = 'gss-panel gss-panel-reply';
    panel.innerHTML = `
      <div class="gss-panel-header">
        <span class="gss-panel-title">GSS REPLY ASSIST</span>
        <span class="gss-panel-sub">r/${escapeHtml(subreddit)}</span>
        <button class="gss-close-btn">&times;</button>
      </div>
      <div class="gss-post-preview"><strong>u/${escapeHtml(comment.author)}</strong>: ${escapeHtml((comment.text || '').substring(0, 150))}${(comment.text || '').length > 150 ? '...' : ''}</div>
      <div class="gss-styles">
        <button class="gss-style-btn" data-style="helpful">Helpful</button>
        <button class="gss-style-btn" data-style="experience">Experience</button>
        <button class="gss-style-btn" data-style="question">Question</button>
        <button class="gss-style-btn" data-style="challenge">Challenge</button>
        <button class="gss-style-btn" data-style="detailed">Detailed</button>
      </div>
      <div class="gss-loading">Generating...</div>
      <div class="gss-error"></div>
      <div class="gss-result">
        <textarea class="gss-textarea" placeholder="Your reply will appear here..."></textarea>
        <div class="gss-warning"></div>
        <div class="gss-actions">
          <button class="gss-action-btn primary gss-copy-btn">Copy</button>
          <button class="gss-action-btn secondary gss-regen-btn">Regenerate</button>
        </div>
      </div>
    `;

    // Store data
    panel.dataset.isReply = 'true';
    panel.dataset.subreddit = subreddit;
    panel.dataset.title = post.title;
    panel.dataset.postAuthor = post.author;
    panel.dataset.postText = post.text || post.title;
    panel.dataset.commentAuthor = comment.author;
    panel.dataset.commentText = comment.text;
    panel.dataset.activeStyle = '';

    // Events
    panel.querySelector('.gss-close-btn').addEventListener('click', () => panel.remove());

    panel.querySelectorAll('.gss-style-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        panel.querySelectorAll('.gss-style-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        panel.dataset.activeStyle = btn.dataset.style;
        generateComment(panel);
      });
    });

    panel.querySelector('.gss-regen-btn').addEventListener('click', () => {
      if (panel.dataset.activeStyle) generateComment(panel);
    });

    panel.querySelector('.gss-copy-btn').addEventListener('click', () => {
      const textarea = panel.querySelector('.gss-textarea');
      navigator.clipboard.writeText(textarea.value).then(() => {
        const copyBtn = panel.querySelector('.gss-copy-btn');
        copyBtn.textContent = 'Copied';
        setTimeout(() => { copyBtn.textContent = 'Copy'; }, 1500);
      });
    });

    // Insert after action row
    actionRow.parentNode.insertBefore(panel, actionRow.nextSibling);
  }

  // ── AI Generation ──────────────────────────────────────────────

  async function generateComment(panel) {
    const now = Date.now();
    if (now - lastRequestTime < COOLDOWN_MS) {
      showError(panel, `Please wait ${Math.ceil((COOLDOWN_MS - (now - lastRequestTime)) / 1000)}s`);
      return;
    }
    lastRequestTime = now;

    const style = panel.dataset.activeStyle;
    const isReply = panel.dataset.isReply === 'true';

    let stylePrompt;
    if (isReply) {
      const commentText = panel.dataset.commentText;
      if (!commentText) {
        showError(panel, 'Could not read comment content.');
        return;
      }

      stylePrompt = (window.GSS_REPLY_PROMPTS || GSS_REPLY_PROMPTS)[style]
        .replace('{subreddit}', panel.dataset.subreddit || 'unknown')
        .replace('{title}', panel.dataset.title || '')
        .replace('{postAuthor}', panel.dataset.postAuthor || 'OP')
        .replace('{postText}', (panel.dataset.postText || '').substring(0, 1500))
        .replace('{commentAuthor}', panel.dataset.commentAuthor || 'Someone')
        .replace('{commentText}', (commentText || '').substring(0, 2000));
    } else {
      const postText = panel.dataset.postText;
      if (!postText && !panel.dataset.title) {
        showError(panel, 'Could not read post content. Try refreshing.');
        return;
      }

      stylePrompt = (window.GSS_STYLE_PROMPTS || GSS_STYLE_PROMPTS)[style]
        .replace('{subreddit}', panel.dataset.subreddit || 'unknown')
        .replace('{title}', panel.dataset.title || '')
        .replace('{author}', panel.dataset.author || 'OP')
        .replace('{postText}', (postText || panel.dataset.title || '').substring(0, 3000));
    }

    showLoading(panel, true);
    hideError(panel);
    hideResult(panel);

    try {
      const response = await chrome.runtime.sendMessage({
        action: 'generate',
        author: isReply ? panel.dataset.commentAuthor : panel.dataset.author,
        postText: isReply ? panel.dataset.commentText : panel.dataset.postText,
        style,
        systemPrompt: (window.GSS_SYSTEM_PROMPT || GSS_SYSTEM_PROMPT),
        stylePrompt: stylePrompt
      });

      showLoading(panel, false);

      if (response.error) {
        showError(panel, response.error);
        return;
      }

      showResult(panel, response.comment);
      checkBannedWords(panel, response.comment);

    } catch (err) {
      showLoading(panel, false);
      showError(panel, err.message || 'Failed to generate comment');
    }
  }

  function checkBannedWords(panel, text) {
    const lower = text.toLowerCase();
    const found = (window.GSS_BANNED_WORDS || GSS_BANNED_WORDS).filter(word => {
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

  // ── UI Helpers ─────────────────────────────────────────────────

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

  function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

  // ── Main: Scan + Observe ───────────────────────────────────────

  function processAll() {
    // Inject on posts
    const posts = findPosts();
    let injectedPosts = 0;
    posts.forEach(post => {
      if (!post.el.dataset.gssProcessed) {
        injectPostButton(post);
        injectedPosts++;
      }
    });
    if (injectedPosts > 0) log(`Injected ${injectedPosts} post buttons (${posts.length} total)`);

    // Inject on comments
    const comments = findComments();
    let injectedComments = 0;
    comments.forEach(comment => {
      if (!comment.el.dataset.gssCommentProcessed) {
        injectCommentButton(comment);
        injectedComments++;
      }
    });
    if (injectedComments > 0) log(`Injected ${injectedComments} comment buttons (${comments.length} total)`);
  }

  function init() {
    log('Initializing Reddit Comment Assist...');
    setTimeout(processAll, 1500);
    setTimeout(processAll, 3000);
    setTimeout(processAll, 5000);

    // Watch for new content (infinite scroll, SPA navigation)
    let debounceTimer = null;
    const observer = new MutationObserver(() => {
      if (debounceTimer) clearTimeout(debounceTimer);
      debounceTimer = setTimeout(processAll, 500);
    });

    observer.observe(document.body, { childList: true, subtree: true });
    log('Observer started');
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

})();

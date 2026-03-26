// GSS LinkedIn Comment Assist — Options Page

document.addEventListener('DOMContentLoaded', () => {
  // Load saved settings
  chrome.storage.sync.get(['provider', 'claudeKey', 'openaiKey'], (config) => {
    if (config.provider) {
      document.querySelector(`input[value="${config.provider}"]`).checked = true;
    }
    if (config.openaiKey) {
      document.getElementById('openaiKey').value = config.openaiKey;
    }
    if (config.claudeKey) {
      document.getElementById('claudeKey').value = config.claudeKey;
    }
  });

  // Save settings
  document.getElementById('saveBtn').addEventListener('click', () => {
    const provider = document.querySelector('input[name="provider"]:checked').value;
    const openaiKey = document.getElementById('openaiKey').value.trim();
    const claudeKey = document.getElementById('claudeKey').value.trim();

    const statusEl = document.getElementById('status');

    // Validate at least one key is provided
    if (!openaiKey && !claudeKey) {
      statusEl.textContent = 'Enter at least one API key';
      statusEl.className = 'status error';
      return;
    }

    // Validate selected provider has a key
    if (provider === 'openai' && !openaiKey) {
      statusEl.textContent = 'OpenAI selected but no key provided';
      statusEl.className = 'status error';
      return;
    }
    if (provider === 'claude' && !claudeKey) {
      statusEl.textContent = 'Claude selected but no key provided';
      statusEl.className = 'status error';
      return;
    }

    chrome.storage.sync.set({ provider, openaiKey, claudeKey }, () => {
      statusEl.textContent = 'Saved';
      statusEl.className = 'status saved';
      setTimeout(() => { statusEl.textContent = ''; }, 2000);
    });
  });
});

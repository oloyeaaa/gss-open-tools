// GSS LinkedIn Comment Assist — Service Worker
// Handles AI API calls (Claude + OpenAI)

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'generate') {
    handleGenerate(request).then(sendResponse).catch(err => {
      sendResponse({ error: err.message || 'Generation failed' });
    });
    return true; // Keep message channel open for async response
  }
});

async function handleGenerate({ author, postText, style, systemPrompt, stylePrompt }) {
  const config = await chrome.storage.sync.get(['provider', 'claudeKey', 'openaiKey']);

  // stylePrompt arrives pre-formatted from content.js (placeholders already replaced)
  const formattedPrompt = stylePrompt;

  // Try primary provider first, fallback to secondary
  const providers = buildProviderOrder(config);

  if (providers.length === 0) {
    return { error: 'No API key configured. Click the GSS extension icon to add one.' };
  }

  let lastError = null;
  for (const provider of providers) {
    try {
      const comment = await callProvider(provider, systemPrompt, formattedPrompt);
      return { comment };
    } catch (err) {
      lastError = err;
      console.warn(`[GSS] ${provider.name} failed:`, err.message);
    }
  }

  return { error: lastError?.message || 'All providers failed' };
}

function buildProviderOrder(config) {
  const providers = [];
  const primary = config.provider || 'openai';

  if (primary === 'claude' && config.claudeKey) {
    providers.push({ name: 'Claude', type: 'claude', key: config.claudeKey });
  }
  if (primary === 'openai' && config.openaiKey) {
    providers.push({ name: 'OpenAI', type: 'openai', key: config.openaiKey });
  }
  // Add fallback
  if (primary !== 'claude' && config.claudeKey) {
    providers.push({ name: 'Claude', type: 'claude', key: config.claudeKey });
  }
  if (primary !== 'openai' && config.openaiKey) {
    providers.push({ name: 'OpenAI', type: 'openai', key: config.openaiKey });
  }

  return providers;
}

async function callProvider(provider, systemPrompt, userPrompt) {
  if (provider.type === 'claude') {
    return await callClaude(provider.key, systemPrompt, userPrompt);
  } else {
    return await callOpenAI(provider.key, systemPrompt, userPrompt);
  }
}

async function callClaude(apiKey, systemPrompt, userPrompt) {
  const response = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'x-api-key': apiKey,
      'anthropic-version': '2023-06-01',
      'anthropic-dangerous-direct-browser-access': 'true'
    },
    body: JSON.stringify({
      model: 'claude-haiku-4-5-20251001',
      max_tokens: 300,
      system: systemPrompt,
      messages: [{ role: 'user', content: userPrompt }]
    })
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.error?.message || `Claude API error ${response.status}`);
  }

  const data = await response.json();
  return data.content[0].text;
}

async function callOpenAI(apiKey, systemPrompt, userPrompt) {
  const response = await fetch('https://api.openai.com/v1/chat/completions', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${apiKey}`
    },
    body: JSON.stringify({
      model: 'gpt-4o-mini',
      max_tokens: 300,
      messages: [
        { role: 'system', content: systemPrompt },
        { role: 'user', content: userPrompt }
      ]
    })
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.error?.message || `OpenAI API error ${response.status}`);
  }

  const data = await response.json();
  return data.choices[0].message.content;
}

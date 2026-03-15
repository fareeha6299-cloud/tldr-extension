// background.js - debug version (paste exactly)
console.log("TLDR background.js loaded - debug version");

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  try {
    console.log('Background received message:', msg);
  } catch(e) {
    console.error('Background: error logging message', e);
  }

  if (msg && msg.action === 'SUMMARIZE') {
    (async () => {
      try {
        console.log('Background: about to POST to server...', msg.payload ? ("payload length: " + (msg.payload.text||'').length) : 'no payload');

        // try both hostnames if localhost fails
        const urls = ['http://localhost:8000/api/summarize', 'http://127.0.0.1:8000/api/summarize'];
        let response = null;
        let lastError = null;

        for (const url of urls) {
          try {
            console.log('Background: trying url', url);
            const res = await fetch(url, {
              method: 'POST',
              headers: {'Content-Type': 'application/json'},
              body: JSON.stringify(msg.payload),
            });
            console.log('Background: fetch status for', url, '=', res.status);
            const text = await res.text();
            let data;
            try { data = JSON.parse(text); } catch(e){ data = text; }
            console.log('Background: server response for', url, ':', data);
            response = { ok: res.ok, status: res.status, data };
            break;
          } catch (err) {
            console.error('Background: fetch error for', url, err);
            lastError = err;
          }
        }

        if (!response) {
          sendResponse({ ok: false, error: String(lastError || 'no response') });
        } else {
          sendResponse({ ok: response.ok, result: response.data, status: response.status });
        }
      } catch (err) {
        console.error('Background: unexpected error', err);
        sendResponse({ ok: false, error: String(err) });
      }
    })();
    // keep sendResponse valid for async response
    return true;
  }
});
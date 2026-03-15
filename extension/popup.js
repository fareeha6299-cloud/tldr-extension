// popup.js - corrected, safe version (no template-literals inside strings)
document.addEventListener('DOMContentLoaded', () => {
  const btn = document.getElementById('summarizeBtn');
  const status = document.getElementById('status');
  const summaryEl = document.getElementById('summary');

  console.log('popup.js loaded (safe version)');

  if (!btn) {
    console.error('popup.js: summarizeBtn not found');
    return;
  }

  btn.addEventListener('click', async () => {
    console.log('popup: Summarize clicked');
    status.innerText = 'Extracting text...';
    summaryEl.innerText = '';

    // get active tab
    let tabs;
    try {
      tabs = await chrome.tabs.query({ active: true, currentWindow: true });
    } catch (e) {
      console.error('popup: chrome.tabs.query failed', e);
      status.innerText = 'Error: cannot get active tab';
      return;
    }
    const tab = tabs && tabs[0];
    console.log('popup: active tab id', tab && tab.id);

    // ask content script to extract page text
    try {
      chrome.tabs.sendMessage(tab.id, { action: 'EXTRACT_TEXT' }, (resp) => {
        console.log('popup: response from content script', resp);
        if (!resp || !resp.text) {
          status.innerText = 'No article text found on this page.';
          return;
        }

        status.innerText = 'Sending to background...';

        // send to background to call server
        chrome.runtime.sendMessage({ action: 'SUMMARIZE', payload: { text: resp.text } }, (r) => {
          console.log('popup: response from background', r);
          if (!r) {
            status.innerText = 'No response from background.';
            return;
          }
          if (!r.ok) {
            status.innerText = 'Error: ' + (r.error || 'unknown');
            return;
          }

          status.innerText = 'Done';

          // r.result can contain summary or be the summary directly
          let payload = r.result;
          if (payload && payload.summary) payload = payload.summary;

          if (!payload) {
            summaryEl.innerText = 'No summary returned.';
            return;
          }

          // if the summary is a plain string
          if (typeof payload === 'string') {
            summaryEl.innerText = payload;
            return;
          }

          // if the summary is an object { tldr, bullets, summary_text }
          if (typeof payload === 'object') {
            let text = '';

            if (payload.tldr) {
              text += 'TL;DR: ' + payload.tldr + '\n\n';
            }

            if (payload.summary_text) {
              text += payload.summary_text + '\n\n';
            }

            if (payload.bullets && Array.isArray(payload.bullets) && payload.bullets.length > 0) {
              text += 'Key points:\n';
              for (let i = 0; i < payload.bullets.length; i++) {
                text += (i + 1) + '. ' + payload.bullets[i] + '\n';
              }
            }

            // fallback if nothing assembled
            if (!text) text = JSON.stringify(payload, null, 2);

            // show text in popup
            summaryEl.innerText = text;
            return;
          }

          // final fallback
          summaryEl.innerText = JSON.stringify(r.result, null, 2);
        });
      });
    } catch (err) {
      console.error('popup: sendMessage to content script failed', err);
      status.innerText = 'Error contacting content script';
    }
  });
});
document.getElementById('copyBtn').addEventListener('click', () => {
  const summary = document.getElementById('summary').innerText;
  navigator.clipboard.writeText(summary);
  alert('Summary copied to clipboard!');
});
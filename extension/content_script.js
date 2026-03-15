// content_script.js
console.log('TLDR content_script loaded');

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  console.log('content_script got message', msg);
  if (msg && msg.action === 'EXTRACT_TEXT') {
    let text = '';
    const article = document.querySelector('article');
    if (article) text = article.innerText;
    if (!text && document.body) text = document.body.innerText || '';
    text = (text || '').trim();
    console.log('content_script extracted length =', text.length);
    sendResponse({ text });
  }
});
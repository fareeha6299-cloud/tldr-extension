 # server.py - simple local extractive summarizer (no external API, no billing)
from fastapi import FastAPI
from pydantic import BaseModel
import re
import heapq

app = FastAPI()

class Req(BaseModel):
    text: str
    style: str = "concise"

def split_into_sentences(text):
    # naive sentence splitter - works reasonably well for English articles
    text = text.replace('\n', ' ').strip()
    # keep abbreviations simple; split on period/question/exclamation followed by space + capital
    sentences = re.split(r'(?<=[\.\?\!])\s+', text)
    # filter very short sentences
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    return sentences

def score_sentences(sentences):
    # compute word frequency
    freq = {}
    for s in sentences:
        words = re.findall(r'\w+', s.lower())
        for w in words:
            if len(w) <= 2:  # skip tiny words
                continue
            freq[w] = freq.get(w, 0) + 1
    if not freq:
        return {i:0 for i in range(len(sentences))}
    # normalize frequencies (optional)
    maxf = max(freq.values())
    for k in list(freq.keys()):
        freq[k] = freq[k] / maxf
    # score sentences by sum of word frequencies
    scores = {}
    for i, s in enumerate(sentences):
        words = re.findall(r'\w+', s.lower())
        score = 0.0
        for w in words:
            score += freq.get(w, 0)
        # penalize very long sentences slightly (so we don't always pick the longest)
        score = score / (1 + 0.01 * len(s))
        scores[i] = score
    return scores

def make_summary(text, max_sentences=3):
    sentences = split_into_sentences(text)
    if not sentences:
        return "No summary available (page has too little extractable text)."
    scores = score_sentences(sentences)
    # pick top sentence indices
    topn = heapq.nlargest(min(max_sentences, len(sentences)), scores, key=scores.get)
    topn_sorted = sorted(topn)  # keep original order for readability
    summary = ' '.join([sentences[i] for i in topn_sorted])
    # create a short tldr (first sentence of summary)
    tldr = summary.split('. ')[0].strip()
    if not tldr.endswith('.'):
        tldr += '.'
    bullets = []
    for s in topn_sorted:
        sent = sentences[s].strip()
        if sent != tldr:
            bullets.append(sent)
    return {"tldr": tldr, "bullets": bullets, "summary_text": summary}

class Resp(BaseModel):
    summary: dict

@app.post("/api/summarize", response_model=Resp)
async def summarize(req: Req):
    text = (req.text or "").strip()
    if not text:
        return {"summary": {"tldr":"", "bullets":[], "summary_text":""}}
    # Limit the text length to something reasonable for speed
    max_chars = 20000
    if len(text) > max_chars:
        text = text[:max_chars]
    summary = make_summary(text, max_sentences=3)
    return {"summary": summary} # server.py - simple local extractive summarizer (no external API, no billing)
from fastapi import FastAPI
from pydantic import BaseModel
import re
import heapq

app = FastAPI()

class Req(BaseModel):
    text: str
    style: str = "concise"

def split_into_sentences(text):
    # naive sentence splitter - works reasonably well for English articles
    text = text.replace('\n', ' ').strip()
    # keep abbreviations simple; split on period/question/exclamation followed by space + capital
    sentences = re.split(r'(?<=[\.\?\!])\s+', text)
    # filter very short sentences
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    return sentences

def score_sentences(sentences):
    # compute word frequency
    freq = {}
    for s in sentences:
        words = re.findall(r'\w+', s.lower())
        for w in words:
            if len(w) <= 2:  # skip tiny words
                continue
            freq[w] = freq.get(w, 0) + 1
    if not freq:
        return {i:0 for i in range(len(sentences))}
    # normalize frequencies (optional)
    maxf = max(freq.values())
    for k in list(freq.keys()):
        freq[k] = freq[k] / maxf
    # score sentences by sum of word frequencies
    scores = {}
    for i, s in enumerate(sentences):
        words = re.findall(r'\w+', s.lower())
        score = 0.0
        for w in words:
            score += freq.get(w, 0)
        # penalize very long sentences slightly (so we don't always pick the longest)
        score = score / (1 + 0.01 * len(s))
        scores[i] = score
    return scores

def make_summary(text, max_sentences=3):
    sentences = split_into_sentences(text)
    if not sentences:
        return "No summary available (page has too little extractable text)."
    scores = score_sentences(sentences)
    # pick top sentence indices
    topn = heapq.nlargest(min(max_sentences, len(sentences)), scores, key=scores.get)
    topn_sorted = sorted(topn)  # keep original order for readability
    summary = ' '.join([sentences[i] for i in topn_sorted])
    # create a short tldr (first sentence of summary)
    tldr = summary.split('. ')[0].strip()
    if not tldr.endswith('.'):
        tldr += '.'
    bullets = []
    for s in topn_sorted:
        sentences[s] = sentences[s].strip()
        bullets.append(sentences[s])
    return {"tldr": tldr, "bullets": bullets, "summary_text": summary}

class Resp(BaseModel):
    summary: dict

@app.post("/api/summarize", response_model=Resp)
async def summarize(req: Req):
    text = (req.text or "").strip()
    if not text:
        return {"summary": {"tldr":"", "bullets":[], "summary_text":""}}
    # Limit the text length to something reasonable for speed
    max_chars = 20000
    if len(text) > max_chars:
        text = text[:max_chars]
    summary = make_summary(text, max_sentences=3)
    return {"summary": summary}
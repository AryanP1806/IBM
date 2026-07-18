# FitAI — IBM watsonx Workshop

This repo contains a small hands-on IBM watsonx workshop/demo that shows how to run a local FitAI fitness agent in your browser. The demo includes a tiny local proxy (to add CORS headers and forward IBM API requests) and two static pages: a landing page and the FitAI chat agent.

IMPORTANT: Start the proxy first, then open the fitness agent page in your browser.

## Quick start

1. Clone the repo and change into it:

git clone https://github.com/AryanP1806/IBM.git cd IBM


2. Run the local proxy (Python 3 required):

By default the proxy serves on 127.0.0.1:8000 and prints:
FitAI proxy running. Open: http://localhost:8000/fitness-agent.html


3. In your browser open the FitAI agent:
- Visit: `http://localhost:8000/fitness-agent.html` (must be opened via the proxy)
- The proxy forwards and CORS-enables the IBM requests the page makes:
  - POST /iam/...  ->  https://iam.cloud.ibm.com/...
  - POST /wx/...   ->  https://us-south.ml.cloud.ibm.com/...

4. The landing page `index.html` can be opened normally (file:// or via the proxy) for viewing the demo landing/marketing page:
- `index.html` — open directly or at `http://localhost:8000/index.html`

## Files in this repo (top-level)

- `proxy.py`  
Tiny Python local server + forward proxy. Serves static files and forwards specific POST routes to IBM, adding CORS headers. Run this first.

- `fitness-agent.html`  
Single-file FitAI fitness coach web app. UI + JS that exchanges an API key for an IAM bearer token and calls watsonx text generation (via the proxy). Must be opened via the running proxy (http://localhost:8000/fitness-agent.html).

- `index.html`  
Landing/demo page (NutriAI) that can be opened normally.

- `IBM.pptx`  
Workshop slides / presentation.

- `Problem statement 2026-2027.docx`  
Workshop problem statement / brief.

- `README.md`  
(this file) — usage and notes.

## Why the proxy is required
IBM's IAM and watsonx endpoints do not include browser CORS headers. The local proxy:
- Serves the static files so the pages load from http://localhost:8000
- Forwards POST requests to IBM and injects Access-Control-Allow-* headers so the browser can call them
- Keeps your API key on your machine (it is not sent to a third-party proxy).

## API key note (safety/testing)
For convenience during the workshop a default/test API key is present in `fitness-agent.html` as a convenience for attendees (so the demo can run out-of-the-box). This is provided for safety/testing reasons only:
- Treat any included API key as ephemeral and for demo use only.
- Replace it with your own IBM watsonx API key or paste your key into the sidebar on the fitness page.
- Do NOT commit or publish real/production keys to public repositories.
- If you plan to share this project, remove or redact any embedded API keys.

## Config & small changes
- Proxy port: edit the `PORT` variable in `proxy.py` if you want a different port.
- To serve publicly (NOT recommended) you could bind to `0.0.0.0`, but be careful—do not expose API credentials.
- `fitness-agent.html` includes `PROJECT_ID` and a `DEFAULT_API_KEY` — update these if you want to use your own project and key.

## Troubleshooting
- If you see IAM auth errors: check your API key and ensure it is valid for the watsonx region used.
- If web requests fail: ensure the proxy is running and you opened the fitness page at `http://localhost:8000/fitness-agent.html` (not `file://`).
- For debugging, watch proxy.py logs (it logs forwarded POST requests).

## Workshop context
This repository is intended for an IBM watsonx / FitAI workshop demo. It demonstrates how to:
- Use a lightweight local proxy to enable browser-based calls to IBM services
- Exchange an API key for an IAM token, then call watsonx text generation
- Build a simple single-page agent UI that interacts with the watsonx runtime


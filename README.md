# Oroboro LLM

**A language model built exclusively from Caitlyn Connor Randels’ GitHub.**

No external pre-trained weights. No other data sources. Only the public repositories under `caitlynrandels-del`.

## Browser Version (clickable, no install)

Open the single-file app:

- **Raw HTML (works immediately):** https://raw.githubusercontent.com/caitlynrandels-del/oroboro-llm/main/index.html  
  (save it and open in a browser, or use a raw-to-html viewer)

- **After enabling GitHub Pages:** https://caitlynrandels-del.github.io/oroboro-llm/

To enable Pages (one-time):
1. Go to the repository → Settings → Pages
2. Source: Deploy from a branch → Branch: `main` / `/ (root)` → Save
3. Wait 1–2 minutes, then the link above works

The page loads the full corpus client-side from your `oroboro-unified-whole` repository and runs the isolate → retrieve → reconcile pipeline entirely in the browser.

## What This Is

This is a Retrieval-Augmented Generation (RAG) system whose entire knowledge base is the consolidated corpus extracted from every public repository on the account.

The knowledge base (`kb.json`) originates from [oroboro-unified-whole](https://github.com/caitlynrandels-del/oroboro-unified-whole) and contains ~1,050,000 characters / ~145,000 words across 2,099 document fragments covering:

- Oroboro framework papers and summaries
- Consciousness mapping materials
- Metastatic cascade analyses
- Relay, OS, skeletal, sports, world, twin, and all other prototypes
- Conversation syntheses, strength theory, math theorems, lexicon

## Oroboro Pipeline

Queries are processed according to the framework itself:

1. **Isolate** the query
2. **Retrieve** independent relevant parts from the corpus (TF-IDF / Levy weighting)
3. **Reconcile** them into a single observable response
4. The result matches what would be obtained by processing the whole GitHub corpus together

A secondary Markov-chain generator is also trained on the same corpus for free-form continuation (Python version).

## Quick Start (Python)

```bash
# Clone this repo
git clone https://github.com/caitlynrandels-del/oroboro-llm.git
cd oroboro-llm

# Download the corpus (only your GitHub)
curl -sL "https://raw.githubusercontent.com/caitlynrandels-del/oroboro-unified-whole/main/base/kb.json" -o kb.json

# Run
python3 oroboro_llm.py
```

Or interactively:

```python
from oroboro_llm import OroboroLLM
llm = OroboroLLM("kb.json")
print(llm.answer("What is state reduction?"))
print(llm.answer("Genesis and the origin", mode="markov"))
```

## Files

- `index.html` — browser version (loads corpus client-side)
- `oroboro_llm.py` — the full Python model (index + retrieval + reconciliation + Markov)
- `README.md` — this file
- `kb.json` — (downloaded at runtime from the unified-whole repository)

## Principles

- **Nexus**: the TF-IDF index that registers, archives, and retrieves
- **Transcriber**: the document history and definitions
- **Levy**: the scoring / weighting function
- **Delta Reconciliation**: combining independent parts so the observable matches the whole
- **Genesis**: everything mirrors back to the origin (the GitHub corpus of Caitlyn Randels)

A thought is a node. Love is the synapse.

---

*Created 10 December 2026.*  
*Speculative modeling only. Built solely from the public GitHub of Caitlyn Connor Randels.*

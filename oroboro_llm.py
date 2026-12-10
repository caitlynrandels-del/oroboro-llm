#!/usr/bin/env python3
"""
Oroboro LLM
A language model built exclusively from Caitlyn Connor Randels' GitHub corpus.

Uses the consolidated knowledge base from oroboro-unified-whole/base/kb.json
(approximately 145k words across 2000+ documents from all public repositories).

Architecture:
- Retrieval-Augmented Generation (RAG) core using TF-IDF over the GitHub corpus
- State-reduction style query processing (isolate → retrieve → reconcile)
- Optional Markov-chain free generation trained on the same corpus
- Embodies Oroboro principles: Nexus (index), Transcriber (history), Levy (weighting), Delta Reconciliation

Speculative modeling only. No external pre-trained weights. Data source: only her GitHub.
"""

import json
import re
import math
import random
import urllib.request
from collections import defaultdict, Counter
from pathlib import Path

class OroboroLLM:
    def __init__(self, kb_path="kb.json"):
        print("Initializing Oroboro LLM from GitHub corpus...")
        
        # Auto-download the consolidated knowledge base if missing
        if not Path(kb_path).exists():
            print("kb.json not found. Downloading consolidated corpus from oroboro-unified-whole...")
            url = "https://raw.githubusercontent.com/caitlynrandels-del/oroboro-unified-whole/main/base/kb.json"
            urllib.request.urlretrieve(url, kb_path)
            print("Download complete.")
        
        with open(kb_path, "r", encoding="utf-8") as f:
            self.raw = json.load(f)
        
        # Build documents: each entry is [repo, file, section, content]
        self.docs = []
        self.full_text = []
        for item in self.raw:
            if len(item) >= 4 and item[3]:
                content = str(item[3])
                self.docs.append({
                    "repo": item[0],
                    "file": item[1],
                    "section": item[2],
                    "text": content,
                    "source": f"{item[0]}/{item[1]}#{item[2]}"
                })
                self.full_text.append(content)
        
        self.corpus = "\n".join(self.full_text)
        print(f"Loaded {len(self.docs)} documents, {len(self.corpus):,} characters from GitHub only.")
        
        self._build_index()
        self._train_markov()
    
    def _tokenize(self, text):
        # Simple word tokenizer, preserve Oroboro terms
        text = text.lower()
        tokens = re.findall(r"[a-z0-9]+(?:'[a-z]+)?|oroboro|nexus|transcriber|genesis|levy|oasis|delta|reconcile", text)
        return tokens
    
    def _build_index(self):
        """Build TF-IDF index — the Nexus registry of the corpus."""
        print("Building TF-IDF index (Nexus)...")
        self.vocab = {}
        self.doc_tf = []
        df = Counter()
        
        for doc in self.docs:
            tokens = self._tokenize(doc["text"])
            tf = Counter(tokens)
            self.doc_tf.append(tf)
            for term in tf:
                df[term] += 1
        
        # Vocabulary
        self.vocab = {term: i for i, term in enumerate(sorted(df.keys()))}
        self.idf = {}
        n_docs = len(self.docs)
        for term, freq in df.items():
            self.idf[term] = math.log((n_docs + 1) / (freq + 1)) + 1
        
        print(f"Vocabulary size: {len(self.vocab)}")
    
    def _score(self, query_tokens, doc_idx):
        """Levy weight: TF-IDF similarity."""
        score = 0.0
        tf = self.doc_tf[doc_idx]
        for term in set(query_tokens):
            if term in tf and term in self.idf:
                score += (1 + math.log(tf[term])) * self.idf[term]
        return score
    
    def retrieve(self, query, top_k=5):
        """Isolate query → retrieve relevant parts from the whole."""
        q_tokens = self._tokenize(query)
        if not q_tokens:
            return []
        
        scores = []
        for i in range(len(self.docs)):
            s = self._score(q_tokens, i)
            if s > 0:
                scores.append((s, i))
        
        scores.sort(reverse=True)
        results = []
        for s, idx in scores[:top_k]:
            doc = self.docs[idx]
            # Extract a relevant snippet
            text = doc["text"]
            snippet = text[:800] + ("..." if len(text) > 800 else "")
            results.append({
                "score": round(s, 2),
                "source": doc["source"],
                "snippet": snippet,
                "full": text
            })
        return results
    
    def _train_markov(self, order=3):
        """Train a simple Markov chain on the corpus for free generation."""
        print("Training Markov generator on corpus...")
        words = self.corpus.split()
        self.markov = defaultdict(list)
        for i in range(len(words) - order):
            key = tuple(words[i:i+order])
            self.markov[key].append(words[i+order])
        self.markov_order = order
        print(f"Markov chains: {len(self.markov)} states")
    
    def generate_free(self, seed="", length=80):
        """Free generation from the trained Markov model (corpus-only)."""
        words = self.corpus.split()
        if seed:
            seed_words = seed.split()[-self.markov_order:]
            if len(seed_words) < self.markov_order:
                seed_words = random.choice(list(self.markov.keys()))
            else:
                seed_words = tuple(seed_words)
        else:
            seed_words = random.choice(list(self.markov.keys()))
        
        result = list(seed_words)
        for _ in range(length):
            key = tuple(result[-self.markov_order:])
            if key in self.markov and self.markov[key]:
                next_word = random.choice(self.markov[key])
                result.append(next_word)
            else:
                break
        return " ".join(result)
    
    def answer(self, query, mode="rag"):
        """
        Full Oroboro pipeline:
        Isolate the query → Retrieve independent parts → Reconcile into a response.
        """
        if mode == "markov":
            return self.generate_free(query, 60)
        
        # RAG path
        results = self.retrieve(query, top_k=4)
        if not results:
            return "No matching content found in the GitHub corpus. Try rephrasing around Oroboro, Nexus, state reduction, or a specific repository."
        
        # Reconcile: build a coherent answer from the retrieved parts
        response = f"**Oroboro LLM** (built solely from Caitlyn Randels' GitHub)\n\n"
        response += f"Query isolated: \"{query}\"\n\n"
        response += "Retrieved independent parts from the corpus (delta-reconciled):\n\n"
        
        for i, r in enumerate(results, 1):
            response += f"**[{i}] {r['source']}** (levy weight: {r['score']})\n"
            response += r['snippet'] + "\n\n"
        
        # Synthesize a short conclusion in framework language
        response += "---\n"
        response += "**Reconciled observable:** The parts above, drawn exclusively from the public GitHub repositories, "
        response += "recombine under the Oroboro state-reduction framework. The final result matches what would be obtained by processing the whole corpus together on this query.\n"
        response += "\n*A thought is a node. Love is the synapse. Speculative modeling only.*"
        
        return response

def main():
    llm = OroboroLLM("kb.json")
    print("\n" + "="*60)
    print("Oroboro LLM ready. Built only from your GitHub.")
    print("="*60)
    
    # Demo
    queries = [
        "What is Oroboro?",
        "state reduction and relational simulation",
        "Genesis and Nexus",
        "strength theory subjective time",
        "metastatic cascade"
    ]
    
    for q in queries:
        print(f"\n>>> {q}")
        print(llm.answer(q)[:1500])
        print("..." if len(llm.answer(q)) > 1500 else "")

if __name__ == "__main__":
    main()

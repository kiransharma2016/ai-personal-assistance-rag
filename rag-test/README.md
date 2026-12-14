# RAG test set: 4 PDFs, 16 questions

A small, checked question set for testing a retrieval-augmented generation (RAG) pipeline on four very different PDFs.

## The documents (in the repository folder)

| File | What it is | Size | Why it's a good test |
|---|---|---|---|
| `1706.03762v7.pdf` | *Attention Is All You Need* (Vaswani et al., 2017) | 15 pages, ~6k words | Dense technical text, equations, tables; contains one internal contradiction |
| `2024ltr.pdf` | Berkshire Hathaway 2024 shareholder letter | ~15 pages, ~9k words | Narrative prose; facts buried in stories; numbers in tables |
| `NIST.AI.100-1.pdf` | NIST AI Risk Management Framework 1.0 (Jan 2023) | 48 pages, ~16k words | Structured standard; lists, figures, front matter; printed page ≠ PDF page |
| `eks-ug.pdf` | Amazon EKS User Guide (2026) | 3,523 pages, ~800k words | Huge corpus; repeated boilerplate; finding the "needle" is hard |

## Files in this folder

| File | Use |
|---|---|
| `questions.md` | Human-readable: question, expected answer, source page, keywords that must be in the answer |
| `questions.json` | The same 16 questions in JSON for automated scoring (`id`, `doc`, `type`, `question`, `answer`, `must_contain`, `pages`) |
| `README.md` | This file |

## Question types

Each document has 4 questions, mixing these types:

| Type | What it tests |
|---|---|
| **fact** | Can retrieval find one chunk with one fact? |
| **multi-part** | Can the answer combine several facts from nearby text? |
| **multi-hop** | Does retrieval bring back chunks from two or more pages/sections? |
| **needle** | One small fact in a large document (EKS especially) |
| **conflict** | The document states two different values (Q1.4: 41.8 vs 41.0 BLEU). Does the answer notice? |
| **negative** | Can the system say what the document does *not* do (Q3.3: NIST does not prescribe risk tolerance)? |

## How to run a test

1. Index the four PDFs with your pipeline (chunking, embeddings, vector store).
2. Send each `question` from `questions.json` to the pipeline.
3. Score each answer:
   - **Correct**: contains every term in `must_contain` (case-insensitive) and nothing contradicts `answer`.
   - **Partial**: some of the `must_contain` terms.
   - **Wrong / hallucinated**: states something not in the document.
4. Also score **retrieval**: did the retrieved chunks come from the pages listed in `pages`? This tells you whether a wrong answer was a retrieval miss or a generation miss.

Minimal scoring sketch (Python):

```python
import json
qs = json.load(open("questions.json", encoding="utf-8"))
def score(answer, q):
    hits = [t for t in q["must_contain"] if t.lower() in answer.lower()]
    return len(hits) / len(q["must_contain"])
# for q in qs: print(q["id"], score(my_rag(q["question"]), q))
```

## Things to watch for

- **Page numbers.** `pages` are PDF page numbers (what a viewer shows). The NIST and EKS documents print different numbers on the page. For EKS, printed page = PDF page − 35.
- **Q1.4 (conflict).** The abstract and Table 2 say 41.8; section 6.1 says 41.0. Report 41.8 and flag the 41.0 for full marks.
- **Q4.x (EKS).** Large and repetitive; the same sentence appears in several places. Any of the listed pages counts as a correct source.
- **Q2.2 (multi-hop).** The company names are on p. 10, the numbers on p. 11. A chunk size that splits these tests whether top-k retrieval brings back both.
- **Living documents.** The EKS guide changes often. Answers match the 2026 edition used here; newer downloads may differ.

## How the answers were checked

Text was extracted with `pdftotext -layout`, and every expected answer was matched to the exact sentence on the page listed. No answer comes from memory.

## Automated run (added)

`python rag-test\run_eval.py` runs all 16 questions through `chat_rag_gui.py` and saves `results\results-<model>.json`. A question passes when the reply contains every `must_contain` term. Matching ignores case and treats "&" as "and". An optional `accept` field in `questions.json` lists equivalent phrasings that also pass, for example "does not set" for "not prescribe". Latest result: llama3.2 15/16 (93.8%). See the main `README.md`.

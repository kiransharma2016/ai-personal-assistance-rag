# Chat RAG UI

A Windows desktop app for chatting with local Ollama and asking questions about one PDF at a time. PDF Q&A uses retrieval-augmented generation (RAG): it finds the most relevant passages in the PDF and sends only those to the model, which must cite the page it used.

## Run the app

1. Start Ollama and pull the two models: `ollama pull llama3.2` and `ollama pull nomic-embed-text`.
2. In PowerShell, run `python chat_rag_gui.py` from the repository folder.
3. Click **Install PDF support** to install `pypdf` and `scikit-learn`, then click **Open PDF** and choose a text-based PDF. Scanned pages need OCR before the app can search them.
4. Type a question in **PDF Q&A** mode. Use **Chat** for general conversation. **Dictate** and **Read reply** use Windows speech services.

| Setting | Default | Change it with |
| --- | --- | --- |
| Answer model | `llama3.2` | `$env:LLM_MODEL = "qwen2.5:3b"` before launching |
| Embedding model | `nomic-embed-text` | `$env:EMBED_MODEL = "..."`; set it to an empty string to use keyword search only |
| Cache folder | `%LOCALAPPDATA%\chat_rag_gui\cache` | Delete the folder to rebuild every index |

## How the code works

| Code block | What it does |
| --- | --- |
| `read_pdf_pages()` | Extracts page text with `pypdf`. PDFs over 100 pages are split into 50-page batches and read on up to 8 CPU cores. The text is cached on disk, keyed by file path, size and modification time, so a PDF is read only once. |
| `PdfIndex.__init__()` | Normalizes the text (NFKC turns ligatures such as "ﬁ" into plain letters), then splits each page into 220-word chunks with 40 words of overlap. The last chunk of a page also includes the first 40 words of the next page, so a sentence cut by a page break stays whole. It builds a TF-IDF index (words and two-word phrases, `sublinear_tf`). |
| `PdfIndex.build_vectors()` | Embeds every chunk with `nomic-embed-text` for semantic search. This runs in the background: keyword search answers right away and semantic search turns on when the embeddings are ready. The vectors are cached on disk. |
| `PdfIndex.retrieve()` | Ranks chunks by TF-IDF and by embedding similarity, then merges both rankings with reciprocal rank fusion. It returns the top 8 chunks. Keyword search finds exact terms such as `expireAfter`; semantic search finds paraphrases. |
| `PdfIndex.answer()` | Sends the excerpts to the model, labeled `[PDF p. N]`. The model first quotes its evidence, then answers every part of the question, keeping every figure, date and condition. The app checks the citations and asks once for a repair, listing the valid pages. |
| `ask_ollama()` / `embed()` | Call Ollama's `/api/chat` and `/api/embed`. Chat uses temperature 0, a 6,144-token context (a context that is too small silently cuts the prompt) and a 900-token reply cap. |
| `ChatWindow.start()` and `check_result()` | Run slow work in a background thread. Results and progress messages ("Reading PDF… page 1200 of 3523") reach the Tkinter thread through a queue and a status field. |

### How PDF citations work

The reply shows the answer first, then the quoted evidence, then **Cited PDF pages**: the retrieved pages the model cited. The app accepts the citation formats small models write: `[PDF p. 5]`, `(PDF p. 5)`, `PDF page 5` and `[PDF p. 5, 7]`. If a reply has no citation, or cites a page outside the retrieved excerpts, the app asks Ollama once to revise it and lists the valid pages. If the revised reply is still invalid, or the model declines, the app shows its no-answer message. Page numbers count pages from the start of the PDF, so they may differ from printed page labels.

### Performance

| Step | Before | After |
| --- | --- | --- |
| First open of the 3,523-page EKS guide (text) | 188 s | 65 s |
| Re-open of the same PDF | 188 s | 1.4 s |
| Semantic search for the EKS guide | none | about 30 min once, in the background, then cached |
| Small PDFs (15–48 pages) | 0.1–3 s | 0.1–3 s; embeddings in under a minute |

## Test it

`rag-test` has 16 questions with verified answers. `python rag-test\run_eval.py` scores the app and saves `results\results-<model>.json`. See [README.md](README.md) for the results.

`chat_rag_gui.original.py` is the version before these changes.

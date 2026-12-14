# Project 2: Chat RAG UI, a local PDF question-answering app

## About the project

Chat RAG UI is a Windows desktop app that answers questions about a PDF using only models that run locally in Ollama. No document leaves the computer. It finds the passages that answer the question with hybrid search (TF-IDF keywords plus `nomic-embed-text` embeddings), has `llama3.2` (3B) answer from those passages, and shows the page each fact came from. It also offers plain chat, voice dictation and read-aloud.

**Result: 15 of 16 test questions answered correctly (93.8%) across four very different PDFs, up from 9 of 16 (56%) for the first version, on a laptop with a 4 GB GPU.**

## What was tested

16 questions, 4 per PDF, each with an answer checked by hand against the PDF text (`rag-test\questions.md`).

| PDF | Pages | What it tests |
| --- | --- | --- |
| *Attention Is All You Need* (Transformer paper) | 15 | Technical numbers, tables, and a real contradiction: 41.8 BLEU in the abstract and 41.0 in section 6.1 |
| Berkshire Hathaway 2024 shareholder letter | 15 | Narrative prose: facts buried in stories, dollar amounts, dates |
| NIST AI Risk Management Framework 1.0 | 48 | Policy language: lists, definitions, what the framework does *not* do |
| Amazon EKS User Guide | 3,523 | Scale: finding one sentence in a very large manual |

| Question type | Count | What it checks |
| --- | --- | --- |
| Fact | 6 | One fact from one passage |
| Multi-part | 3 | Several facts from one question, none left out |
| Multi-hop | 3 | Facts that sit on different pages |
| Needle | 2 | A small detail in a large document |
| Conflict | 1 | The PDF contradicts itself; the answer must give the right value |
| Negative | 1 | The answer is "no, the framework doesn't set that" |

**How a question is scored.** `rag-test\run_eval.py` opens each PDF in the app's own `PdfIndex`, asks the question and checks that the reply contains every required term, for example "8", "64" and "2048" for the attention-head question. Matching ignores case and treats "&" as "and". A few meaning-equivalent phrasings are accepted, for example "does not set" for "not prescribe"; they are listed under `accept` in `questions.json`. The reply must also cite a page the app actually retrieved. I also read every reply by hand.

## Results

| Version | Right page retrieved | Correct answers |
| --- | --- | --- |
| Original | 15 / 16 | **9 / 16 (56%)** |
| + PDF cache, lenient citation parsing, better prompt | 16 / 16 | 11 / 16 (69%) |
| + text carried across page breaks | 15 / 16 | 12 / 16 (75%) |
| + hybrid search, evidence-first answers, 8 excerpts, temperature 0 | **16 / 16** | **15 / 16 (93.8%)** |

Per question, original vs final (llama3.2):

| # | Type | Question (short) | Original | Final |
| --- | --- | --- | --- | --- |
| 1.1 | Fact | Encoder/decoder layers and model size | ✅ | ✅ |
| 1.2 | Multi-part | Heads, key/value size, feed-forward size | ✅ | ✅ |
| 1.3 | Multi-hop | Training hardware and time | ✅ | ✅ |
| 1.4 | Conflict | English-to-French BLEU score | ❌ said 41.0 | ✅ 41.8 |
| 2.1 | Fact | Tax paid to the IRS in 2024 | ✅ | ✅ |
| 2.2 | Multi-hop | Japanese companies, start date, dividends vs interest | ✅ | ✅ |
| 2.3 | Fact | Pete Liegl's pay and the first-contact date | ❌ left out the 10% bonus | ✅ |
| 2.4 | Needle | The only cash dividend ever paid | ✅ | ✅ |
| 3.1 | Fact | The four functions; which one spans the others | ✅ | ✅ |
| 3.2 | Multi-part | The 7 trustworthiness characteristics | ✅ | ✅ |
| 3.3 | Negative | Does the framework set a risk tolerance? | ❌ | ✅ |
| 3.4 | Fact | Review date and version numbering | ❌ | ✅ |
| 4.1 | Multi-hop | EKS version support periods | ❌ said 12 months | ✅ 14 + 12 months |
| 4.2 | Needle | Auto Mode node maximum lifetime | ✅ | ✅ |
| 4.3 | Fact | Is aws-auth still recommended? | ❌ | ❌ |
| 4.4 | Multi-part | API endpoint default and how it's secured | ❌ | ✅ |

The remaining miss, 4.3, is a model error. The right page was retrieved, but llama3.2 answered that the aws-auth ConfigMap is still recommended; the guide says it's deprecated in favor of access entries. A larger model would likely fix it.

Same pipeline with `qwen2.5:3b` as the answer model: 11 / 16. llama3.2 stays the default.

Median answer time: 22 s per question on an NVIDIA T1200 (4 GB) laptop GPU.

## What was improved, and why

| Problem found in testing | Fix |
| --- | --- |
| Correct answers thrown away because the model wrote `(PDF p. 17)` instead of `[PDF p. 17]` | Citation parser accepts the formats small models actually write |
| Citation repair repeated the same wrong page | The repair prompt names the invalid page and lists the valid ones |
| Left-out details (10% bonus) and the wrong value of two (41.0) | Evidence-first answer: quote the sentences, then answer from them, keeping every figure and condition |
| A sentence cut by a page break ("…IAM and" / "…RBAC") | Each page's last chunk includes the first 40 words of the next page |
| Keyword search missed paraphrased questions; one EKS answer ranked too low | Hybrid search: TF-IDF + `nomic-embed-text`, merged with reciprocal rank fusion; `sublinear_tf`; 8 excerpts |
| Ligatures such as "ﬁ" never matched typed words | Unicode NFKC normalization |
| The 3,523-page PDF took 188 s to open, every time | Parallel extraction (65 s), then a disk cache (1.4 s) |
| Embedding 6,193 chunks takes about 30 minutes | Runs in the background, so keyword search answers right away, and the vectors are cached |
| A reply looped until the 5-minute timeout | Reply cap (`num_predict` 900), temperature 0, and the context sized to fit the prompt |

## Run it

Requirements: Windows (Tkinter and the voice features), Python 3.10+, and [Ollama](https://ollama.com).

```powershell
ollama pull llama3.2
ollama pull nomic-embed-text
python -m pip install -r requirements.txt
python chat_rag_gui.py
```

Click **Open PDF**, choose a PDF, and ask a question in **PDF Q&A** mode. [chat_rag_gui_README.md](chat_rag_gui_README.md) explains the settings and how the code works.

### Get the test PDFs

The PDFs are not stored in this repository. Download them into the repository folder, next to `chat_rag_gui.py`:

| File | Source |
| --- | --- |
| `1706.03762v7.pdf` | https://arxiv.org/pdf/1706.03762v7 |
| `2024ltr.pdf` | https://www.berkshirehathaway.com/letters/2024ltr.pdf |
| `NIST.AI.100-1.pdf` | https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf |
| `eks-ug.pdf` | https://docs.aws.amazon.com/pdfs/eks/latest/userguide/eks-ug.pdf |

Then run the test: `python rag-test\run_eval.py`. The EKS guide changes over time, so a newer download may move or change some answers.

## Web UI (Streamlit)

The same RAG engine also runs as a web page. It uses the `PdfIndex` class from `chat_rag_gui.py`, so retrieval and answers work exactly as they do in the desktop app.

```
py -m pip install streamlit
py -m streamlit run streamlit_app.py
```

On Windows you can also double-click `run_web.bat`. The page opens at http://localhost:8501. Ollama must be running, with the same models.

| Area | What it shows |
|---|---|
| Sidebar | Upload a PDF or pick a sample PDF; choose the model (llama3.2 or qwen2.5:3b); page and chunk counts; search mode (keyword, or keyword + semantic) |
| Chat | The question and the answer, with the cited pages as chips and the answer time |
| Evidence | The sentences quoted word for word from the PDF |
| Retrieved excerpts | The chunks sent to the model, with their page numbers |
| Buttons | Sample questions from `rag-test/questions.json`, Clear chat, Download chat |

![Web UI](docs/web-ui.jpg)

## Run it in GitHub Codespaces

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/kiransharma2016/ai-personal-assistance-rag)

A Codespace is a computer in the cloud that GitHub starts for you, with VS Code in the browser. Personal GitHub accounts get free monthly hours, and nothing is installed on your PC.

**New to Codespaces? Follow these steps.**

1. Sign in to GitHub, or create a free account at https://github.com/signup.
2. Click the **Open in GitHub Codespaces** button above. Or, on this page, click the green **Code** button → **Codespaces** tab → **Create codespace on main**.
3. A browser tab opens with VS Code. The first start takes about 5–8 minutes: it installs Ollama, pulls `llama3.2` and `nomic-embed-text`, and downloads the three small test PDFs (`.devcontainer/setup.sh`). Keep the tab open; the **Terminal** panel shows progress.
4. If VS Code asks *"Do you trust the authors of the files in this folder?"*, click **Trust**. If it suggests rebuilding the container, ignore it.
5. When setup finishes, the app opens in a new tab (`https://<codespace-name>-8501.app.github.dev`). If it doesn't: bottom panel → **Ports** tab → port 8501 ("PDF RAG web app") → globe icon.
6. In the sidebar pick **Sample PDFs** or **Upload a PDF**, and ask a question. A Codespace has no GPU, so allow 10–60 seconds per answer and ask one question at a time.
7. If the page shows **502** or never loads: open **Terminal**, run `bash .devcontainer/start.sh`, and reload the page.
8. To share the app: **Ports** tab → right-click port 8501 → **Port Visibility** → **Public**, then send the Forwarded Address. Visitors click **Continue** on GitHub's notice page.
9. When you finish: https://github.com/codespaces → **⋯** next to your codespace → **Stop codespace** or **Delete**. It also stops by itself after 30 minutes without use, so your free hours last.

### Ask your first question, step by step

These steps are the same in the live app, in a Codespace and on your own PC.

1. **Get a PDF.** Use one you already have (contract, policy, manual, report). It must contain real text: if you can select words in it, it works; a scanned image does not. No PDF at hand? Download a sample, for example the [Berkshire Hathaway 2024 letter](https://www.berkshirehathaway.com/letters/2024ltr.pdf) or the [NIST AI RMF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf), and save it.
2. **Upload it.** Sidebar → **Upload a PDF** → drag the file onto the box, or click **Upload** and choose it (up to 200 MB). Or select **Sample PDFs** and pick one from the list.
3. **Wait for it to be read.** You see "Reading…" then "Indexed <file name>", with the number of pages and passages. A 15-page PDF takes seconds; a 1,000-page PDF a few minutes the first time.
4. **Ask a question.** Click the box at the bottom ("Ask a question about the PDF…"), type a specific question such as *"How much tax did Berkshire pay in 2024?"*, and press **Enter**. For sample PDFs you can click a ready-made test question.
5. **Wait for the answer.** A spinner shows while it searches and writes: 10–60 seconds in a Codespace. Don't send another question until the answer appears.
6. **Check the proof.** The blue chips show the cited pages (e.g. "PDF p. 5"). Open **Evidence quoted from the PDF** for the exact sentences, and **Retrieved excerpts** for the passages the search found.
7. **Keep going.** Ask follow-up questions in the same box. **Clear chat** starts over, **Download chat** saves the Q&A as a text file, and switching to another PDF resets the chat.

If the answer is *"I couldn't find the answer in the PDF"*, the document probably doesn't say it; try rewording with the words the document is likely to use.

The 3,523-page EKS guide is not downloaded in a Codespace, because indexing it on a CPU takes hours.

## Files

| File | Purpose |
| --- | --- |
| `chat_rag_gui.py` | The app |
| `streamlit_app.py` | Web UI (Streamlit) on top of the same retrieval code |
| `run_web.bat` | Starts the web UI on Windows |
| `docs/web-ui.jpg` | Screenshot of the web UI |
| `chat_rag_gui_README.md` | How to run it and how the code works |
| `requirements.txt` | Python packages: pypdf, scikit-learn, numpy, streamlit |
| `chat_rag_gui.original.py` | The version before these improvements, for comparison |
| `rag-test\questions.md`, `questions.json` | The 16 questions, answers, source pages and scoring terms |
| `rag-test\run_eval.py` | Runs the test: `python rag-test\run_eval.py` |
| `rag-test\results\results-llama3.2.json` | Final run: every question, reply, pass/fail and time |
| `rag-test\results\baseline-original-llama3.2.json` | The original version's run |

## Limits and next steps

- A 3B model still makes the occasional factual error (4.3). A 7B or 8B model should push accuracy higher, at the cost of speed on a 4 GB GPU.
- The first semantic index of a very large PDF takes about 30 minutes. A smaller embedding model or a GPU with more memory would shorten it.
- Keyword scoring is strict. The `accept` list covers wording differences found in testing; an LLM-as-judge step would scale better.
- Scanned PDFs need OCR first.
- 16 questions show the trend but are a small sample. More questions per document would give a firmer accuracy figure.

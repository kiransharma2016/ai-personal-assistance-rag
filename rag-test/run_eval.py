"""Score chat_rag_gui.py against the 16 RAG test questions.

Usage (PowerShell):  python rag-test\run_eval.py            # default model (llama3.2)
                     $env:LLM_MODEL="qwen2.5:3b"; python rag-test\run_eval.py
Writes results\results-<model>.json and prints PASS/FAIL per question.
A question passes when the reply contains every must_contain term
(or an accepted equivalent listed under "accept"), case-insensitive.
"""
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))  # chat_rag_gui.py lives one folder up (the repository root, where the PDFs also go)
import chat_rag_gui as app  # noqa: E402


def norm(text):
    text = text.lower().replace("&", "and").replace("\u2019", "'")
    text = re.sub(r"(\d+)\s*(?:hours|hrs|h)\b", r"\1h", text)
    return re.sub(r"\s+", " ", text)


def main():
    questions = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    indexes, results = {}, []
    for q in questions:
        if q["doc"] not in indexes:
            started = time.time()
            index = app.PdfIndex(str(HERE.parent / q["doc"]), lambda message: None)
            index.ready.wait()  # Wait for semantic search so every run uses the same retrieval.
            indexes[q["doc"]] = index
            print(f"opened {q['doc']}: {len(index.chunks)} chunks in {time.time() - started:.1f}s", flush=True)
        started = time.time()
        reply = indexes[q["doc"]].answer(q["question"])
        accepted = q.get("accept", {})
        missing = [term for term in q["must_contain"]
                   if not any(norm(option) in norm(reply) for option in [term, *accepted.get(term, [])])]
        results.append({"id": q["id"], "type": q["type"], "pass": not missing, "missing": missing,
                        "seconds": round(time.time() - started, 1), "question": q["question"], "reply": reply})
        print(f"{q['id']:4} {'PASS' if not missing else 'FAIL missing ' + str(missing)}  {results[-1]['seconds']}s", flush=True)
    passed = sum(r["pass"] for r in results)
    print(f"\nmodel {app.MODEL}: {passed}/{len(results)} passed ({100 * passed / len(results):.1f}%)")
    out = HERE / "results" / f"results-{re.sub(r'[^A-Za-z0-9_.-]', '_', app.MODEL)}.json"
    out.write_text(json.dumps({"model": app.MODEL, "embed_model": app.EMBED_MODEL, "top_k": app.TOP_K,
                               "passed": passed, "total": len(results), "results": results},
                              indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"saved {out}")


if __name__ == "__main__":
    main()

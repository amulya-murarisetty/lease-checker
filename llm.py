"""llm.py - the OPTIONAL language-model layer. Two providers behind one interface.

  Ollama  (DEFAULT, FREE): a model that runs on YOUR laptop. No account, no API key, no tokens,
          and the lease text never leaves your computer.
  Claude  (OPTIONAL, paid per token): needs ANTHROPIC_API_KEY. Lease text is sent to a cloud service.

*** UNVERIFIED *** Both providers were only tested here with FAKE clients (see tests). Nobody has
measured them on the real model in this build. Run harness_llm.py on your laptop and report only
what YOU measure.

How the model is kept honest:
  - It only sees the lease clause and the 1-3 retrieved rule notes, never the open web.
  - It must answer as JSON: verdict (conflicts / follows / unclear), the note id, and a short explanation.
  - pipeline.py then rejects the answer if it cites a note that was not retrieved, if it uses a number
    that is in neither the notes nor the clause, or if it declines.
  - If the engine is down or returns junk, the app falls back to the offline rules engine.

Never put a key in the code. Use an environment variable.
"""
import json
import os
import urllib.error
import urllib.request

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("LEASE_OLLAMA_MODEL", "llama3.2")
CLAUDE_MODEL = os.environ.get("LEASE_CLAUDE_MODEL", "claude-sonnet-5-5")

PROMPT = """You help a tenant understand ONE clause of an Ontario residential lease.
Compare the clause with the RULE NOTES below. Use ONLY the notes. You give information, not legal advice.

Reply with JSON only, in exactly this shape:
{{"verdict": "conflicts" | "follows" | "unclear", "note": "<note id>", "explanation": "<one or two plain sentences>"}}

- "conflicts": the clause says something the note says is not allowed or not enforceable.
- "follows": the clause matches what the note requires.
- "unclear": the clause is about a different topic, is vague, or you are not sure. When in doubt, say unclear.
Do not add any rule, number or date that is not in the notes or the clause.
If no note applies at all, reply {{"verdict": "unclear", "note": null, "explanation": null}}.

Lease clause: {clause}

Rule notes:
{notes}"""


QA_PROMPT = """You are a friendly guide for people who are new to renting in Ontario.
Answer the QUESTION using ONLY the rule notes below, in simple everyday words: two to four short sentences, no legal jargon.
Reply in the same language as the question.
You give information, not legal advice. Reply with JSON only: {{"answer": "<your answer>", "note": "<note id>"}}.
If the notes do not answer the question, reply {{"answer": null, "note": null}}.
Do not add any rule, number or date that is not in the notes.

Question: {clause}

Rule notes:
{notes}"""


def build_prompt(clause, hits, mode="clause"):
    notes = "\n".join(f"[{h['passage']['id']}] {h['passage']['title']}: {h['passage']['text']}" for h in hits)
    return (QA_PROMPT if mode in ("qa", "question") else PROMPT).format(clause=clause, notes=notes)


def parse_reply(raw):
    """Turn the model's text into the writer format. Junk in -> 'declined' out (never a crash)."""
    try:
        data = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    except (ValueError, AttributeError):
        return {"text": None, "clause": None, "verdict": None}
    return {"text": data.get("explanation") or data.get("answer"), "clause": data.get("note"), "verdict": data.get("verdict")}


# ----------------------------------------------------------------------------- Ollama
def _http_json(url, payload=None, timeout=120):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def ollama_status(host=None, get=None):
    """(running?, [installed model names]). Never raises. get(url)->dict is injectable for tests."""
    host = host or OLLAMA_HOST
    fetch = get or (lambda url: _http_json(url, None, 3))
    try:
        info = fetch(host + "/api/tags")
        return True, [m.get("name", "") for m in info.get("models", [])]
    except Exception:
        return False, []


def make_ollama_writer(model=None, host=None, post=None, mode="clause"):
    """post(url, payload) -> dict is injectable so tests can fake the server."""
    model, host = model or OLLAMA_MODEL, host or OLLAMA_HOST
    send = post or (lambda url, payload: _http_json(url, payload, 180))

    def writer(clause, hits):
        reply = send(host + "/api/chat", {"model": model, "stream": False, "format": "json",
                                          "options": {"temperature": 0},
                                          "messages": [{"role": "user", "content": build_prompt(clause, hits, mode)}]})
        return parse_reply(reply["message"]["content"])

    return writer


# ----------------------------------------------------------------------------- Claude (optional, paid)
def claude_available():
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def make_claude_writer(client=None, model=None, mode="clause"):
    model = model or CLAUDE_MODEL

    def writer(clause, hits):
        nonlocal client
        if client is None:
            import anthropic
            client = anthropic.Anthropic()
        msg = client.messages.create(model=model, max_tokens=300, temperature=0,
                                     messages=[{"role": "user", "content": build_prompt(clause, hits, mode)}])
        return parse_reply(msg.content[0].text.strip())

    return writer


def pick_engine(choice="Auto", model=None, mode="clause"):
    """Returns (writer or None, label, status). None writer = offline rules engine."""
    from pipeline import extractive_writer
    up, models = ollama_status()
    want = model or OLLAMA_MODEL
    have = any(m == want or m.startswith(want + ":") for m in models)
    if choice in ("Auto", "Ollama (local)") and up and have:
        return make_ollama_writer(want, mode=mode), f"Ollama · {want} · local", "ollama"
    if choice == "Claude API (paid)" and claude_available():
        return make_claude_writer(mode=mode), f"Claude · {CLAUDE_MODEL} · cloud", "claude"
    note = ""
    if choice == "Ollama (local)":
        note = "Ollama not ready"
    return extractive_writer, "Offline rules engine" + (f" ({note})" if note else ""), "offline"

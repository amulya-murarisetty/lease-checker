"""server.py - LeaseLens public website (Flask).

Run locally:   python server.py          (http://127.0.0.1:5000)
Run in prod:   gunicorn server:app        (see Procfile and README)

Environment variables:
  SECRET_KEY       long random string (REQUIRED in production; sessions and CSRF use it)
  ADMIN_PASSWORD   password for /admin (if unset, /admin is switched off)
  LEASE_DATA_DIR   folder for reported answers and review log (default: data)
  LEASE_ENGINE     'offline' to force the rules-only writer (default: use Ollama/Claude if reachable)
  TRUST_PROXY      '1' when behind a proxy such as Render, so rate limits use the real visitor address
Information only, not legal advice. Pasted leases are processed in memory and never written to disk.
"""
import hmac
import json
import os
import re
import secrets
import time
from collections import defaultdict, deque
from datetime import date, datetime, timedelta

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

import chat
import llm
import rentcalc
import review_log
from components import BY_ID, COMPONENTS
from leasetext import read_upload, split_clauses
from links import CATEGORY, CONFIRMED, DETAIL, PLAIN_TITLE, links_for
from pipeline import answer_question
from retrieval import Index
from rules import READ_DATE, RULES, all_passages, rule

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_QUESTION, MAX_LEASE, MAX_REASON = 500, 60000, 600

app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
                  MAX_CONTENT_LENGTH=2 * 1024 * 1024, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=os.environ.get("FLASK_ENV") == "production" or os.environ.get("SECURE_COOKIES") == "1")
if os.environ.get("TRUST_PROXY") == "1":
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

INDEX = Index(all_passages(), normalise=True)        # the SAME retrieval that the published tests measured
RULE_IDS = {r["id"] for r in RULES}
VERDICT_WORDS = {"conflicts": ("Possible conflict", "red"), "follows": ("Seems consistent", "green"), "unclear": ("Unclear", "amber")}

# ------------------------------------------------------------------ engine (cached; checked at most once a minute)
_ENGINE = {"t": 0.0, "clause": None, "qa": None}


def engines():
    if time.time() - _ENGINE["t"] > 60:
        if os.environ.get("LEASE_ENGINE") == "offline":
            from pipeline import extractive_writer
            _ENGINE.update(clause=(extractive_writer, "offline"), qa=(extractive_writer, "offline"))
        else:
            c = llm.pick_engine("Auto", mode="clause")
            q = llm.pick_engine("Auto", mode="question")
            _ENGINE.update(clause=(c[0], c[2]), qa=(q[0], q[2]))
        _ENGINE["t"] = time.time()
    return _ENGINE["clause"], _ENGINE["qa"]


# ------------------------------------------------------------------ safety: rate limit, CSRF, headers
_HITS = defaultdict(deque)


def too_many(bucket, limit, per=60):
    key = (bucket, request.remote_addr or "?")
    now, q = time.time(), _HITS[key]
    while q and now - q[0] > per:
        q.popleft()
    if len(q) >= limit:
        return True
    q.append(now)
    return False


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(24)
    return session["csrf"]


@app.before_request
def guard():
    if request.method == "POST":
        sent = request.form.get("csrf") or request.headers.get("X-CSRF", "")
        if not sent or not hmac.compare_digest(sent, session.get("csrf", "")):
            abort(400)
        if too_many("post", 40):
            abort(429)


@app.after_request
def headers(resp):
    resp.headers["Content-Security-Policy"] = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
                                               "connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if request.path.startswith(("/api", "/lease", "/admin")):
        resp.headers["Cache-Control"] = "no-store"
    return resp


app.jinja_env.globals.update(comp=lambda cid: BY_ID[cid], csrf_token=csrf_token)


@app.context_processor
def inject():
    return dict(csrf=csrf_token(), LTB=dict(phone=chat.LTB_PHONE, toll=chat.LTB_TOLL_FREE, email=chat.LTB_EMAIL),
                READ_DATE=READ_DATE, nav_path=request.path)


# ------------------------------------------------------------------ helpers
def topic(r):
    rid = r["id"]
    text = chat.public_text(r["text"])
    return {"id": rid, "title": PLAIN_TITLE[rid], "category": CATEGORY[rid], "text": text,
            "summary": re.split(r"(?<=[a-z\)])\.\s+(?=[A-Z(])", text, maxsplit=1)[0].rstrip(".") + ".",
            "detail": DETAIL[rid], "links": links_for(rid), "confirmed": CONFIRMED[rid],
            "source": chat.public_text(r["source"])}


TOPICS = [topic(r) for r in RULES]
TOPIC = {t["id"]: t for t in TOPICS}


def ask(question):
    """Answer one question. Returns a plain dict for JSON or templates."""
    small = chat.smalltalk(question)
    if small:
        return {"kind": "chat", "text": small}
    (_, _), (writer, kind) = engines()
    r = answer_question(question, INDEX, writer=writer, min_terms=chat.QA_MIN_TERMS, threshold=chat.QA_THRESHOLD)
    if r["abstained"]:
        return {"kind": "abstain", "text": chat.HELP_TEXT}
    t = TOPIC[r["clause"]]
    text = chat.public_text(r["answer"])
    if kind == "offline":
        text = "Here is what the rule says: " + text
    return {"kind": "answer", "text": text, "rule": {"id": t["id"], "title": t["title"], "confirmed": t["confirmed"], "links": t["links"]}}


def parse_date(s, fallback):
    try:
        d = datetime.strptime(s or "", "%Y-%m-%d").date()
        return d if 1990 <= d.year <= 2100 else fallback
    except ValueError:
        return fallback


# ------------------------------------------------------------------ pages
@app.get("/")
def home():
    return render_template("home.html", topics=TOPICS, suggested=chat.SUGGESTED)


@app.get("/rights/<rid>")
def rights(rid):
    if rid not in TOPIC:
        abort(404)
    return render_template("rule.html", t=TOPIC[rid], others=[x for x in TOPICS if x["id"] != rid][:3])


@app.get("/ask")
def ask_page():
    return render_template("ask.html", suggested=chat.SUGGESTED, prefill=(request.args.get("q") or "")[:MAX_QUESTION])


@app.post("/api/ask")
def api_ask():
    if too_many("ask", 20):
        return jsonify(error="Too many questions. Please wait a minute."), 429
    data = request.get_json(silent=True) or {}
    q = str(data.get("q", "")).strip()
    if not q:
        return jsonify(error="Please type a question."), 400
    if len(q) > MAX_QUESTION:
        return jsonify(error=f"Please keep your question under {MAX_QUESTION} characters."), 400
    out = ask(q)
    out["q"] = q
    return jsonify(out)


@app.route("/lease", methods=["GET", "POST"])
def lease():
    ctx = dict(text="", results=None, error=None, sample=False, engine=None)
    if request.method == "POST":
        if too_many("lease", 8):
            abort(429)
        text = request.form.get("text", "")
        up = request.files.get("file")
        if request.form.get("use_sample"):
            text = open(os.path.join(HERE, "sample_lease.txt"), encoding="utf-8").read()
            ctx["sample"] = True
        elif up and up.filename:
            try:
                text = read_upload(up.filename, up.read())
            except Exception:
                ctx["error"] = "Sorry, I could not read that file. Use a .txt or a text-based .pdf, or paste the text."
        if len(text) > MAX_LEASE:
            ctx["error"] = "That is too long for this tool. Please paste one section at a time."
        elif not ctx["error"]:
            clauses = split_clauses(text)
            if not clauses:
                ctx["error"] = "I could not find any clauses. Paste the text with one clause per line."
            else:
                (writer, kind), _ = engines()
                res = []
                for c in clauses[:80]:
                    r = answer_question(c, INDEX, writer=writer, min_terms=2)
                    item = {"clause": c, "abstained": r["abstained"], "label": "No rule matched", "color": "grey", "topic": None, "ai": None}
                    if not r["abstained"]:
                        t = TOPIC[r["clause"]]
                        label, color = VERDICT_WORDS.get(r.get("verdict"), ("Review this topic", "indigo"))
                        item.update(label=label, color=color, topic=t, ai=chat.public_text(r["answer"]) if kind != "offline" else None)
                    res.append(item)
                ctx.update(results=res, engine=kind, truncated=len(clauses) > 80,
                           n_review=sum(1 for i in res if not i["abstained"]), n_none=sum(1 for i in res if i["abstained"]))
        ctx["text"] = "" if ctx["sample"] else text[:MAX_LEASE]
    return render_template("lease.html", **ctx)


@app.get("/rent")
def rent():
    today = date.today()
    last = parse_date(request.args.get("last"), today - timedelta(days=400))
    notice = parse_date(request.args.get("notice"), today)
    start = parse_date(request.args.get("start"), today + timedelta(days=60))
    res = rentcalc.check(last, notice, start)
    calc = None
    try:
        cur, pct = float(request.args.get("rent") or 0), float(request.args.get("pct") or 0)
        if 0 < cur < 1e6 and 0 < pct < 100:
            calc = dict(cur=cur, pct=pct, new=rentcalc.new_rent(cur, pct))
    except ValueError:
        pass
    return render_template("rent.html", last=last, notice=notice, start=start, res=res, calc=calc, submitted="last" in request.args)


@app.get("/quality")
def quality():
    def load(name):
        p = os.path.join(HERE, name)
        if not os.path.exists(p):
            return None
        R = json.load(open(p))["test2"]
        return R[list(R)[-1]]
    qa, cl = load("results_qa.json"), load("results.json")
    vp = os.path.join(HERE, "verdict_results.json")
    verdict = json.load(open(vp))["summary"] if os.path.exists(vp) else None
    return render_template("quality.html", qa=qa, cl=cl, verdict=verdict, components=COMPONENTS)


@app.get("/privacy")
def privacy():
    return render_template("privacy.html")


@app.post("/report")
def report():
    if too_many("report", 6):
        abort(429)
    q = (request.form.get("q") or "")[:MAX_QUESTION].strip()
    rid = request.form.get("rule") if request.form.get("rule") in RULE_IDS else None
    note = (request.form.get("note") or "")[:MAX_REASON].strip()
    if not q:
        abort(400)
    review_log.add_dispute(q, rid, note)
    if request.headers.get("X-CSRF"):
        return jsonify(ok=True)
    return render_template("thanks.html")


# ------------------------------------------------------------------ admin (reviewer)
def admin_ok():
    return bool(os.environ.get("ADMIN_PASSWORD")) and session.get("admin") is True


@app.route("/admin", methods=["GET", "POST"])
def admin():
    pw = os.environ.get("ADMIN_PASSWORD")
    if not pw:
        abort(404)
    error = None
    if request.method == "POST" and request.form.get("action") == "login":
        if too_many("login", 6):
            abort(429)
        if hmac.compare_digest(request.form.get("password", ""), pw):
            session["admin"] = True
            return redirect(url_for("admin"))
        error = "Wrong password."
    elif request.method == "POST" and admin_ok():
        if request.form.get("action") == "logout":
            session.pop("admin", None)
            return redirect(url_for("admin"))
        try:
            review_log.decide(request.form.get("id", ""), request.form.get("q", ""), request.form.get("decision", ""), request.form.get("reason", ""))
        except ValueError as e:
            error = str(e)
    if not admin_ok():
        return render_template("admin.html", authed=False, error=error)
    return render_template("admin.html", authed=True, error=error, queue=review_log.pending(), log=review_log.log_rows(), rule=rule)


@app.get("/healthz")
def healthz():
    return "ok"


@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(413)
@app.errorhandler(429)
def err(e):
    msgs = {400: "That request could not be processed.", 404: "We could not find that page.", 413: "That file is too large.", 429: "Too many requests. Please wait a minute and try again."}
    return render_template("error.html", code=e.code, msg=msgs.get(e.code, "Something went wrong.")), e.code


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", 5000)))

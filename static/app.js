(function () {
  "use strict";
  var csrf = (document.querySelector('meta[name="csrf"]') || {}).content || "";
  var log = document.getElementById("log");
  if (!log) return;
  var form = document.getElementById("askform"), input = document.getElementById("q");
  var status = document.getElementById("status"), suggest = document.getElementById("suggest");
  var tpl = document.getElementById("tpl-report");

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function add(role, node) {
    var m = el("div", "msg " + role), b = el("div", "bubble" + (node.abstain ? " abstain" : ""));
    if (typeof node === "string") b.textContent = node; else { b.appendChild(node.body); }
    m.appendChild(b); log.appendChild(m); log.scrollTop = log.scrollHeight; return b;
  }
  function link(l) {
    var li = el("li"), a = el("a", "chip"); a.href = l.url; a.target = "_blank"; a.rel = "noopener noreferrer";
    a.appendChild(document.createTextNode(l.label)); a.appendChild(el("span", "ext", " ↗"));
    var s = el("span", "sr", " (opens in a new tab)"); a.appendChild(s); li.appendChild(a);
    li.appendChild(el("span", "st st-" + l.status, l.status === "read" ? "we read this page" : "seen in official search results"));
    return li;
  }
  function report(q, rid) {
    var f = tpl.content.cloneNode(true), form = f.querySelector("form");
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var fd = new FormData(); fd.append("q", q); fd.append("rule", rid || ""); fd.append("note", form.note.value);
      fetch("/report", { method: "POST", headers: { "X-CSRF": csrf }, body: fd })
        .then(function (r) { form.replaceChildren(el("span", "small", r.ok ? "Thank you. A person will review it." : "Sorry, that did not send.")); });
    });
    return f;
  }
  function render(d) {
    var body = el("div"), abstain = d.kind === "abstain";
    body.appendChild(el("p", "", d.text));
    if (d.kind === "answer") {
      body.lastChild.className = "flush";
      var based = el("p", "based"); based.appendChild(document.createTextNode("Based on: "));
      var a = el("a", "", d.rule.title); a.href = "/rights/" + d.rule.id; based.appendChild(a); body.appendChild(based);
      var box = el("div", "official"); box.appendChild(el("div", "official-h", "Read the official guidance"));
      var ul = el("ul", "chips"); d.rule.links.forEach(function (l) { ul.appendChild(link(l)); }); box.appendChild(ul);
      if (!d.rule.confirmed) box.appendChild(el("p", "muted small", "We could not confirm this rule's details from the official standard lease guide. Please check the page above."));
      body.appendChild(box);
    }
    if (d.kind !== "chat") body.appendChild(report(d.q, d.rule && d.rule.id));
    return { body: body, abstain: abstain };
  }
  function ask(q) {
    q = q.trim(); if (!q) return;
    add("user", q); if (suggest) suggest.hidden = true;
    var wait = add("bot", { body: el("span", "typing", "Looking up the rules…") });
    status.textContent = "";
    fetch("/api/ask", { method: "POST", headers: { "Content-Type": "application/json", "X-CSRF": csrf }, body: JSON.stringify({ q: q }) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (x) {
        wait.parentNode.remove();
        if (!x.ok) { add("bot", { body: el("p", "", x.j.error || "Something went wrong. Please try again."), abstain: true }); return; }
        add("bot", render(x.j));
      })
      .catch(function () { wait.parentNode.remove(); add("bot", { body: el("p", "", "I could not reach the server. Please try again."), abstain: true }); });
  }
  form.addEventListener("submit", function (e) { e.preventDefault(); var v = input.value; input.value = ""; ask(v); });
  document.querySelectorAll("[data-q]").forEach(function (b) { b.addEventListener("click", function () { ask(b.dataset.q); }); });
  var pre = document.querySelector("[data-prefill]");
  if (pre && pre.dataset.prefill) ask(pre.dataset.prefill);
})();

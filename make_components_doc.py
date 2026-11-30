"""Write docs/COMPONENTS.md from components.py. Run: python make_components_doc.py"""
import os
from components import COMPONENTS

os.makedirs("docs", exist_ok=True)
out = ["# What is on the site, what it represents, and why", "",
       "Generated from `components.py`, the same list the website shows. Edit that file, not this one.", ""]
for c in COMPONENTS:
    out += [f"## {c['name']}", f"*Where:* {c['page']}", "",
            f"- **What it is:** {c['what']}", f"- **What it represents:** {c['represents']}",
            f"- **Why it is here:** {c['why']}", f"- **Limits:** {c['limits']}", ""]
open("docs/COMPONENTS.md", "w", encoding="utf-8").write("\n".join(out))
print("wrote docs/COMPONENTS.md with", len(COMPONENTS), "components")

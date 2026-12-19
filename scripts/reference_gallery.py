"""Build an offline reference picker from local previews or AgentFigureGallery."""
import argparse
import hashlib
import html
import json
import os
from pathlib import Path


# From Dsadd4/AgentFigureGallery agentfiguregallery/server.py (MIT).
# Copyright (c) 2026 AgentFigureGallery contributors. See third_party/AgentFigureGallery/LICENSE.
def global_preference_key(candidate: dict) -> str:
    if candidate.get("global_preference_key"):
        return str(candidate["global_preference_key"])
    for prefix, key in [
        ("output", "source_output_path_rel"),
        ("reference", "reference_candidate_id"),
        ("preview", "preview_path_rel"),
        ("script", "script_path_rel"),
    ]:
        if candidate.get(key):
            return f"{prefix}:{candidate[key]}"
    return f"candidate:{candidate.get('candidate_id') or candidate.get('stable_candidate_id') or 'unknown'}"


def candidates(root, kind, prefs, index=None):
    """Adapt upstream filtering and ranking to read-only, offline previews."""
    rejected = set(prefs.get("rejected", []))
    liked = set(prefs.get("liked", []))
    rows = []
    seen = set()
    if index is None:
        items = ({"preview_path_rel": str(p.relative_to(root)), "plot_type": kind}
                 for p in sorted(root.rglob("*")) if p.is_file())
    else:
        items = index["candidates"]
    for item in items:
        if (item.get("plot_type") or item.get("primary_plot_type")) != kind:
            continue
        rel = item.get("preview_path_rel") or item.get("preview_path")
        if not rel:
            continue
        path = (root / rel).resolve()
        if root not in path.parents or path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"} or not path.is_file():
            continue
        key = global_preference_key(dict(item, preview_path_rel=rel))
        if key in rejected or key in seen:
            continue
        seen.add(key)
        rows.append(dict(key=key, id=item.get("stable_candidate_id") or item.get("candidate_id")
                         or hashlib.sha256(key.encode()).hexdigest()[:12],
                         plot_type=kind, preview_path_rel=str(path.relative_to(root)),
                         source_repo=item.get("source_repo") or item.get("repo"),
                         source_output_path_rel=item.get("source_output_path_rel"),
                         script_path_rel=item.get("script_path_rel"),
                         score=float(item.get("quality_score") or 0)))
    rows.sort(key=lambda r: (r["key"] not in liked, -r["score"], r["id"]))
    return rows


def gallery(root, rows, previous):
    cards = []
    for row in rows:
        uri = (root / row["preview_path_rel"]).as_uri()
        title = html.escape(f'{row["id"]} · {row["source_repo"] or row["preview_path_rel"]}')
        cards.append(f'<article><a href="{uri}"><img loading="lazy" src="{uri}" alt="{title}"></a>'
                     f'<p>{title}</p><select aria-label="Preference"><option>candidate</option>'
                     '<option>selected</option><option>liked</option><option>rejected</option></select>'
                     '<input aria-label="Notes" placeholder="Borrow / avoid"></article>')
    data = json.dumps(rows).replace("<", r"\u003c")
    state = json.dumps(previous).replace("<", r"\u003c")
    return """<!doctype html><meta charset="utf-8"><title>Figure references</title>
<style>body{font:16px system-ui;background:#eef2f5;color:#172733;margin:2em}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(340px,100%),1fr));gap:1em}
article{background:white;padding:1em;overflow-wrap:anywhere}img{width:100%;height:260px;object-fit:contain}
button,select,input{font:inherit;padding:.4em}input{width:54%}button{background:#175c61;color:white;border:0}</style>
<h1>Figure references</h1><p>Open a preview at full size. Select references for this figure or mark preferences for later.</p>
<button id="save">Save choices as JSON</button><p id="status"></p><main>""" + "".join(cards) + """
</main><script>
const rows = """ + data + """, previous = """ + state + """;
const cards = [...document.querySelectorAll('article')];
cards.forEach((card,i)=>{
  const old=previous.find(r=>r.key===rows[i].key && r.plot_type===rows[i].plot_type);
  if(old){card.querySelector('select').value=old.status;card.querySelector('input').value=old.note||'';}
});
document.querySelector('#save').onclick=()=>{
  const choices=cards.map((card,i)=>({...rows[i],status:card.querySelector('select').value,note:card.querySelector('input').value}));
  const selected=choices.filter(r=>r.status==='selected');
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify({choices,selected},null,2)],{type:'application/json'}));
  a.download='choices.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  document.querySelector('#status').textContent=selected.length+' selected';
};
</script>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=os.getenv("AGENT_FIGURE_GALLERY_ROOT") or os.getenv("DRAWING_KB_ROOT"))
    parser.add_argument("--type", default="multi_panel_figure")
    parser.add_argument("--global-prefs", type=Path)
    parser.add_argument("--choices", type=Path)
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.root or not args.root.is_dir() or args.limit < 1 or args.output.suffix != ".html":
        parser.error("Provide a reference directory, a positive limit and an .html output")
    root = args.root.resolve()
    index = next((json.loads((root / p).read_text(encoding="utf-8")) for p in
                  ("data/reference_candidate_index.json", "assets/packs/minimal/reference_candidate_index.json")
                  if (root / p).is_file()), None)
    prefs = json.loads(args.global_prefs.read_text(encoding="utf-8")) if args.global_prefs else {}
    previous = json.loads(args.choices.read_text(encoding="utf-8"))["choices"] if args.choices else []
    rows = candidates(root, args.type, prefs, index)
    if not rows:
        parser.error("No matching local previews. Check the type, preferences and installed pack.")
    priority = {"selected": 0, "liked": 1, "candidate": 2, "rejected": 3}
    ranks = {r["key"]: priority[r["status"]] for r in previous if r["plot_type"] == args.type}
    rows.sort(key=lambda r: ranks.get(r["key"], 2))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(gallery(root, rows[:args.limit], previous), encoding="utf-8")
    print(f"{min(len(rows), args.limit)} of {len(rows)} matching previews in {args.output}")


if __name__ == "__main__":
    main()

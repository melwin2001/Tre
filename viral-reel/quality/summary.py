"""Prints a Markdown summary of the generated film (used for the GitHub Actions job summary)."""
import json, os
st = json.load(open("story.json")); rep = json.load(open("out/work/quality_report.json")) if os.path.exists("out/work/quality_report.json") else {}
print(f"## {st['title']}\n*{st.get('genre', '')} — {st.get('style', '')}*\n\n{st.get('logline', '')}\n")
print("| scene | renderer | s | narration | 3D content |\n|---|---|---|---|---|")
for s in st["scenes"]:
    c = f"{len(s.get('objects', []))} objs, {len(s.get('characters', []))} chars, {len(s.get('effects', []))} fx, {len(s['camera']['shots'])} shots" + (" **(fallback)**" if s.get("fallback") else "")
    print(f"| {s['id']} | {s['renderer']} | {s['duration']:.1f} | {s['narration'][:70]} | {c} |")
print("\n**Characters:** " + ", ".join(f"{c['name']} ({c['role']})" for c in st["characters"]))
for r in rep.get("rounds", []): print(f"\n- QC round {r['round']}: {len(r['issues'])} findings, revised {r['revising'] or 'nothing'}")
fi = rep.get("final_issues", []); print(f"\n**Remaining static findings:** {sum(i['severity'] == 'error' for i in fi)} errors, {sum(i['severity'] == 'warn' for i in fi)} warnings")

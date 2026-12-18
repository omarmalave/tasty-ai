"""Assemble a walkthrough of the development sample from two local recordings."""
import argparse
import base64
import inspect
import json
import sqlite3
import subprocess
import sys
from contextlib import closing
from html import escape
from pathlib import Path
from tempfile import mkdtemp

from playwright.sync_api import sync_playwright

from chat import review_candidates
from evaluate import probe
from recipes import INDEX
from rehearse import verify_trace


def scenes(local, live):
    turns, archive = [json.loads((folder / "trace.json").read_text()) for folder in (local, live)]
    verify_trace(turns, False)
    verify_trace(archive, True)
    with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
        results = probe(db)
    if any(row["hits"] != 3 for row in results):
        raise ValueError("Inspect regression results before rendering")
    proof = subprocess.check_output([sys.executable, "-B", "verify_retries.py"], text=True)
    image = archive[-1]["actions"][-1]
    provider = image["provider"]
    yield "The question", "Which dinner is faster?", "Follow a Spanish conversation from an Italian dinner request to a specific recipe. Watch what happens when the source leaves out the most important detail.", local / "frame-0.png"
    yield "Architecture", "Who decides?", "The orchestrator reconstructs the filters and the ranked list. The specialist decides whether the search deserves another attempt. Only the tool reads the index.", """Browser
  ↓  conversation
Python orchestrator
  ↓  filters
Candidate reviewer  ↺  one retry
  ↓  search_recipes
MCP over stdio
  ↓
SQLite FTS5  +  local vectors"""
    yield "Data", "One source of recipes", "The sample preserves low-carb title matches and fills the remaining slots by seeded sampling. A title can suggest a diet, but it cannot establish nutritional suitability.", """RecipeNLG
2,231,142 rows
       ↓
50,000 indexed recipes
       ↓
Source ID · ingredients · steps

No model-written replacements"""
    yield "Retrieval", "Finding similar dishes", "For alternatives, the selected recipe becomes the query. Local vectors rank related records while SQL retains explicit constraints. This keeps similarity search independent of paid APIs.", """TF-IDF → truncated SVD

12,000 training records
   128 dimensions
 1,024 records per batch

Cosine ranking
One zero vector excluded"""
    captions = [
        ("Three candidates", "The request combines Italian and low-carb cues. The chat returns the original English titles in a Spanish conversation. Their positions become references for later turns."),
        ("No winner yet", "Neither of the first two records reports a supported total. Adding cooking steps would miss resting time or count overlapping preparation twice. The choices stay clickable."),
        ("A strict deadline", "The user adds a limit of half an hour. Unknown durations fail that test. The assistant keeps both earlier constraints and asks before relaxing the time limit."),
        ("Remove one filter", "The user agrees to lift the deadline. The previous cuisine and diet cues still apply. Compare these results with the first turn."),
        ("Choose the second", "The ordinal resolves against the latest list. The rehearsal checks the title, ingredients and instructions against SQLite record #1105854. The source stays in English."),
    ]
    for i, (title, body) in enumerate(captions, 1):
        yield f"Offline chat   /   {i} of 5", title, body, local / f"frame-{i}.png"
    yield "Trace", "Where time went", "These browser request times belong to the five turns just shown. Replaying earlier searches rebuilds state. That work grows with the conversation, even on a comparison turn.", "Turn      Time     MCP spans\n\n" + "\n".join(
        f'{t["turn"]:>4}   {t["ms"]:>5} ms     {len(t["actions"][0]["spans"]):>3}' for t in turns) + "\n\n0 provider tokens  ·  $0"
    yield "OpenRouter   /   prior run", "An optional illustration", "A separate run used culinary tags after the server rechecked the selection. The generated appearance cannot establish ingredients, quantities or diet compliance.", live / "dish.png"
    yield "Trace   /   prior run", "The cost of one image", "Provider latency sits inside the browser request. The complete fifth turn includes selection and illustration. Adding all three durations would count the same time twice.", f"""{provider['model']}

Turn 5          {archive[-1]['ms']} ms
Image request   {image['ms']} ms
Provider        {provider['ms']} ms

{provider['tokens']:,} reported tokens
${provider['usd']} reported cost"""
    yield "Implementation   /   chat.py", "When to retry", "A full first page can hide valid results behind conflicts. If fewer than three pass, the reviewer can widen the search once. The filters stay fixed.", inspect.getsource(review_candidates)
    yield "Implementation   /   recipe_tools.py", "A narrow tool", "The MCP client asks for recipes. The server validates bounds and opens the local database read-only. Keeping retry decisions in the reviewer makes that behavior testable.", Path("recipe_tools.py").read_text().split("def search_recipes", 1)[1].split("    return ")[0].split('"""')[-1].strip()
    yield "Regression   /   evaluate.py", "Nine reviewed slots", "Each prompt has three expected source IDs. The second number shows how many attempts the reviewer needed. This small development set cannot measure general relevance.", "\n\n".join(
        f"{r['prompt']}\n{r['hits']}/3 hits   ·   {r['attempts']} attempts\n{r['ids']}" for r in results)
    yield "Model judge   /   prior run", "Can the judge spot a guess?", "Qwen graded each synthetic control separately. The last digit flags the invented time. Joint grading had missed an error after the answers switched positions.", """Archived judge controls

1   Spanish reply
2   Addresses comparison
3   Respects missing evidence

111   Cannot tell which is faster
110   Invented ten-minute winner

Two calls   ·   $0.0000418"""
    yield "Verification", "Every short conflict sequence", "The bounded check enumerates all conflict patterns through length eight. It compares the returned IDs with the first three eligible records in order. Longer lists and model quality remain outside this check.", proof + "\nDepth 3  →  optional depth 24\n\nStable prefix backend\nSame filters throughout"
    yield "Counterexample", "When time is known", "Start fresh with only the half-hour limit. Eight indexed recipes have supported totals and three pass this filter. The first two now have enough evidence for a comparison.", local / "frame-6.png"
    yield "Comparison", "Ten beats twenty", "The first option reports twenty minutes and the second reports ten. The chat names the second without reordering the list. The same ordinal still identifies Kettle Corn.", local / "frame-7.png"
    yield "Selection", "Check the source", "The second choice opens record #1892466. Its reported total appears beside the recipe. This is a source claim and actual preparation time may vary.", local / "frame-8.png"
    yield "Boundaries", "What persists?", "Saving preferences is explicit. Reuse starts a new search on the same browser profile. The local spending ledger reserves funds before provider requests. Multiple hosts would need shared accounting.", """Browser preset
Language · filters · up to six terms

Local budget   $25
Text reserve   $0.01 per call
Image reserve  $0.10 per attempt

Local recording"""
    yield "Development", "Run the checks", "Start with the architecture decisions, follow each change in OpenSpec and rerun the local checks. Wider timing coverage needs more reviewed labels. Distribution still depends on source rights.", """ARCHITECTURE.md
openspec/changes/
DEMO.md

python3 -B evaluate.py
python3 -B verify_retries.py
python3 -B rehearse.py

TastyAI    /    Development sample"""


STYLE = """
body{margin:0;background:#133b32;color:#fff9e9;font:32px/1.48 system-ui}
header,footer{position:absolute;left:74px;right:74px;display:flex;justify-content:space-between}
header{top:55px;font:bold 42px Georgia}footer{bottom:52px;font-size:23px;color:#cfdfbe}
main{height:1080px;display:flex;align-items:center;gap:60px;padding:0 74px}
section{width:590px}h1{font:normal 74px/1.07 Georgia;margin:26px 0 40px}
label{color:#ffba86;font:bold 24px system-ui;text-transform:uppercase;letter-spacing:2px}
aside{width:1122px;height:830px;display:grid;place-items:center;border-radius:26px;background:#fbf8ef;color:#133b32;overflow:hidden}
img{max-width:1122px;max-height:830px}pre{white-space:pre-wrap;width:1030px;font:36px/1.5 monospace}
"""


def render(local, live):
    frames = list(scenes(local, live))
    output = Path(mkdtemp(dir="outputs", prefix="walkthrough-"))
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium")
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, offline=True)
        for n, (topic, title, caption, panel) in enumerate(frames, 1):
            if isinstance(panel, Path):
                content = f'<img src="data:image/png;base64,{base64.b64encode(panel.read_bytes()).decode()}">'
            else:
                size = 24 if topic.startswith("Implementation") else 36
                content = f'<pre style="font-size:{size}px">{escape(panel)}</pre>'
            page.set_content(f"""<style>{STYLE}</style><header>TastyAI<span>Development sample</span></header>
                <main><section><label>{escape(topic)}</label><h1>{escape(title)}</h1>{escape(caption)}</section>
                <aside>{content}</aside></main><footer>PRIVATE REVIEW<span>{n:02} / {len(frames)}</span></footer>""")
            if not page.evaluate("""() => [...document.images].every(i=>i.naturalWidth)
                && ['aside','pre','section'].every(s=>{
                  const e=document.querySelector(s)
                  return !e || (e.scrollWidth<=e.clientWidth && e.scrollHeight<=830)
                })"""):
                raise ValueError(title)
            page.screenshot(path=output / f"{n:02}.png")
        browser.close()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-framerate", "1/15", "-i", "%02d.png",
                    "-vf", "fps=2", "-c:v", "libx264", "-threads", "3", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", "TastyAI.mp4"], cwd=output, check=True)
    print(output / "TastyAI.mp4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("local", type=Path)
    parser.add_argument("live", type=Path)
    args = parser.parse_args()
    render(args.local, args.live)

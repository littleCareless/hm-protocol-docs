"""Build a self-contained searchable source reader from tracked text."""
import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
docs = {s: (root / s).read_text(encoding="utf-8") for s in paths
        if Path(s).suffix.lower() in {".md", ".csv", ".json"}}
page = """<!doctype html><html lang="zh"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>T3113C 研究资料</title>
<style>
body{margin:0;color:#193549;font:16px/1.65 system-ui;display:grid;grid-template-columns:30% 1fr}
aside,main{height:100vh;overflow:auto;padding:1rem;box-sizing:border-box}
aside{background:#eff5f7} input,button{width:100%;padding:.65rem;text-align:left;
border:0;background:white;color:inherit;font:inherit;overflow-wrap:anywhere}
button{background:transparent;cursor:pointer;font-size:14px}
button:hover,button.active{background:#16586b;color:white}
pre,h2{white-space:pre-wrap;overflow-wrap:anywhere}pre{font:inherit}
@media(max-width:700px){body{display:block}aside{height:35vh}main{height:65vh}}
</style><aside><strong>T3113C · 研究资料</strong>
<input type="search" placeholder="搜索路径或正文" aria-label="全文搜索">
<p></p><nav></nav></aside><main><h2></h2><pre></pre></main>
<script>
const docs = """ + json.dumps(docs, ensure_ascii=False).replace("<", r"\u003c") + """;
const el = s => document.querySelector(s);
function refresh(){
  const q = el('input').value.trim().toLowerCase();
  const paths = Object.keys(docs).filter(p => p.toLowerCase().includes(q)
    || docs[p].toLowerCase().includes(q));
  el('p').textContent = paths.length + ' 份资料';
  el('nav').replaceChildren();
  el('h2').textContent = paths.length ? '' : '未找到匹配资料';
  el('pre').textContent = '';
  for(const p of paths){
    const b = document.createElement('button');
    b.textContent = p;
    b.onclick = () => {
      el('.active')?.classList.remove('active');
      b.classList.add('active');
      el('h2').textContent = p;
      el('pre').textContent = docs[p];
      el('main').scrollTop = 0;
    };
    el('nav').append(b);
    if(p === paths[0] || p === 'README.md') b.click();
  }
}
el('input').oninput = refresh;
refresh();
</script></html>"""
out = root / "build" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page, encoding="utf-8")
print(out, len(docs), "documents")

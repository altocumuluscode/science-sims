import os
import re
from pathlib import Path

SIMS_DIR = Path("sims")
OUTPUT_FILE = Path("index.html")

cards = []
if SIMS_DIR.exists():
    for file in sorted(SIMS_DIR.glob("*.html")):
        content = file.read_text(encoding="utf-8", errors="ignore")
        # <title>タグから表示名を取得（なければファイル名を使う）
        match = re.search(r"<title>(.*?)</title>", content, re.IGNORECASE | re.DOTALL)
        title = match.group(1).strip() if match else file.stem
        
        cards.append(f"""
        <a class="card" href="sims/{file.name}">
            <div class="title">{title}</div>
            <div class="meta">{file.name}</div>
        </a>
        """)

cards_html = "\n".join(cards) if cards else "<p>まだシミュレーションが登録されていません。</p>"

html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>理科シミュレーション一覧</title>
<style>
  body {{ font-family: sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; background: #f4f7f6; color: #333; }}
  h1 {{ text-align: center; color: #1a73e8; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 16px; margin-top: 24px; }}
  .card {{ display: block; background: #fff; padding: 20px; border-radius: 12px; text-decoration: none; color: inherit; box-shadow: 0 2px 6px rgba(0,0,0,0.08); transition: transform 0.15s; }}
  .card:hover {{ transform: translateY(-3px); box-shadow: 0 4px 12px rgba(0,0,0,0.12); }}
  .title {{ font-size: 1.15em; font-weight: bold; margin-bottom: 8px; color: #1a73e8; }}
  .meta {{ font-size: 0.85em; color: #666; }}
</style>
</head>
<body>
  <h1>🔬 理科シミュレーション一覧</h1>
  <div class="grid">
    {cards_html}
  </div>
</body>
</html>
"""

OUTPUT_FILE.write_text(html, encoding="utf-8")

import html as html_lib
import re
from pathlib import Path

SIMS_DIR = Path("sims")
OUTPUT_FILE = Path("index.html")

items = []
if SIMS_DIR.exists():
    for file in sorted(SIMS_DIR.glob("*.html")):
        content = file.read_text(encoding="utf-8", errors="ignore")
        match = re.search(r"<title>(.*?)</title>", content, re.IGNORECASE | re.DOTALL)
        title = match.group(1).strip() if match else file.stem
        # HTMLエスケープ（安全な表示のため）
        safe_title = html_lib.escape(title)
        safe_stem = html_lib.escape(file.stem)
        href = f"sims/{file.name}"

        # ファイル名から学年などのタグを自動抽出（例: "2年_オームの法則" -> "2年"）
        badge = "シミュレーション"
        if "_" in file.stem:
            badge = html_lib.escape(file.stem.split("_")[0])

        items.append({
            "title": safe_title,
            "stem": safe_stem,
            "href": href,
            "badge": badge,
            "search": f"{safe_title} {safe_stem}".lower()
        })

cards_html = ""
for item in items:
    cards_html += f"""
        <a class="card" href="{item['href']}" data-search="{item['search']}">
            <div class="card-top">
                <span class="badge">{item['badge']}</span>
                <span class="arrow" aria-hidden="true">→</span>
            </div>
            <h2 class="card-title">{item['title']}</h2>
            <p class="card-meta">{item['stem']}</p>
        </a>
    """

if not cards_html:
    cards_html = '<div class="empty">まだシミュレーションが登録されていません。<br><span>sims/ フォルダにHTMLファイルを追加すると自動でここに表示されます。</span></div>'

count_text = f"{len(items)} 件のシミュレーション"

html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>理科シミュレーション一覧</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700&family=Noto+Sans+JP:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg: #f8fafc;
    --surface: #ffffff;
    --text: #0f172a;
    --text-muted: #64748b;
    --primary: #2563eb;
    --primary-soft: #eff6ff;
    --border: #e2e8f0;
    --shadow: 0 4px 6px -1px rgba(15, 23, 42, 0.04), 0 2px 4px -2px rgba(15, 23, 42, 0.03);
    --shadow-hover: 0 12px 24px -6px rgba(37, 99, 235, 0.14), 0 4px 8px -4px rgba(15, 23, 42, 0.06);
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}

  body {{
    font-family: 'Inter', 'Noto Sans JP', -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }}

  .hero {{
    background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 55%, #0ea5e9 100%);
    color: #fff;
    padding: 56px 24px 64px;
    text-align: center;
  }}

  .hero-inner {{
    max-width: 720px;
    margin: 0 auto;
  }}

  .hero-pill {{
    display: inline-block;
    background: rgba(255, 255, 255, 0.18);
    backdrop-filter: blur(8px);
    padding: 4px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 500;
    letter-spacing: 0.04em;
    margin-bottom: 16px;
  }}

  .hero h1 {{
    font-size: clamp(1.75rem, 4vw, 2.5rem);
    font-weight: 700;
    letter-spacing: -0.02em;
    margin-bottom: 10px;
  }}

  .hero p {{
    font-size: 0.95rem;
    color: rgba(255, 255, 255, 0.88);
  }}

  .container {{
    max-width: 1040px;
    width: 100%;
    margin: -28px auto 0;
    padding: 0 20px 64px;
    flex: 1;
  }}

  .toolbar {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 12px 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
    box-shadow: 0 8px 20px -8px rgba(15, 23, 42, 0.08);
    margin-bottom: 28px;
  }}

  .search-wrap {{
    position: relative;
    flex: 1;
    min-width: 220px;
  }}

  .search-icon {{
    position: absolute;
    left: 14px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-muted);
    font-size: 0.95rem;
    pointer-events: none;
  }}

  #searchInput {{
    width: 100%;
    border: 1px solid var(--border);
    background: var(--bg);
    border-radius: 10px;
    padding: 10px 14px 10px 40px;
    font-size: 0.95rem;
    font-family: inherit;
    color: var(--text);
    transition: border-color 0.2s, box-shadow 0.2s, background 0.2s;
  }}

  #searchInput:focus {{
    outline: none;
    background: #fff;
    border-color: var(--primary);
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
  }}

  .count {{
    font-size: 0.85rem;
    font-weight: 500;
    color: var(--text-muted);
    padding: 0 8px;
    white-space: nowrap;
  }}

  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 20px;
  }}

  .card {{
    display: flex;
    flex-direction: column;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 22px;
    text-decoration: none;
    color: inherit;
    box-shadow: var(--shadow);
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
  }}

  .card:hover {{
    transform: translateY(-4px);
    box-shadow: var(--shadow-hover);
    border-color: #bfdbfe;
  }}

  .card-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
  }}

  .badge {{
    display: inline-block;
    background: var(--primary-soft);
    color: var(--primary);
    font-size: 0.75rem;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
  }}

  .arrow {{
    color: #94a3b8;
    font-size: 1.1rem;
    transition: transform 0.2s ease, color 0.2s ease;
  }}

  .card:hover .arrow {{
    transform: translateX(4px);
    color: var(--primary);
  }}

  .card-title {{
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 6px;
    line-height: 1.4;
  }}

  .card-meta {{
    font-size: 0.82rem;
    color: var(--text-muted);
    margin-top: auto;
    padding-top: 8px;
  }}

  .empty {{
    grid-column: 1 / -1;
    text-align: center;
    background: var(--surface);
    border: 1px dashed var(--border);
    border-radius: 16px;
    padding: 48px 24px;
    color: var(--text-muted);
    font-size: 1rem;
  }}

  .empty span {{
    display: block;
    font-size: 0.85rem;
    margin-top: 6px;
  }}

  footer {{
    text-align: center;
    padding: 24px;
    font-size: 0.8rem;
    color: #94a3b8;
  }}

  @media (max-width: 640px) {{
    .hero {{ padding: 40px 20px 52px; }}
    .toolbar {{ padding: 10px 12px; }}
    .grid {{ grid-template-columns: 1fr; gap: 14px; }}
  }}
</style>
</head>
<body>
  <header class="hero">
    <div class="hero-inner">
      <div class="hero-pill">Interactive Science Lab</div>
      <h1>理科シミュレーション一覧</h1>
      <p>タブレットで触って学べる、授業用シミュレーター集</p>
    </div>
  </header>

  <main class="container">
    <div class="toolbar">
      <div class="search-wrap">
        <span class="search-icon">🔍</span>
        <input type="text" id="searchInput" placeholder="キーワードで探す（例：回路、光、2年）" autocomplete="off">
      </div>
      <div class="count" id="countLabel">{count_text}</div>
    </div>

    <div class="grid" id="cardGrid">
      {cards_html}
    </div>
  </main>

  <footer>Science Simulations Portal</footer>

  <script>
    const input = document.getElementById('searchInput');
    const cards = Array.from(document.querySelectorAll('.card'));
    const countLabel = document.getElementById('countLabel');

    input.addEventListener('input', () => {{
      const q = input.value.trim().toLowerCase();
      let visible = 0;
      cards.forEach(card => {{
        const text = card.dataset.search || '';
        const match = text.includes(q);
        card.style.display = match ? 'flex' : 'none';
        if (match) visible++;
      }});
      countLabel.textContent = `${{visible}} 件のシミュレーション`;
    }});
  </script>
</body>
</html>
"""

OUTPUT_FILE.write_text(html, encoding="utf-8")

import html as html_lib
import re
from pathlib import Path

SIMS_DIR = Path("sims")
OUTPUT_FILE = Path("index.html")

# 単元名やキーワードから4分野へ自動マッピングする辞書
FIELD_KEYWORDS = {
    "物理": ["物理", "光", "音", "力", "圧力", "電気", "電流", "電圧", "回路", "磁石", "電磁", "運動", "エネルギー", "仕事", "ばね", "レンズ"],
    "化学": ["化学", "物質", "気体", "水溶液", "状態変化", "原子", "分子", "化学変化", "化学反応", "酸化", "還元", "イオン", "酸", "アルカリ", "中和", "電池"],
    "生物": ["生物", "植物", "光合成", "細胞", "動物", "消化", "呼吸", "血液", "感覚", "刺激", "遺伝", "生殖", "生態", "進化", "分類"],
    "地学": ["地学", "火山", "地震", "地層", "化石", "天気", "気象", "気圧", "前線", "湿度", "天体", "宇宙", "星", "太陽", "月", "惑星", "自転", "公転"],
}

FIELD_COLORS = {
    "物理": ("#eff6ff", "#1d4ed8"), # 青
    "化学": ("#fff7ed", "#c2410c"), # オレンジ
    "生物": ("#f0fdf4", "#15803d"), # 緑
    "地学": ("#faf5ff", "#7e22ce"), # 紫
    "その他": ("#f1f5f9", "#475569"), # グレー
}

def detect_grade(text: str) -> str:
    m = re.search(r"([1-3１-３])\s*年", text)
    if m:
        num = m.group(1).translate(str.maketrans("１２３", "123"))
        return f"{num}年"
    return "その他"

def detect_field(text: str) -> str:
    for field, keywords in FIELD_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            return field
    return "その他"

items = []
if SIMS_DIR.exists():
    for file in sorted(SIMS_DIR.glob("*.html")):
        content = file.read_text(encoding="utf-8", errors="ignore")
        match = re.search(r"<title>(.*?)</title>", content, re.IGNORECASE | re.DOTALL)
        title = match.group(1).strip() if match else file.stem

        stem = file.stem
        parts = stem.split("_")

        # ファイル名とタイトルの両方から学年・分野を判定
        grade = detect_grade(stem)
        if grade == "その他":
            grade = detect_grade(title)

        field = detect_field(stem)
        if field == "その他":
            field = detect_field(title)

        # カード下部に表示する単元・サブ情報
        unit_text = parts[1] if len(parts) >= 3 else stem
        safe_title = html_lib.escape(title)
        safe_unit = html_lib.escape(unit_text)
        safe_stem = html_lib.escape(stem)
        bg_color, fg_color = FIELD_COLORS.get(field, FIELD_COLORS["その他"])

        items.append({
            "title": safe_title,
            "unit": safe_unit,
            "stem": safe_stem,
            "href": f"sims/{file.name}",
            "grade": grade,
            "field": field,
            "bg": bg_color,
            "fg": fg_color,
            "search": f"{safe_title} {safe_stem} {grade} {field}".lower(),
        })

cards_html = ""
for item in items:
    cards_html += f"""
        <a class="card" href="{item['href']}" data-grade="{item['grade']}" data-field="{item['field']}" data-search="{item['search']}">
            <div class="card-top">
                <div class="badges">
                    <span class="badge grade-badge">{item['grade']}</span>
                    <span class="badge field-badge" style="background:{item['bg']};color:{item['fg']};">{item['field']}</span>
                </div>
                <span class="arrow" aria-hidden="true">→</span>
            </div>
            <h2 class="card-title">{item['title']}</h2>
            <p class="card-meta">{item['unit']}</p>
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
    padding: 52px 24px 64px;
    text-align: center;
  }}

  .hero-inner {{ max-width: 720px; margin: 0 auto; }}

  .hero-pill {{
    display: inline-block;
    background: rgba(255, 255, 255, 0.18);
    backdrop-filter: blur(8px);
    padding: 4px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 500;
    letter-spacing: 0.04em;
    margin-bottom: 14px;
  }}

  .hero h1 {{
    font-size: clamp(1.75rem, 4vw, 2.4rem);
    font-weight: 700;
    letter-spacing: -0.02em;
    margin-bottom: 8px;
  }}

  .hero p {{
    font-size: 0.95rem;
    color: rgba(255, 255, 255, 0.88);
  }}

  .container {{
    max-width: 1040px;
    width: 100%;
    margin: -30px auto 0;
    padding: 0 20px 64px;
    flex: 1;
  }}

  .toolbar {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 16px;
    box-shadow: 0 8px 20px -8px rgba(15, 23, 42, 0.08);
    margin-bottom: 24px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}

  .search-row {{
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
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
    padding: 0 4px;
    white-space: nowrap;
  }}

  .filter-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px 20px;
    align-items: center;
  }}

  .filter-group {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
  }}

  .filter-label {{
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--text-muted);
    margin-right: 4px;
  }}

  .chip {{
    border: 1px solid var(--border);
    background: #fff;
    color: var(--text-muted);
    font-size: 0.82rem;
    font-weight: 500;
    padding: 5px 12px;
    border-radius: 999px;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.15s ease;
  }}

  .chip:hover {{
    border-color: #cbd5e1;
    color: var(--text);
  }}

  .chip.active {{
    background: var(--primary);
    border-color: var(--primary);
    color: #fff;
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

  .badges {{
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }}

  .badge {{
    display: inline-block;
    font-size: 0.75rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
  }}

  .grade-badge {{
    background: #f1f5f9;
    color: #334155;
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

  .no-match {{
    display: none;
    grid-column: 1 / -1;
    text-align: center;
    padding: 40px 20px;
    color: var(--text-muted);
  }}

  footer {{
    text-align: center;
    padding: 24px;
    font-size: 0.8rem;
    color: #94a3b8;
  }}

  @media (max-width: 640px) {{
    .hero {{ padding: 40px 20px 52px; }}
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
      <div class="search-row">
        <div class="search-wrap">
          <span class="search-icon">🔍</span>
          <input type="text" id="searchInput" placeholder="キーワードで探す（例：回路、光、イオン）" autocomplete="off">
        </div>
        <div class="count" id="countLabel">{count_text}</div>
      </div>

      <div class="filter-row">
        <div class="filter-group" id="gradeFilters">
          <span class="filter-label">学年</span>
          <button class="chip active" data-value="all">すべて</button>
          <button class="chip" data-value="1年">1年</button>
          <button class="chip" data-value="2年">2年</button>
          <button class="chip" data-value="3年">3年</button>
        </div>
        <div class="filter-group" id="fieldFilters">
          <span class="filter-label">分野</span>
          <button class="chip active" data-value="all">すべて</button>
          <button class="chip" data-value="物理">物理</button>
          <button class="chip" data-value="化学">化学</button>
          <button class="chip" data-value="生物">生物</button>
          <button class="chip" data-value="地学">地学</button>
        </div>
      </div>
    </div>

    <div class="grid" id="cardGrid">
      {cards_html}
      <div class="no-match" id="noMatch">条件に一致するシミュレーションが見つかりませんでした。</div>
    </div>
  </main>

  <footer>Science Simulations Portal</footer>

  <script>
    const input = document.getElementById('searchInput');
    const cards = Array.from(document.querySelectorAll('.card'));
    const countLabel = document.getElementById('countLabel');
    const noMatch = document.getElementById('noMatch');

    let selectedGrade = 'all';
    let selectedField = 'all';

    function applyFilters() {{
      const q = input.value.trim().toLowerCase();
      let visible = 0;

      cards.forEach(card => {{
        const matchGrade = selectedGrade === 'all' || card.dataset.grade === selectedGrade;
        const matchField = selectedField === 'all' || card.dataset.field === selectedField;
        const matchText = (card.dataset.search || '').includes(q);
        const show = matchGrade && matchField && matchText;

        card.style.display = show ? 'flex' : 'none';
        if (show) visible++;
      }});

      countLabel.textContent = `${{visible}} 件のシミュレーション`;
      noMatch.style.display = (cards.length > 0 && visible === 0) ? 'block' : 'none';
    }}

    input.addEventListener('input', applyFilters);

    document.querySelectorAll('#gradeFilters .chip').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('#gradeFilters .chip').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        selectedGrade = btn.dataset.value;
        applyFilters();
      }});
    }});

    document.querySelectorAll('#fieldFilters .chip').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('#fieldFilters .chip').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        selectedField = btn.dataset.value;
        applyFilters();
      }});
    }});
  </script>
</body>
</html>
"""

OUTPUT_FILE.write_text(html, encoding="utf-8")

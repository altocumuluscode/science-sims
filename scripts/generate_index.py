import html as html_lib
import re
from pathlib import Path

SIMS_DIR = Path("sims")
OUTPUT_FILE = Path("index.html")

# お問い合わせフォームURL
CONTACT_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSeHzGCuj9Yl1GYeOHHa8DvAzL3A7oLjgDy17BoUu3a-3ZX_1Q/viewform?usp=publish-editor"

# 単元名やキーワードから4分野へ自動マッピングする辞書
FIELD_KEYWORDS = {
    "物理": ["物理", "光", "音", "力", "圧力", "電気", "電流", "電圧", "回路", "磁石", "電磁", "運動", "エネルギー", "仕事", "ばね", "レンズ"],
    "化学": ["化学", "物質", "気体", "水溶液", "状態変化", "原子", "分子", "化学変化", "化学反応", "酸化", "還元", "イオン", "酸", "アルカリ", "中和", "電池"],
    "生物": ["生物", "植物", "光合成", "細胞", "動物", "消化", "呼吸", "血液", "感覚", "刺激", "遺伝", "生殖", "生態", "進化", "分類"],
    "地学": ["地学", "火山", "地震", "地層", "化石", "天気", "気象", "気圧", "前線", "湿度", "天体", "宇宙", "星", "太陽", "月", "惑星", "自転", "公転"],
}

# ダークテーマに馴染む落ち着いたバッジ配色（背景, 文字色, 枠線）
FIELD_COLORS = {
    "物理": ("rgba(56, 189, 248, 0.14)", "#7dd3fc", "rgba(56, 189, 248, 0.3)"),  # 水色
    "化学": ("rgba(251, 146, 60, 0.14)", "#fdba74", "rgba(251, 146, 60, 0.3)"),  # オレンジ
    "生物": ("rgba(74, 222, 128, 0.14)", "#86efac", "rgba(74, 222, 128, 0.3)"),  # 緑
    "地学": ("rgba(192, 132, 252, 0.14)", "#d8b4fe", "rgba(192, 132, 252, 0.3)"), # 紫
    "その他": ("rgba(148, 163, 184, 0.14)", "#cbd5e1", "rgba(148, 163, 184, 0.3)"),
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
        stem = file.stem
        display_name = html_lib.escape(stem)
        grade = detect_grade(stem)
        field = detect_field(stem)

        bg_color, fg_color, border_color = FIELD_COLORS.get(field, FIELD_COLORS["その他"])

        items.append({
            "name": display_name,
            "href": f"sims/{file.name}",
            "grade": grade,
            "field": field,
            "bg": bg_color,
            "fg": fg_color,
            "border": border_color,
            "search": f"{display_name} {grade} {field}".lower(),
        })

rows_html = ""
for item in items:
    rows_html += f"""
        <a class="list-item" href="{item['href']}" data-grade="{item['grade']}" data-field="{item['field']}" data-search="{item['search']}">
            <div class="item-badges">
                <span class="badge grade-badge">{item['grade']}</span>
                <span class="badge field-badge" style="background:{item['bg']};color:{item['fg']};border-color:{item['border']};">{item['field']}</span>
            </div>
            <div class="item-title">{item['name']}</div>
            <div class="item-arrow" aria-hidden="true">開く →</div>
        </a>
    """

if not rows_html:
    rows_html = '<div class="empty">まだシミュレーションが登録されていません。<br><span>sims/ フォルダにHTMLファイルを追加すると自動で一覧に追加されます。</span></div>'

count_text = f"{len(items)} 件"

html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>理科シミュレーション一覧</title>
<link rel="icon" href="icon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700&family=Noto+Sans+JP:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg: #0f172a;
    --surface: #1e293b;
    --surface-hover: #263449;
    --text: #f1f5f9;
    --text-muted: #94a3b8;
    --border: #334155;
    --primary: #38bdf8;
    --primary-bg: rgba(56, 189, 248, 0.16);
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}

  body {{
    font-family: 'Inter', 'Noto Sans JP', -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }}

  .header {{
    border-bottom: 1px solid var(--border);
    background: rgba(15, 23, 42, 0.85);
    backdrop-filter: blur(10px);
    padding: 32px 20px 28px;
  }}

  .header-inner {{
    max-width: 960px;
    margin: 0 auto;
  }}

  .header h1 {{
    font-size: clamp(1.5rem, 3.2vw, 2rem);
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--text);
    margin-bottom: 6px;
  }}

  .header p {{
    font-size: 0.92rem;
    color: var(--text-muted);
  }}

  .container {{
    max-width: 960px;
    width: 100%;
    margin: 0 auto;
    padding: 24px 20px 48px;
    flex: 1;
  }}

  .toolbar {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 20px;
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
    min-width: 200px;
  }}

  .search-icon {{
    position: absolute;
    left: 12px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-muted);
    font-size: 0.9rem;
    pointer-events: none;
  }}

  #searchInput {{
    width: 100%;
    border: 1px solid var(--border);
    background: var(--bg);
    border-radius: 10px;
    padding: 10px 14px 10px 38px;
    font-size: 0.95rem;
    font-family: inherit;
    color: var(--text);
    transition: border-color 0.2s, box-shadow 0.2s;
  }}

  #searchInput::placeholder {{ color: #64748b; }}

  #searchInput:focus {{
    outline: none;
    border-color: var(--primary);
    box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.2);
  }}

  .count {{
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--text-muted);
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
    background: transparent;
    color: var(--text-muted);
    font-size: 0.82rem;
    font-weight: 500;
    padding: 4px 12px;
    border-radius: 999px;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.15s ease;
  }}

  .chip:hover {{
    border-color: #475569;
    color: var(--text);
    background: rgba(255, 255, 255, 0.04);
  }}

  .chip.active {{
    background: var(--primary-bg);
    border-color: var(--primary);
    color: var(--primary);
    font-weight: 600;
  }}

  .list {{
    display: flex;
    flex-direction: column;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
  }}

  .list-item {{
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 16px 20px;
    text-decoration: none;
    color: inherit;
    border-bottom: 1px solid var(--border);
    transition: background-color 0.15s ease;
  }}

  .list-item:last-of-type {{
    border-bottom: none;
  }}

  .list-item:hover {{
    background: var(--surface-hover);
  }}

  .item-badges {{
    display: flex;
    gap: 6px;
    flex-shrink: 0;
  }}

  .badge {{
    display: inline-block;
    font-size: 0.74rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    border: 1px solid transparent;
    white-space: nowrap;
  }}

  .grade-badge {{
    background: rgba(148, 163, 184, 0.14);
    color: #e2e8f0;
    border-color: rgba(148, 163, 184, 0.25);
  }}

  .item-title {{
    font-size: 1rem;
    font-weight: 500;
    color: var(--text);
    flex: 1;
    min-width: 0;
    word-break: break-word;
  }}

  .item-arrow {{
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--primary);
    white-space: nowrap;
    flex-shrink: 0;
    opacity: 0.85;
    transition: transform 0.15s ease, opacity 0.15s ease;
  }}

  .list-item:hover .item-arrow {{
    transform: translateX(3px);
    opacity: 1;
  }}

  .empty, .no-match {{
    text-align: center;
    padding: 40px 20px;
    color: var(--text-muted);
    font-size: 0.95rem;
  }}

  .empty span {{
    display: block;
    font-size: 0.85rem;
    margin-top: 6px;
  }}

  .no-match {{ display: none; }}

  footer {{
    border-top: 1px solid var(--border);
    background: rgba(15, 23, 42, 0.6);
    padding: 28px 20px;
  }}

  .author-card {{
    max-width: 960px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    gap: 16px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px 20px;
  }}

  .author-icon {{
    width: 60px;
    height: 60px;
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid var(--border);
    flex-shrink: 0;
    background: #fff;
  }}

  .author-info {{
    flex: 1;
    min-width: 0;
  }}

  .author-name {{
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 4px;
  }}

  .author-desc {{
    font-size: 0.86rem;
    color: var(--text-muted);
    line-height: 1.6;
  }}

  .contact-link {{
    color: var(--primary);
    text-decoration: none;
    font-weight: 600;
    border-bottom: 1px solid rgba(56, 189, 248, 0.4);
    transition: opacity 0.15s ease;
  }}

  .contact-link:hover {{
    opacity: 0.8;
  }}

  @media (max-width: 640px) {{
    .list-item {{
      flex-direction: column;
      align-items: flex-start;
      gap: 8px;
      padding: 14px 16px;
    }}
    .item-arrow {{
      align-self: flex-end;
      font-size: 0.82rem;
    }}
    .author-card {{
      flex-direction: column;
      text-align: center;
      padding: 20px 16px;
    }}
  }}
</style>
</head>
<body>
  <header class="header">
    <div class="header-inner">
      <h1>理科シミュレーション一覧</h1>
      <p>ファイル名から学年・分野を自動分類。タップしてすぐ使えます。</p>
    </div>
  </header>

  <main class="container">
    <div class="toolbar">
      <div class="search-row">
        <div class="search-wrap">
          <span class="search-icon">🔍</span>
          <input type="text" id="searchInput" placeholder="キーワードで絞り込み（例：回路、光、イオン）" autocomplete="off">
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

    <div class="list" id="simList">
      {rows_html}
      <div class="no-match" id="noMatch">条件に一致するシミュレーションが見つかりませんでした。</div>
    </div>
  </main>

  <footer>
    <div class="author-card">
      <img src="icon.png" alt="にじますのアイコン" class="author-icon">
      <div class="author-info">
        <div class="author-name">作成者：にじます</div>
        <p class="author-desc">
          千葉県の理科教員である「にじます」が作成しています。間違いを発見したときや、何か御用の方は<a class="contact-link" href="{CONTACT_FORM_URL}" target="_blank" rel="noopener noreferrer">こちらのお問い合わせフォーム</a>よりご連絡ください。
        </p>
      </div>
    </div>
  </footer>

  <script>
    const input = document.getElementById('searchInput');
    const items = Array.from(document.querySelectorAll('.list-item'));
    const countLabel = document.getElementById('countLabel');
    const noMatch = document.getElementById('noMatch');

    let selectedGrade = 'all';
    let selectedField = 'all';

    function applyFilters() {{
      const q = input.value.trim().toLowerCase();
      let visible = 0;

      items.forEach(item => {{
        const matchGrade = selectedGrade === 'all' || item.dataset.grade === selectedGrade;
        const matchField = selectedField === 'all' || item.dataset.field === selectedField;
        const matchText = (item.dataset.search || '').includes(q);
        const show = matchGrade && matchField && matchText;

        item.style.display = show ? 'flex' : 'none';
        if (show) visible++;
      }});

      countLabel.textContent = `${{visible}} 件`;
      noMatch.style.display = (items.length > 0 && visible === 0) ? 'block' : 'none';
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

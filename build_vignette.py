"""
Build the ACRER Python Vignette HTML document from ACRER_Python_vignette.md.
Supports Python `markdown` (including Markdown_1.0.1 if present) or a built-in
GitHub-Flavored Markdown + LaTeX math + Table of Contents HTML compiler.
"""

import html
import re
from pathlib import Path


def _slugify(text: str) -> str:
    clean = re.sub(r"<[^>]+>", "", text)
    clean = re.sub(r"[^\w\s-]", "", clean).strip().lower()
    return re.sub(r"[\s]+", "-", clean)


def _format_inline(text: str) -> str:
    # Protect inline math $...$ and code `...`
    tokens = []

    def save_token(match):
        tokens.append(match.group(0))
        return f"@@TOKEN_{len(tokens) - 1}@@"

    # Inline code
    text = re.sub(r"`([^`]+)`", lambda m: save_token_str(f"<code>{html.escape(m.group(1))}</code>"), text)
    # Inline math
    text = re.sub(r"\$([^\$]+)\$", lambda m: save_token_str(f"\\({m.group(1)}\\)"), text)

    # Bold & italic
    text = re.sub(r"\*\*([^\*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^\*]+)\*", r"<em>\1</em>", text)

    for idx, tok in enumerate(tokens):
        text = text.replace(f"@@TOKEN_{idx}@@", tok)
    return text


def render_markdown_to_html(md_text: str):
    """
    Convert ACRER_Python_vignette.md into HTML body + TOC items, preserving
    display/inline LaTeX math, GFM tables, and fenced Python code blocks.
    """
    lines = md_text.splitlines()
    html_out = []
    toc_items = []

    in_code = False
    code_lang = ""
    code_buf = []

    in_math = False
    math_buf = []

    in_table = False
    table_rows = []

    in_list = None  # 'ul' or 'ol'

    def close_list():
        nonlocal in_list
        if in_list:
            html_out.append(f"</{in_list}>")
            in_list = None

    def flush_table():
        nonlocal in_table, table_rows
        if not in_table or not table_rows:
            return
        html_out.append('<div class="table-wrap"><table class="vignette-table">')
        header = [c.strip() for c in table_rows[0].strip("|").split("|")]
        aligns = []
        if len(table_rows) > 1:
            sep_cells = [c.strip() for c in table_rows[1].strip("|").split("|")]
            for sc in sep_cells:
                if sc.startswith(":") and sc.endswith(":"):
                    aligns.append("center")
                elif sc.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
        else:
            aligns = ["left"] * len(header)

        html_out.append("<thead><tr>")
        for idx, h in enumerate(header):
            al = aligns[idx] if idx < len(aligns) else "left"
            html_out.append(f'<th style="text-align:{al}">{_format_inline_safe(h)}</th>')
        html_out.append("</tr></thead><tbody>")

        for r_line in table_rows[2:]:
            cells = [c.strip() for c in r_line.strip("|").split("|")]
            html_out.append("<tr>")
            for idx, c in enumerate(cells):
                al = aligns[idx] if idx < len(aligns) else "left"
                html_out.append(f'<td style="text-align:{al}">{_format_inline_safe(c)}</td>')
            html_out.append("</tr>")

        html_out.append("</tbody></table></div>")
        in_table = False
        table_rows = []

    for line in lines:
        # Fenced code blocks
        if line.strip().startswith("```"):
            close_list()
            flush_table()
            if not in_code:
                in_code = True
                code_lang = line.strip()[3:].strip() or "python"
                code_buf = []
            else:
                code_str = html.escape("\n".join(code_buf))
                html_out.append(f'<pre class="code-block"><code class="language-{code_lang}">{code_str}</code></pre>')
                in_code = False
            continue

        if in_code:
            code_buf.append(line)
            continue

        # Multi-line or single-line $$ math block
        stripped = line.strip()
        if stripped.startswith("$$"):
            close_list()
            flush_table()
            if stripped.endswith("$$") and len(stripped) > 4:
                html_out.append(f'<div class="math-block">\\[{stripped[2:-2]}\\]</div>')
                continue
            if not in_math:
                in_math = True
                math_buf = [stripped[2:]]
            else:
                math_buf.append(stripped[:-2])
                html_out.append('<div class="math-block">\\[\n' + "\n".join(math_buf) + "\n\\]</div>")
                in_math = False
            continue

        if in_math:
            if stripped.endswith("$$"):
                math_buf.append(stripped[:-2])
                html_out.append('<div class="math-block">\\[\n' + "\n".join(math_buf) + "\n\\]</div>")
                in_math = False
            else:
                math_buf.append(line)
            continue

        # Table rows
        if stripped.startswith("|") and stripped.endswith("|"):
            close_list()
            in_table = True
            table_rows.append(stripped)
            continue
        else:
            flush_table()

        if not stripped:
            close_list()
            continue

        if stripped == "---":
            close_list()
            html_out.append("<hr />")
            continue

        # Headings
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            close_list()
            level = len(m_h.group(1))
            title_raw = m_h.group(2)
            slug = _slugify(title_raw)
            title_html = _format_inline_safe(title_raw)
            html_out.append(f'<h{level} id="{slug}">{title_html}</h{level}>')
            if level in (2, 3):
                toc_items.append((level, slug, re.sub(r"<[^>]+>", "", title_html)))
            continue

        # Unordered list
        m_ul = re.match(r"^[-*]\s+(.*)$", stripped)
        if m_ul:
            if in_list != "ul":
                close_list()
                html_out.append("<ul>")
                in_list = "ul"
            html_out.append(f"<li>{_format_inline_safe(m_ul.group(1))}</li>")
            continue

        # Ordered list
        m_ol = re.match(r"^\d+\.\s+(.*)$", stripped)
        if m_ol:
            if in_list != "ol":
                close_list()
                html_out.append("<ol>")
                in_list = "ol"
            html_out.append(f"<li>{_format_inline_safe(m_ol.group(1))}</li>")
            continue

        close_list()
        html_out.append(f"<p>{_format_inline_safe(stripped)}</p>")

    close_list()
    flush_table()
    return "\n".join(html_out), toc_items


def _format_inline_safe(text: str) -> str:
    tokens = []

    def save_tok(s: str) -> str:
        tokens.append(s)
        return f"@@TOK_{len(tokens) - 1}@@"

    text = re.sub(r"`([^`]+)`", lambda m: save_tok(f"<code>{html.escape(m.group(1))}</code>"), text)
    text = re.sub(r"\$([^\$]+)\$", lambda m: save_tok(f"\\({m.group(1)}\\)"), text)
    text = re.sub(r"\*\*([^\*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^\*]+)\*", r"<em>\1</em>", text)

    for idx, tok in enumerate(tokens):
        text = text.replace(f"@@TOK_{idx}@@", tok)
    return text


def build_vignette_html():
    vignette_dir = Path(__file__).resolve().parent
    md_path = vignette_dir / "ACRER_Python_vignette.md"
    md_text = md_path.read_text(encoding="utf-8")

    body_html, toc_items = render_markdown_to_html(md_text)

    toc_links = []
    for level, slug, label in toc_items:
        cls = "toc-h2" if level == 2 else "toc-h3"
        toc_links.append(f'<a class="toc-link {cls}" href="#{slug}">{html.escape(label)}</a>')

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Accessibility Model for Urban Recreation (acrer Python Vignette)</title>
<script>
window.MathJax = {{
  tex: {{
    inlineMath: [['\\\\(', '\\\\)']],
    displayMath: [['\\\\[', '\\\\]']]
  }}
}};
</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
<style>
  :root {{
    --united-primary: #e95420;
    --united-dark: #772953;
    --text-main: #2c3e50;
    --bg-light: #fafafa;
  }}
  * {{
    box-sizing: border-box;
  }}
  body {{
    margin: 0;
    font-family: "Ubuntu", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: var(--text-main);
    background: #ffffff;
    line-height: 1.65;
  }}
  .page-wrapper {{
    display: flex;
    max-width: 1260px;
    margin: 0 auto;
    padding: 28px 24px 64px 24px;
    gap: 36px;
  }}
  .toc-sidebar {{
    width: 280px;
    flex-shrink: 0;
    position: sticky;
    top: 24px;
    align-self: flex-start;
    max-height: calc(100vh - 48px);
    overflow-y: auto;
    background: #fdfdfd;
    border: 1px solid #e5e7eb;
    border-top: 4px solid var(--united-primary);
    border-radius: 6px;
    padding: 14px 16px;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
  }}
  .toc-title {{
    font-weight: 700;
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--united-dark);
    margin: 0 0 10px 0;
    padding-bottom: 6px;
    border-bottom: 1px solid #e5e7eb;
  }}
  .toc-link {{
    display: block;
    text-decoration: none;
    color: #374151;
    font-size: 13px;
    padding: 5px 8px;
    border-radius: 4px;
    line-height: 1.35;
    transition: background 0.15s, color 0.15s;
  }}
  .toc-link:hover {{
    background: #fff3ee;
    color: var(--united-primary);
  }}
  .toc-h3 {{
    padding-left: 20px;
    font-size: 12.2px;
    color: #6b7280;
  }}
  .main-content {{
    flex: 1;
    min-width: 0;
  }}
  h1 {{
    font-size: 28px;
    color: var(--united-dark);
    border-bottom: 2px solid var(--united-primary);
    padding-bottom: 10px;
    margin-top: 0;
  }}
  h2 {{
    font-size: 21px;
    color: var(--united-primary);
    margin-top: 34px;
    margin-bottom: 12px;
    border-bottom: 1px solid #f1f1f1;
    padding-bottom: 6px;
  }}
  h3 {{
    font-size: 17px;
    color: var(--united-dark);
    margin-top: 24px;
    margin-bottom: 8px;
  }}
  h4 {{
    font-size: 14.5px;
    color: #374151;
    margin-top: 18px;
    margin-bottom: 8px;
  }}
  p, li {{
    font-size: 15px;
  }}
  ul, ol {{
    padding-left: 24px;
  }}
  li {{
    margin-bottom: 5px;
  }}
  hr {{
    border: 0;
    border-top: 1px solid #e5e7eb;
    margin: 28px 0;
  }}
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    background: #f3f4f6;
    color: #c7254e;
    padding: 2px 5px;
    border-radius: 4px;
    font-size: 0.9em;
  }}
  pre.code-block {{
    background: #f8f9fa;
    border: 1px solid #e5e7eb;
    border-left: 4px solid var(--united-primary);
    border-radius: 6px;
    padding: 14px 16px;
    overflow-x: auto;
    line-height: 1.45;
  }}
  pre.code-block code {{
    background: transparent;
    color: #1f2937;
    padding: 0;
    font-size: 13.2px;
  }}
  .table-wrap {{
    overflow-x: auto;
    margin: 14px 0 22px 0;
  }}
  table.vignette-table {{
    border-collapse: collapse;
    width: 100%;
    font-size: 13.5px;
  }}
  table.vignette-table th {{
    background: #f8f9fa;
    color: #111827;
    font-weight: 600;
    padding: 8px 12px;
    border-top: 2px solid #d1d5db;
    border-bottom: 2px solid #d1d5db;
  }}
  table.vignette-table td {{
    padding: 7px 12px;
    border-bottom: 1px solid #e5e7eb;
  }}
  table.vignette-table tr:nth-child(even) td {{
    background: #fcfcfc;
  }}
  .math-block {{
    margin: 16px 0;
    padding: 8px 12px;
    background: #fafafa;
    border-radius: 6px;
    overflow-x: auto;
  }}
  @media (max-width: 900px) {{
    .page-wrapper {{
      flex-direction: column;
    }}
    .toc-sidebar {{
      width: 100%;
      position: static;
      max-height: none;
    }}
  }}
</style>
</head>
<body>
<div class="page-wrapper">
  <nav class="toc-sidebar">
    <div class="toc-title">Contents</div>
    {"".join(toc_links)}
  </nav>
  <main class="main-content">
    {body_html}
  </main>
</div>
</body>
</html>
"""

    targets = [
        vignette_dir / "ACRER_Python_vignette.html",
        vignette_dir.parent / "output" / "HTML" / "ACRER_Python_vignette.html",
        vignette_dir.parent / "output" / "ACRER_Python_vignette.html",
    ]
    for t in targets:
        t.parent.mkdir(parents=True, exist_ok=True)
        t.write_text(full_html, encoding="utf-8")
        print(f"Generated vignette HTML: {t} ({t.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_vignette_html()


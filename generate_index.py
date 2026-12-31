import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
ORDER = [
    ("README.md", "Overview"),
    ("01-repository-catalog.md", "Repository Catalog"),
    ("02-foundations.md", "Foundations"),
    ("03-architecture.md", "Architecture"),
    ("04-databases-and-data.md", "Databases & Data"),
    ("05-scale-and-large-data.md", "Scale & Big Data"),
    ("06-security-and-operations.md", "Security & Operations"),
    ("07-diagrams-and-colors.md", "Diagrams & Colors"),
    ("08-learning-path.md", "Learning Path"),
    ("09-frontend-design.md", "Frontend Design"),
    ("10-backend-design.md", "Backend Design"),
]


def inline(text):
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    return text


def table(lines, index):
    rows = []
    index += 0
    while index < len(lines) and lines[index].strip().startswith("|"):
        rows.append([cell.strip() for cell in lines[index].strip().strip("|").split("|")])
        index += 1
    if len(rows) < 2:
        return "", index
    header = rows[0]
    body = rows[2:] if len(rows) > 1 and set(rows[1]) <= {"---", ":---", "---:", ":---:"} else rows[1:]
    out = ["<table><thead><tr>", *(f"<th>{inline(cell)}</th>" for cell in header), "</tr></thead><tbody>"]
    for row in body:
        out.append("<tr>")
        out.extend(f"<td>{inline(cell)}</td>" for cell in row)
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out), index


def render_markdown(text):
    lines = text.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    in_list = None
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            language = stripped[3:].strip()
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            code_text = "\n".join(code)
            if language == "mermaid":
                out.append(
                    '<details class="diagram-wrap"><summary>Architecture diagram</summary>'
                    f"<pre><code>{html.escape(code_text)}</code></pre></details>"
                )
            else:
                out.append(f"<pre><code>{html.escape(code_text)}</code></pre>")
            continue

        if stripped.startswith("|"):
            table_html, i = table(lines, i)
            if table_html:
                out.append(table_html)
                continue

        heading = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2)
            anchor = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            out.append(f'<h{level} id="{anchor}">{inline(title)}</h{level}>')
            i += 1
            continue

        if stripped.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>" + "".join(f"<p>{inline(q)}</p>" for q in quote) + "</blockquote>")
            continue

        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline(item)}</li>" for item in items) + "</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{inline(item)}</li>" for item in items) + "</ol>")
            continue

        if stripped == "---":
            out.append("<hr>")
            i += 1
            continue

        paragraph = [stripped]
        i += 1
        while i < len(lines):
            next_line = lines[i].strip()
            if not next_line:
                break
            if (
                next_line.startswith("#")
                or next_line.startswith("|")
                or next_line.startswith(">")
                or next_line.startswith("```")
                or re.match(r"^[-*]\s+", next_line)
                or re.match(r"^\d+\.\s+", next_line)
            ):
                break
            paragraph.append(next_line)
            i += 1
        out.append("<p>" + "<br>".join(inline(part) for part in paragraph) + "</p>")

    return "\n".join(out)


chapters = []
for filename, short_title in ORDER:
    text = (ROOT / filename).read_text(encoding="utf-8")
    chapters.append({
        "shortTitle": short_title,
        "html": render_markdown(text),
    })

html_doc = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="An interactive system design course built from curated open-source repositories.">
  <title>System Design Course</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%232563eb'/%3E%3Ctext x='32' y='41' text-anchor='middle' font-family='Arial' font-size='25' font-weight='700' fill='white'%3ESD%3C/text%3E%3C/svg%3E">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <div class="app-shell">
    <aside class="sidebar" aria-label="Course navigation">
      <a class="brand" href="#chapter-1">
        <span class="brand-mark">SD</span>
        <span>System Design<span class="brand-sub">Architecture course</span></span>
      </a>
      <div class="search-wrap">
        <span class="search-icon" aria-hidden="true">⌕</span>
        <input id="search" type="search" placeholder="Search course..." aria-label="Search course">
        <div id="search-results" class="search-results"></div>
      </div>
      <div class="progress-card">
        <div class="progress-top"><span>Course progress</span><span class="progress-text">0/9</span></div>
        <div class="progress-track"><div class="progress-bar"></div></div>
      </div>
      <div class="nav-label">Chapters</div>
      <ul class="nav-list"></ul>
    </aside>
    <main class="main">
      <header class="topbar">
        <button id="menu-toggle" class="icon-button mobile-menu" title="Open chapters" aria-label="Open chapters">☰</button>
        <button id="theme-toggle" class="icon-button" title="Toggle theme" aria-label="Toggle theme">◐</button>
        <button id="copy-link" class="icon-button" title="Copy link" aria-label="Copy link">⌁</button>
      </header>
      <article id="lesson" class="content"></article>
    </main>
  </div>
  <div id="toast" class="toast" role="status"></div>
  <script>window.SYSTEM_DESIGN_CHAPTERS = {json.dumps(chapters, ensure_ascii=False)};</script>
  <script src="app.js"></script>
</body>
</html>
'''

(ROOT / "index.html").write_text(html_doc, encoding="utf-8")
print(f"Generated index.html with {len(chapters)} chapters")

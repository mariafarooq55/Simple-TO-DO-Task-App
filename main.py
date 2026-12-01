"""
Sample FastAPI Task App — 4 pages, single file, Python 3.8+

Run with:
    uvicorn main:app --reload

Pages:
    /          Home
    /tasks     Task list (add / complete / delete)
    /about     About
    /contact   Contact form
"""

from datetime import datetime
from typing import List, Dict

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from jinja2 import Template

app = FastAPI(title="Sample Task App")

# ---------------------------------------------------------------------------
# In-memory "database" (resets when the server restarts)
# ---------------------------------------------------------------------------
tasks: List[Dict] = [
    {"id": 1, "title": "Learn FastAPI basics", "done": True},
    {"id": 2, "title": "Build 4 sample pages", "done": True},
    {"id": 3, "title": "Push the project to GitHub", "done": False},
    {"id": 4, "title": "Celebrate success", "done": False},
]
next_id = 5
messages: List[Dict] = []

# ---------------------------------------------------------------------------
# Shared page layout
# ---------------------------------------------------------------------------
BASE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ title }} · Sample Task App</title>
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@700;800&display=swap');

    :root {
        --ink: #172033;
        --muted: #667085;
        --line: #e8ecf3;
        --surface: rgba(255, 255, 255, .92);
        --primary: #6757dc;
        --primary-dark: #5143b8;
        --primary-soft: #efedff;
        --danger: #dc4c64;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
        font-family: 'DM Sans', 'Segoe UI', sans-serif;
        background:
            radial-gradient(circle at 12% 10%, rgba(103, 87, 220, .10), transparent 24rem),
            radial-gradient(circle at 88% 78%, rgba(56, 189, 248, .10), transparent 22rem),
            #f7f8fc;
        color: var(--ink);
        min-height: 100vh;
    }
    nav {
        position: sticky;
        top: 0;
        z-index: 10;
        background: rgba(255, 255, 255, .86);
        backdrop-filter: blur(18px);
        border-bottom: 1px solid rgba(218, 223, 234, .75);
        padding: 14px max(24px, calc((100vw - 980px) / 2));
        display: flex;
        align-items: center;
        gap: 6px;
        min-height: 72px;
    }
    nav .brand {
        display: flex;
        align-items: center;
        gap: 9px;
        color: var(--ink);
        font-weight: 700;
        font-family: 'Manrope', 'Segoe UI', sans-serif;
        font-size: 1.05rem;
        margin-right: auto;
    }
    nav .brand-mark {
        display: grid;
        place-items: center;
        width: 36px;
        height: 36px;
        border-radius: 11px;
        color: #fff;
        background: linear-gradient(135deg, #8174e8, #5646c6);
        box-shadow: 0 8px 18px rgba(103, 87, 220, .22);
    }
    nav a {
        color: var(--muted);
        text-decoration: none;
        padding: 9px 13px;
        border-radius: 9px;
        font-size: .95rem;
        font-weight: 600;
        transition: .18s ease;
    }
    nav a:hover { background: #f1f3f8; color: var(--ink); }
    nav a.active { background: var(--primary-soft); color: var(--primary-dark); }
    main {
        max-width: 980px;
        margin: 48px auto;
        padding: 0 24px;
    }
    .card {
        background: var(--surface);
        border: 1px solid rgba(224, 228, 238, .9);
        border-radius: 20px;
        padding: 42px;
        box-shadow: 0 18px 50px rgba(40, 48, 76, .08);
        animation: rise .45s ease-out;
    }
    @keyframes rise {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }
    h1, h2 {
        font-family: 'Manrope', 'Segoe UI', sans-serif;
        letter-spacing: -.035em;
    }
    h1 { font-size: clamp(2rem, 5vw, 3rem); margin-bottom: 14px; color: var(--ink); }
    p.lead { font-size: 1.05rem; line-height: 1.75; color: var(--muted); margin-bottom: 18px; }
    a { color: var(--primary); }
    code {
        background: var(--primary-soft);
        color: var(--primary-dark);
        border-radius: 5px;
        padding: 2px 6px;
    }
    .btn {
        display: inline-block;
        background: linear-gradient(135deg, #7465df, #5b4ac6);
        color: #fff;
        padding: 11px 18px;
        border: none;
        border-radius: 10px;
        font-size: .95rem;
        font-weight: 700;
        cursor: pointer;
        text-decoration: none;
        box-shadow: 0 8px 18px rgba(103, 87, 220, .18);
        transition: transform .18s ease, box-shadow .18s ease;
    }
    .btn:hover {
        transform: translateY(-1px);
        box-shadow: 0 11px 22px rgba(103, 87, 220, .24);
        color: #fff;
    }
    .btn.small {
        padding: 7px 11px;
        font-size: .82rem;
        box-shadow: none;
    }
    .btn.danger { background: #fff1f3; color: var(--danger); }
    .btn.danger:hover { background: #ffe5e9; box-shadow: none; }
    input, textarea {
        background: #fbfcfe;
        border: 1px solid var(--line) !important;
        color: var(--ink);
        transition: border-color .18s ease, box-shadow .18s ease, background .18s ease;
    }
    input:focus, textarea:focus {
        outline: none;
        border-color: #9187df !important;
        background: #fff;
        box-shadow: 0 0 0 4px rgba(103, 87, 220, .09);
    }
    footer {
        text-align: center;
        color: #98a2b3;
        font-size: .85rem;
        padding: 18px 0 36px;
    }
    @media (max-width: 680px) {
        nav {
            position: relative;
            padding: 12px 16px;
            flex-wrap: wrap;
        }
        nav .brand { width: 100%; margin: 0 0 4px; }
        nav a { flex: 1; text-align: center; }
        main { margin: 24px auto; padding: 0 14px; }
        .card { padding: 26px 20px; border-radius: 16px; }
    }
</style>
</head>
<body>
<nav>
    <span class="brand"><span class="brand-mark">✓</span> Taskly</span>
    <a href="/"        class="{{ 'active' if page == 'home'     else '' }}">Home</a>
    <a href="/tasks"   class="{{ 'active' if page == 'tasks'    else '' }}">Tasks</a>
    <a href="/about"   class="{{ 'active' if page == 'about'    else '' }}">About</a>
    <a href="/contact" class="{{ 'active' if page == 'contact'  else '' }}">Contact</a>
</nav>
<main>
    <div class="card">
        {{ content }}
    </div>
</main>
<footer>Built with FastAPI · {{ year }}</footer>
</body>
</html>
"""


def render(title: str, page: str, content: str) -> HTMLResponse:
    """Render a full page by injecting content into the shared layout."""
    html = Template(BASE).render(
        title=title,
        page=page,
        content=content,
        year=datetime.now().year,
    )
    return HTMLResponse(html)


# ---------------------------------------------------------------------------
# Page 1 — Home
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home():
    content = """
    <div style="display:inline-flex; align-items:center; gap:8px; padding:7px 10px;
                margin-bottom:18px; border-radius:999px; background:#efedff;
                color:#5143b8; font-size:.82rem; font-weight:700;">
        FASTAPI WORKSPACE
    </div>
    <h1>Make today feel organized.</h1>
    <p class="lead">
        This is a small 4-page sample built with <strong>FastAPI</strong> and
        <strong>Python 3</strong>. It shows navigation between pages, a form,
        and a tiny in-memory task manager — all in a single file.
    </p>
    <p class="lead">
        Start with the <a href="/tasks">Tasks</a> page to add, complete, and
        delete tasks. Everything you need to run it locally is in the README.
    </p>
    <a class="btn" href="/tasks">Go to Tasks →</a>
    """
    return render("Home", "home", content)


# ---------------------------------------------------------------------------
# Page 2 — Tasks
# ---------------------------------------------------------------------------
TASKS_PAGE = """
<div style="display:flex; justify-content:space-between; align-items:flex-start; gap:16px;">
    <div>
        <h1>My Tasks</h1>
        <p class="lead" style="margin-bottom:0;">A simple place for everything you need to finish.</p>
    </div>
    <span style="flex:none; padding:8px 12px; border-radius:999px;
                 background:#efedff; color:#5143b8; font-size:.82rem; font-weight:700;">
        {{ done_count }}/{{ tasks|length }} done
    </span>
</div>

<form method="post" action="/tasks/add" style="display:flex; gap:10px; margin:28px 0 22px;">
    <input type="text" name="title" placeholder="What needs to be done?"
           required maxlength="120"
           style="flex:1; min-width:0; padding:12px 14px;
                  border-radius:10px; font-size:.95rem;">
    <button class="btn" type="submit">Add task</button>
</form>

{% if tasks %}
<ul style="list-style:none;">
    {% for t in tasks %}
    <li style="display:flex; align-items:center; gap:12px; padding:14px;
               margin-bottom:8px; border:1px solid #edf0f5; border-radius:12px;
               background:{{ '#f9fafc' if t.done else '#fff' }};
               transition:transform .15s ease;">
        <form method="post" action="/tasks/{{ t.id }}/toggle" style="margin:0;">
            <button type="submit" title="Toggle done"
                    style="display:grid; place-items:center; width:26px; height:26px;
                           border:1.5px solid {{ '#6757dc' if t.done else '#cfd5e2' }};
                           border-radius:8px; background:{{ '#6757dc' if t.done else '#fff' }};
                           color:#fff; cursor:pointer; font-size:.78rem;">
                {{ '✓' if t.done else '' }}
            </button>
        </form>
        <span style="flex:1; font-size:1rem;
              {{ 'text-decoration:line-through; color:#98a2b3;' if t.done else '' }}">
            {{ t.title }}
        </span>
        <form method="post" action="/tasks/{{ t.id }}/delete" style="margin:0;">
            <button class="btn small danger" type="submit">Delete</button>
        </form>
    </li>
    {% endfor %}
</ul>
<p style="margin-top:16px; color:#64748b; font-size:.9rem;">
    {{ done_count }} of {{ tasks|length }} tasks completed.
</p>
{% else %}
<p style="color:#64748b;">No tasks yet — add your first one above 🎉</p>
{% endif %}
"""


@app.get("/tasks", response_class=HTMLResponse)
def tasks_page():
    done_count = sum(1 for t in tasks if t["done"])
    html = Template(TASKS_PAGE).render(tasks=tasks, done_count=done_count)
    return render("Tasks", "tasks", html)


@app.post("/tasks/add")
def add_task(title: str = Form(...)):
    global next_id
    title = title.strip()
    if title:
        tasks.append({"id": next_id, "title": title, "done": False})
        next_id += 1
    return RedirectResponse(url="/tasks", status_code=303)


@app.post("/tasks/{task_id}/toggle")
def toggle_task(task_id: int):
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = not t["done"]
            break
    return RedirectResponse(url="/tasks", status_code=303)


@app.post("/tasks/{task_id}/delete")
def delete_task(task_id: int):
    global tasks
    tasks = [t for t in tasks if t["id"] != task_id]
    return RedirectResponse(url="/tasks", status_code=303)


# ---------------------------------------------------------------------------
# Page 3 — About
# ---------------------------------------------------------------------------
@app.get("/about", response_class=HTMLResponse)
def about():
    content = """
    <h1>About this project</h1>
    <p class="lead">
        A minimal FastAPI sample task application written in a single
        <code>main.py</code> file, designed to run locally in VS Code.
    </p>
    <ul style="line-height:2; color:#475569; padding-left:20px;">
        <li><strong>Framework:</strong> FastAPI</li>
        <li><strong>Language:</strong> Python 3.8+</li>
        <li><strong>Pages:</strong> Home, Tasks, About, Contact (4 pages)</li>
        <li><strong>Templating:</strong> Jinja2 (via <code>fastapi.responses.HTMLResponse</code>)</li>
        <li><strong>Storage:</strong> in-memory Python list (no database needed)</li>
    </ul>
    <p class="lead" style="margin-top:20px;">
        FastAPI also gives you free interactive API docs at
        <a href="/docs">/docs</a> — open it and try the endpoints.
    </p>
    """
    return render("About", "about", content)


# ---------------------------------------------------------------------------
# Page 4 — Contact
# ---------------------------------------------------------------------------
CONTACT_PAGE = """
<h1>Contact</h1>
<p class="lead">Send a message — it is stored in memory and listed below.</p>

<form method="post" action="/contact"
      style="display:grid; grid-template-columns:1fr 1fr; gap:14px; margin:24px 0 28px;">
    <label style="display:flex; flex-direction:column; gap:7px; color:#667085;
                  font-size:.82rem; font-weight:700;">
        Name
    <input type="text" name="name" placeholder="Your name" required maxlength="60"
           style="padding:12px 14px; border-radius:10px; font-size:.95rem;">
    </label>
    <label style="display:flex; flex-direction:column; gap:7px; color:#667085;
                  font-size:.82rem; font-weight:700;">
        Email
    <input type="email" name="email" placeholder="Your email" required maxlength="80"
           style="padding:12px 14px; border-radius:10px; font-size:.95rem;">
    </label>
    <label style="grid-column:1 / -1; display:flex; flex-direction:column; gap:7px;
                  color:#667085; font-size:.82rem; font-weight:700;">
        Message
    <textarea name="message" rows="4" placeholder="Your message..." required
              maxlength="500"
              style="padding:12px 14px; border-radius:10px;
                     font-size:.95rem; resize:vertical;"></textarea>
    </label>
    <button class="btn" type="submit" style="grid-column:1 / -1; justify-self:start;">
        Send message
    </button>
</form>

{% if messages %}
<h2 style="font-size:1.1rem; margin-bottom:12px; color:#0f172a;">Inbox ({{ messages|length }})</h2>
<ul style="list-style:none;">
    {% for m in messages %}
    <li style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px;
               padding:14px; margin-bottom:10px;">
        <div style="font-weight:600;">{{ m.name }}
            <span style="color:#64748b; font-weight:400;">&lt;{{ m.email }}&gt;</span>
        </div>
        <div style="color:#475569; margin-top:6px; line-height:1.5;">{{ m.message }}</div>
    </li>
    {% endfor %}
</ul>
{% endif %}
"""


@app.get("/contact", response_class=HTMLResponse)
def contact_page():
    html = Template(CONTACT_PAGE).render(messages=messages)
    return render("Contact", "contact", html)


@app.post("/contact")
def contact_submit(
    name: str = Form(...),
    email: str = Form(...),
    message: str = Form(...),
):
    messages.insert(0, {"name": name.strip(), "email": email.strip(),
                        "message": message.strip()})
    return RedirectResponse(url="/contact", status_code=303)


# ---------------------------------------------------------------------------
# Run directly with `python main.py` as an alternative to uvicorn CLI
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

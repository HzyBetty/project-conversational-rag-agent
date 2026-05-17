"""
pages/1_📊_Analytics.py
────────────────────────────────────────────────────────────────
Analytics dashboard — pure HTML/SVG rendering, portfolio-grade.
────────────────────────────────────────────────────────────────
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
from configs.settings import load_settings
from agent.session_state import SessionState

st.set_page_config(
    page_title="Analytics — GitHub Docs Assistant",
    page_icon="📊",
    layout="wide",
)

st.markdown("""
<style>
html, body, [class*="css"] {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif !important;
    background: #F6F8FA !important;
    color: #1F2328 !important;
}
#MainMenu, footer, header { visibility: hidden !important; }
.block-container { padding-top: 28px !important; padding-bottom: 32px !important; }
[data-testid="stVerticalBlock"], [data-testid="column"] { box-shadow: none !important; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def _get_db() -> SessionState:
    return SessionState(load_settings().sqlite_db_path)

db   = _get_db()
data = db.get_analytics_data()

INTENT_COLORS = {
    "rag_query":          "#0969DA",
    "create_ticket":      "#1A7F37",
    "check_ticket":       "#6E40C9",
    "check_billing":      "#9A6700",
    "out_of_scope":       "#CF222E",
    "prompt_injection":   "#CF222E",
    "close_tickets":      "#57606A",
    "close_ticket_by_id": "#57606A",
    "action_in_progress": "#1A7F37",
    "register_user":      "#0969DA",
    "upgrade_plan":       "#9A6700",
    "list_accounts":      "#0969DA",
}

INTENT_LABELS = {
    "rag_query":          "Knowledge Query",
    "create_ticket":      "Create Ticket",
    "check_ticket":       "Check Ticket",
    "check_billing":      "Billing Check",
    "out_of_scope":       "Out of Scope",
    "prompt_injection":   "Blocked",
    "close_tickets":      "Close Tickets",
    "close_ticket_by_id": "Close Ticket",
    "action_in_progress": "Ticket Flow",
    "register_user":      "Register User",
    "upgrade_plan":       "Upgrade Plan",
    "list_accounts":      "List Accounts",
}

# ── Header ────────────────────────────────────────────────────────────────────
hc1, hc2, hc3 = st.columns([7, 2, 2])
with hc1:
    st.html("""
    <div style="margin-bottom:4px;">
      <span style="font-size:26px;font-weight:700;color:#1F2328;
                   font-family:-apple-system,sans-serif;">
        📊 Analytics Dashboard
      </span>
    </div>
    <div style="font-size:13px;color:#57606A;font-family:-apple-system,sans-serif;">
      Live query telemetry &nbsp;·&nbsp; updates as users interact with the assistant
    </div>
    """)
with hc2:
    st.markdown("<div style='margin-top:20px;'></div>", unsafe_allow_html=True)
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_resource.clear()
        st.rerun()
with hc3:
    st.markdown("<div style='margin-top:20px;'></div>", unsafe_allow_html=True)
    if st.button("🐙 Back to Chat", use_container_width=True, type="primary"):
        st.switch_page("app.py")

st.html("<hr style='border:none;border-top:1px solid #D0D7DE;margin:16px 0 24px 0;'>")

# ── KPI row ───────────────────────────────────────────────────────────────────
total       = data["total_queries"]
rag_cnt     = next((x["count"] for x in data["intents"] if x["intent"] == "rag_query"), 0)
ticket_cnt  = next((x["count"] for x in data["intents"] if x["intent"] == "create_ticket"), 0)
blocked_cnt = sum(
    x["count"] for x in data["intents"]
    if x["intent"] in ("out_of_scope", "prompt_injection")
)
gap_cnt    = len(data["gaps"])
avg_conf   = (
    round(sum(s["confidence"] for s in data["confidence_series"]) /
          len(data["confidence_series"]) * 100, 1)
    if data["confidence_series"] else 0
)

kpis = [
    ("Total Queries",      total,       "#0969DA", "💬"),
    ("Knowledge Queries",  rag_cnt,     "#1A7F37", "🔍"),
    ("Tickets Created",    ticket_cnt,  "#6E40C9", "🎫"),
    ("Blocked / OOS",      blocked_cnt, "#CF222E", "🚫"),
    ("Knowledge Gaps",     gap_cnt,     "#9A6700", "🕳️"),
    (f"Avg Confidence",    f"{avg_conf}%", "#0969DA", "📈"),
]

cols = st.columns(6)
for col, (label, val, color, icon) in zip(cols, kpis):
    col.html(f"""
    <div style="background:#FFFFFF;border:1px solid #D0D7DE;border-radius:10px;
                padding:16px 18px;font-family:-apple-system,sans-serif;
                box-shadow:0 1px 3px rgba(0,0,0,0.06);">
      <div style="display:flex;align-items:center;gap:7px;margin-bottom:10px;">
        <span style="font-size:16px;">{icon}</span>
        <span style="font-size:11px;font-weight:600;color:#57606A;
                     text-transform:uppercase;letter-spacing:0.5px;">{label}</span>
      </div>
      <div style="font-size:30px;font-weight:700;color:{color};
                  letter-spacing:-0.5px;">{val}</div>
    </div>
    """)

if total == 0:
    st.html("<hr style='border:none;border-top:1px solid #D0D7DE;margin:24px 0;'>")
    st.html("""
    <div style="text-align:center;padding:56px 24px;background:#FFFFFF;
                border:1px solid #D0D7DE;border-radius:12px;margin-top:8px;
                font-family:-apple-system,sans-serif;">
      <div style="font-size:48px;margin-bottom:14px;">💬</div>
      <div style="font-size:18px;font-weight:600;color:#1F2328;margin-bottom:8px;">
        No data yet
      </div>
      <div style="font-size:14px;color:#57606A;line-height:1.7;">
        Ask a question in the <strong>Chat</strong> tab to start logging telemetry.<br>
        Analytics update automatically as conversations happen.
      </div>
    </div>
    """)
    st.stop()

st.html("<hr style='border:none;border-top:1px solid #D0D7DE;margin:24px 0;'>")


# ── Chart helpers ─────────────────────────────────────────────────────────────

def _section_header(title: str, subtitle: str = "") -> str:
    sub = f'<div style="font-size:12px;color:#57606A;margin-top:3px;">{subtitle}</div>' if subtitle else ""
    return f"""
    <div style="margin-bottom:16px;font-family:-apple-system,sans-serif;">
      <div style="font-size:14px;font-weight:600;color:#1F2328;">{title}</div>
      {sub}
    </div>"""


def _card(content: str, min_height: int = 0) -> str:
    mh = f"min-height:{min_height}px;" if min_height else ""
    return f"""
    <div style="background:#FFFFFF;border:1px solid #D0D7DE;border-radius:10px;
                padding:20px 22px;{mh}box-shadow:0 1px 3px rgba(0,0,0,0.06);
                overflow:visible;">
      {content}
    </div>"""


def _h_bars(items, label_key, value_key, colors=None, default_color="#0969DA") -> str:
    if not items:
        return '<p style="color:#57606A;font-size:13px;margin:0;">No data yet.</p>'
    max_val = max(item[value_key] for item in items) or 1
    rows = ""
    for i, item in enumerate(items):
        label = str(item[label_key])[:52]
        val   = item[value_key]
        pct   = round((val / max_val) * 100)
        color = (colors[i] if colors and i < len(colors) else default_color)
        rows += f"""
        <div style="display:flex;align-items:center;margin-bottom:12px;
                    font-family:-apple-system,sans-serif;">
          <div style="width:160px;font-size:12px;color:#1F2328;flex-shrink:0;
                      white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
                      padding-right:12px;">{label}</div>
          <div style="flex:1;background:#F3F4F6;border-radius:6px;height:22px;
                      overflow:hidden;">
            <div style="width:{pct}%;background:{color};height:22px;
                        border-radius:6px;transition:width 0.3s;
                        min-width:6px;"></div>
          </div>
          <div style="width:34px;text-align:right;font-size:12px;font-weight:600;
                      color:#1F2328;padding-left:10px;">{val}</div>
        </div>"""
    return rows

def _line_svg(series, width=480, height=200) -> str:
    if not series:
        return '<p style="color:#57606A;font-size:13px;">No data yet.</p>'
    vals  = [s["confidence"] for s in series]
    n     = len(vals)
    pl, pr, pt, pb = 42, 16, 16, 32
    w = width  - pl - pr
    h = height - pt - pb

    # ── Scale Y to actual data range with padding ──────────────────────────
    min_v = max(0.0, min(vals) - 0.05)
    max_v = min(1.0, max(vals) + 0.05)
    y_range = max_v - min_v or 0.1

    def px(i): return pl + (i / max(n - 1, 1)) * w
    def py(v): return pt + (1 - (v - min_v) / y_range) * h

    # Grid lines + y labels — use actual data range
    grid = ""
    steps = 4
    for step in range(steps + 1):
        v  = min_v + (y_range / steps) * step
        yy = py(v)
        grid += (
            f'<line x1="{pl}" y1="{yy:.1f}" x2="{pl+w}" y2="{yy:.1f}" '
            f'stroke="#F0F0F0" stroke-width="1"/>'
            f'<text x="{pl-6}" y="{yy+4:.1f}" text-anchor="end" '
            f'font-size="10" fill="#9198A1" font-family="system-ui">'
            f'{round(v*100)}%</text>'
        )

    # Filled area
    area_pts = (
        f"{px(0):.1f},{py(vals[0]):.1f} " +
        " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(vals)) +
        f" {px(n-1):.1f},{pt+h} {px(0):.1f},{pt+h}"
    )

    # Line
    line_pts = " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(vals))

    # Dots (only if few points)
    dots = ""
    if n <= 30:
        dots = "".join(
            f'<circle cx="{px(i):.1f}" cy="{py(v):.1f}" r="3.5" '
            f'fill="#0969DA" stroke="#fff" stroke-width="2"/>'
            for i, v in enumerate(vals)
        )

    # X axis labels
    x_labels = ""
    if n >= 2:
        for idx in [0, n // 2, n - 1]:
            ts    = series[idx].get("timestamp", "")
            label = ts[11:16] if len(ts) > 15 else ts[:10]
            x_labels += (
                f'<text x="{px(idx):.1f}" y="{pt+h+20}" text-anchor="middle" '
                f'font-size="10" fill="#9198A1" font-family="system-ui">{label}</text>'
            )

    return f"""
    <svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg"
         style="width:100%;height:auto;display:block;overflow:visible;">
      {grid}
      <polygon points="{area_pts}" fill="#0969DA" fill-opacity="0.08"/>
      <polyline points="{line_pts}" fill="none"
                stroke="#0969DA" stroke-width="2.5" stroke-linejoin="round"
                stroke-linecap="round"/>
      {dots}
      {x_labels}
    </svg>"""


# ── Row 1: Intent distribution + Confidence ──────────────────────────────────
c1, c2 = st.columns(2)

with c1:
    if data["intents"]:
        items  = [{"label": INTENT_LABELS.get(i["intent"], i["intent"].replace("_"," ").title()),
                   "count": i["count"],
                   "color": INTENT_COLORS.get(i["intent"], "#8B949E")}
                  for i in data["intents"]]
        bars   = _h_bars(items, "label", "count",
                         colors=[i["color"] for i in items])
        inner  = _section_header("Intent Distribution",
                                 "How users are interacting with the assistant") + bars
    else:
        inner  = _section_header("Intent Distribution") + \
                 '<p style="color:#57606A;font-size:13px;">No data yet.</p>'
    st.html(_card(inner, min_height=260))

with c2:
    if data["confidence_series"]:
        svg   = _line_svg(data["confidence_series"], width=480, height=200)
        inner = _section_header(
            "Confidence Over Time",
            "Model answer confidence per query turn"
        ) + f'<div style="width:100%;">{svg}</div>'
    else:
        inner = _section_header("Confidence Over Time") + \
                '<p style="color:#57606A;font-size:13px;">Ask a few questions to see the trend.</p>'

    html_content = f"""
    <div style="background:#FFFFFF;border:1px solid #D0D7DE;border-radius:10px;
                padding:20px 22px;box-shadow:0 1px 3px rgba(0,0,0,0.06);">
        {inner}
    </div>
    """
    import streamlit.components.v1 as components
    components.html(html_content, height=320, scrolling=False)

st.html("<div style='height:16px;'></div>")

# ── Row 2: Top questions + Knowledge gaps ────────────────────────────────────
c3, c4 = st.columns(2)

with c3:
    if data["top_questions"]:
        bars  = _h_bars(data["top_questions"], "question", "count",
                        default_color="#0969DA")
        inner = _section_header("Top 5 Questions",
                                "Most frequently asked knowledge queries") + bars
    else:
        inner = _section_header("Top 5 Questions") + \
                '<p style="color:#57606A;font-size:13px;">No repeated questions yet.</p>'
    st.html(_card(inner, min_height=220))

with c4:
    if data["gaps"]:
        rows = ""
        for g in data["gaps"]:
            date = g.get("timestamp", "")[:10]
            q    = g.get("question", "")[:88].replace("<","&lt;").replace(">","&gt;")
            rows += f"""
            <div style="display:flex;justify-content:space-between;
                        align-items:flex-start;padding:9px 12px;margin-bottom:7px;
                        background:#FFF8F8;border:1px solid #FFCDD2;
                        border-left:3px solid #CF222E;border-radius:0 7px 7px 0;
                        font-family:-apple-system,sans-serif;">
              <span style="font-size:12px;color:#1F2328;line-height:1.5;flex:1;">{q}</span>
              <span style="font-size:11px;color:#9198A1;white-space:nowrap;
                           margin-left:12px;flex-shrink:0;">{date}</span>
            </div>"""
        inner = _section_header("Knowledge Gaps",
                                "Questions the knowledge base couldn't fully answer") + rows
    else:
        inner = _section_header("Knowledge Gaps") + """
        <div style="text-align:center;padding:28px 16px;background:#F0FFF4;
                    border-radius:8px;border:1px solid #ACEEBB;
                    font-family:-apple-system,sans-serif;">
          <div style="font-size:28px;margin-bottom:8px;">🎉</div>
          <div style="font-size:14px;font-weight:600;color:#1A7F37;">
            No knowledge gaps detected!
          </div>
          <div style="font-size:12px;color:#57606A;margin-top:4px;line-height:1.6;">
            The knowledge base is answering every question successfully.
          </div>
        </div>"""
    st.html(_card(inner, min_height=220))

# ── Footer ────────────────────────────────────────────────────────────────────
st.html("""
<div style="text-align:center;margin-top:32px;padding:12px;
            font-size:11px;color:#9198A1;font-family:-apple-system,sans-serif;">
  GitHub Docs Assistant &nbsp;·&nbsp; Analytics Dashboard &nbsp;·&nbsp;
  Data stored in SQLite &nbsp;·&nbsp; Updates on every page load
</div>
""")

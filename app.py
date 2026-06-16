import streamlit as st
import anthropic
import os
import base64
import json
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

st.set_page_config(
    page_title="BreakEven",
    page_icon="💸",
    layout="wide"
)

# ── Design System ────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=Inter:wght@300;400;500;600&display=swap');

/* ── Reset & Base ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0A0A0A;
    color: #F0EEE6;
}

h1, h2, h3, h4 { font-family: 'Syne', sans-serif; }

/* ── App background ── */
.stApp { background: #0A0A0A; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #111111 !important;
    border-right: 1px solid #1E1E1E;
}

/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Hero banner ── */
.hero {
    background: linear-gradient(135deg, #111111 0%, #0A0A0A 60%);
    border: 1px solid #1E1E1E;
    border-radius: 20px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero::after {
    content: '';
    position: absolute;
    top: -80px; right: -80px;
    width: 320px; height: 320px;
    background: radial-gradient(circle, rgba(234,179,8,0.12) 0%, transparent 70%);
    pointer-events: none;
}
.hero-eyebrow {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #EAB308;
    margin-bottom: 0.75rem;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3.2rem;
    font-weight: 800;
    color: #F0EEE6;
    line-height: 1.05;
    margin: 0 0 0.75rem;
    letter-spacing: -0.02em;
}
.hero-title span { color: #EAB308; }
.hero-sub {
    font-size: 1rem;
    color: #666;
    font-weight: 400;
    margin: 0;
}

/* ── Stat cards ── */
.stat-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 2rem;
}
.stat-card {
    background: #111111;
    border: 1px solid #1E1E1E;
    border-radius: 14px;
    padding: 1.25rem 1.5rem;
    transition: border-color 0.2s;
}
.stat-card.danger  { border-color: #7F1D1D; background: #0F0808; }
.stat-card.success { border-color: #14532D; background: #080F0A; }
.stat-card.warning { border-color: #713F12; background: #0F0C08; }
.stat-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #555;
    margin-bottom: 6px;
}
.stat-value {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: #F0EEE6;
    line-height: 1;
    margin-bottom: 4px;
}
.stat-value.danger  { color: #FCA5A5; }
.stat-value.success { color: #86EFAC; }
.stat-value.warning { color: #FDE047; }
.stat-sub {
    font-size: 12px;
    color: #555;
}

/* ── Section cards ── */
.section-card {
    background: #111111;
    border: 1px solid #1E1E1E;
    border-radius: 16px;
    padding: 1.75rem 2rem;
    margin-bottom: 1.25rem;
}
.section-eyebrow {
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #EAB308;
    margin-bottom: 6px;
}
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.2rem;
    font-weight: 700;
    color: #F0EEE6;
    margin: 0 0 1.25rem;
}

/* ── Expense rows ── */
.expense-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 14px;
    background: #0A0A0A;
    border: 1px solid #1E1E1E;
    border-radius: 10px;
    margin-bottom: 6px;
    transition: border-color 0.15s;
}
.expense-item:hover { border-color: #333; }
.expense-name { font-size: 13px; color: #D0CEC6; font-weight: 500; }
.expense-cat  { font-size: 11px; color: #555; }
.expense-amt  {
    font-family: 'Syne', sans-serif;
    font-size: 14px;
    font-weight: 700;
    color: #EAB308;
}

/* ── Health bar ── */
.health-track {
    background: #1E1E1E;
    border-radius: 6px;
    height: 8px;
    margin: 6px 0 3px;
    overflow: hidden;
}
.health-fill-junk    { height: 100%; border-radius: 6px; background: #EF4444; }
.health-fill-healthy { height: 100%; border-radius: 6px; background: #22C55E; }

/* ── Alert boxes ── */
.alert-danger {
    background: #0F0808;
    border: 1px solid #7F1D1D;
    border-radius: 12px;
    padding: 14px 18px;
    margin: 10px 0;
    font-size: 13px;
    color: #FCA5A5;
    line-height: 1.6;
}
.alert-success {
    background: #080F0A;
    border: 1px solid #14532D;
    border-radius: 12px;
    padding: 14px 18px;
    margin: 10px 0;
    font-size: 13px;
    color: #86EFAC;
    line-height: 1.6;
}
.alert-warning {
    background: #0F0C08;
    border: 1px solid #713F12;
    border-radius: 12px;
    padding: 14px 18px;
    margin: 10px 0;
    font-size: 13px;
    color: #FDE047;
    line-height: 1.6;
}

/* ── Analysis output ── */
.analysis-box {
    background: #0A0A0A;
    border: 1px solid #EAB308;
    border-radius: 14px;
    padding: 1.75rem 2rem;
    font-size: 14px;
    color: #D0CEC6;
    line-height: 1.85;
    margin-top: 1rem;
}

/* ── Buttons ── */
.stButton > button {
    background: #EAB308 !important;
    color: #0A0A0A !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 13px !important;
    padding: 0.6rem 1.4rem !important;
    letter-spacing: 0.02em !important;
    transition: opacity 0.15s !important;
}
.stButton > button:hover { opacity: 0.85 !important; }
.stButton > button[kind="secondary"] {
    background: #1E1E1E !important;
    color: #888 !important;
}

/* ── Inputs ── */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
.stSelectbox > div > div {
    background: #0A0A0A !important;
    color: #F0EEE6 !important;
    border: 1px solid #1E1E1E !important;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
}
.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #EAB308 !important;
    box-shadow: 0 0 0 2px rgba(234,179,8,0.15) !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid #1E1E1E !important;
    gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    color: #555 !important;
    padding: 10px 20px !important;
    border-radius: 0 !important;
    border-bottom: 2px solid transparent !important;
}
.stTabs [aria-selected="true"] {
    color: #EAB308 !important;
    border-bottom: 2px solid #EAB308 !important;
    background: transparent !important;
}

/* ── File uploader ── */
.stFileUploader {
    background: #111111 !important;
    border: 1px dashed #333 !important;
    border-radius: 12px !important;
}

/* ── Divider ── */
hr { border-color: #1E1E1E !important; }

/* ── Spinner ── */
.stSpinner > div { border-top-color: #EAB308 !important; }

/* ── Progress ── */
.stProgress > div > div { background: #EAB308 !important; }

/* ── Labels ── */
label, .stSelectbox label, .stTextInput label, .stNumberInput label {
    color: #555 !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
}
</style>
""", unsafe_allow_html=True)

# ── Session state ────────────────────────────────────────────
if "expenses"       not in st.session_state: st.session_state.expenses       = []
if "analysis"       not in st.session_state: st.session_state.analysis       = ""
if "scanned_items"  not in st.session_state: st.session_state.scanned_items  = []

CATEGORIES = [
    "🏠 Rent",
    "🍔 Junk Food",
    "🥗 Healthy Food",
    "🚗 Transport",
    "📺 Subscriptions",
    "📚 Books & Study",
    "👕 Clothes",
    "📱 Things (Phone/Laptop)",
    "💧 Water",
    "🎉 Celebrations",
    "💰 Savings",
    "🔧 Other"
]

# ── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Student Budget & Health Coach</div>
    <div class="hero-title">Break<span>Even</span></div>
    <p class="hero-sub">Know where your money goes. Know what it does to your body.</p>
</div>
""", unsafe_allow_html=True)

# ── Layout: left column (inputs) | right column (expenses) ──
left, right = st.columns([1, 1], gap="large")

with left:

    # ── Income ──────────────────────────────────────────────
    st.markdown('<div class="section-eyebrow">Step 1</div><div class="section-title">Your Monthly Income</div>', unsafe_allow_html=True)
    income = st.number_input("Income ($)", min_value=0, value=800, label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Bill Scanner ─────────────────────────────────────────
    st.markdown('<div class="section-eyebrow">Step 2 — Fastest way</div><div class="section-title">📷 Scan a Bill</div>', unsafe_allow_html=True)

    upload_tab, camera_tab = st.tabs(["⬆️  Upload Image or PDF", "📷  Camera"])

    def scan_bill(file_data: bytes, media_type: str) -> list:
        is_pdf = media_type == "application/pdf"
        content_block = {
            "type": "document" if is_pdf else "image",
            "source": {
                "type": "base64",
                "media_type": media_type,
                "data": base64.standard_b64encode(file_data).decode("utf-8")
            }
        }
        msg = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1000,
            messages=[{
                "role": "user",
                "content": [
                    content_block,
                    {
                        "type": "text",
                        "text": """Read this receipt/bill. Extract every line item and price.
Categorize each as one of exactly: 🍔 Junk Food, 🥗 Healthy Food, 🏠 Rent, 🚗 Transport, 📺 Subscriptions, 📚 Books & Study, 👕 Clothes, 📱 Things (Phone/Laptop), 💧 Water, 🎉 Celebrations, 💰 Savings, 🔧 Other

Return ONLY valid JSON array, nothing else:
[{"name": "item name", "amount": 0.00, "category": "🍔 Junk Food"}]
If unreadable return: []"""
                    }
                ]
            }]
        )
        raw = msg.content[0].text.strip()
        if "```" in raw:
            raw = raw.split("```")[1].split("```")[0].replace("json","").strip()
        return json.loads(raw)

    with upload_tab:
        uploaded = st.file_uploader("Drop your bill here", type=["jpg","jpeg","png","webp","pdf"])
        if uploaded:
            if uploaded.type != "application/pdf":
                st.image(uploaded.read(), use_container_width=True)
                uploaded.seek(0)
            else:
                st.markdown(f'<div class="alert-warning">📄 <strong>{uploaded.name}</strong> ready to scan</div>', unsafe_allow_html=True)

            if st.button("🔍  Scan Bill", key="scan_upload"):
                with st.spinner("Reading your bill..."):
                    try:
                        items = scan_bill(uploaded.read(), uploaded.type)
                        if items:
                            st.session_state.scanned_items = items
                            st.success(f"Found {len(items)} items!")
                        else:
                            st.error("Couldn't read the bill — try a clearer photo.")
                    except Exception as e:
                        st.error(f"Scan failed: {e}")

    with camera_tab:
        st.caption("Works directly on your phone browser too")
        photo = st.camera_input("Point at your bill")
        if photo:
            if st.button("🔍  Scan Photo", key="scan_cam"):
                with st.spinner("Reading your bill..."):
                    try:
                        items = scan_bill(photo.read(), "image/jpeg")
                        if items:
                            st.session_state.scanned_items = items
                            st.success(f"Found {len(items)} items!")
                        else:
                            st.error("Couldn't read — try better lighting.")
                    except Exception as e:
                        st.error(f"Scan failed: {e}")

    # Show scanned items to confirm
    if st.session_state.scanned_items:
        st.markdown('<div class="section-eyebrow" style="margin-top:1rem;">Confirm scanned items</div>', unsafe_allow_html=True)
        selected = []
        for i, item in enumerate(st.session_state.scanned_items):
            c1, c2, c3 = st.columns([3, 2, 1])
            with c1:
                if st.checkbox(item["name"], value=True, key=f"sc_{i}"):
                    selected.append(item)
            with c2:
                st.caption(item["category"])
            with c3:
                st.caption(f"${item['amount']:.2f}")

        if st.button("➕  Add to Expenses"):
            for item in selected:
                st.session_state.expenses.append(item)
            st.session_state.scanned_items = []
            st.success(f"Added {len(selected)} items!")
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Manual Entry ─────────────────────────────────────────
    st.markdown('<div class="section-eyebrow">Step 2 — Or type it</div><div class="section-title">➕ Add Manually</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([3, 2])
    with c1:
        exp_name = st.text_input("What did you spend on?", placeholder="e.g. Maggi noodles")
    with c2:
        exp_cat = st.selectbox("Category", CATEGORIES)

    c3, c4 = st.columns([1, 3])
    with c3:
        exp_amt = st.number_input("Amount ($)", min_value=0.0, step=0.5)
    with c4:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Add Expense ➕"):
            if not exp_name.strip():
                st.warning("Enter what you spent on!")
            elif exp_amt <= 0:
                st.warning("Enter an amount!")
            else:
                st.session_state.expenses.append({
                    "name": exp_name,
                    "category": exp_cat,
                    "amount": exp_amt
                })
                st.rerun()

# ── RIGHT COLUMN ─────────────────────────────────────────────
with right:

    st.markdown('<div class="section-eyebrow">This month</div><div class="section-title">📋 Your Expenses</div>', unsafe_allow_html=True)

    if not st.session_state.expenses:
        st.markdown("""
        <div style="text-align:center;padding:3rem 1rem;background:#111;border:1px dashed #1E1E1E;border-radius:14px;">
            <div style="font-size:2.5rem;margin-bottom:1rem;">💸</div>
            <div style="color:#444;font-size:13px;">No expenses yet<br>Scan a bill or add manually</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # ── Stats ─────────────────────────────────────────────
        total      = sum(e["amount"] for e in st.session_state.expenses)
        remaining  = income - total
        junk_total = sum(e["amount"] for e in st.session_state.expenses if "Junk Food" in e["category"])
        healthy_total = sum(e["amount"] for e in st.session_state.expenses if "Healthy Food" in e["category"])

        rem_class  = "success" if remaining >= 0 else "danger"
        junk_class = "danger" if junk_total > income * 0.1 else "warning"

        st.markdown(f"""
        <div class="stat-row">
            <div class="stat-card">
                <div class="stat-label">Total Spent</div>
                <div class="stat-value">${total:.0f}</div>
                <div class="stat-sub">of ${income} income</div>
            </div>
            <div class="stat-card {rem_class}">
                <div class="stat-label">Remaining</div>
                <div class="stat-value {rem_class}">${remaining:.0f}</div>
                <div class="stat-sub">{"saved this month" if remaining >= 0 else "over budget!"}</div>
            </div>
            <div class="stat-card {junk_class}">
                <div class="stat-label">Junk Food</div>
                <div class="stat-value {junk_class}">${junk_total:.0f}</div>
                <div class="stat-sub">{(junk_total/income*100):.1f}% of income</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Health bar ────────────────────────────────────────
        food_total = junk_total + healthy_total
        if food_total > 0:
            junk_pct    = int((junk_total / food_total) * 100)
            healthy_pct = 100 - junk_pct
            st.markdown(f"""
            <div style="margin-bottom:1.5rem;">
                <div style="display:flex;justify-content:space-between;font-size:11px;color:#555;margin-bottom:4px;">
                    <span>🍔 Junk {junk_pct}%</span>
                    <span>Food health ratio</span>
                    <span>🥗 Healthy {healthy_pct}%</span>
                </div>
                <div style="display:flex;height:8px;border-radius:6px;overflow:hidden;background:#1E1E1E;">
                    <div style="width:{junk_pct}%;background:#EF4444;"></div>
                    <div style="width:{healthy_pct}%;background:#22C55E;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # ── Expense list ──────────────────────────────────────
        for i, exp in enumerate(st.session_state.expenses):
            c1, c2 = st.columns([6, 1])
            with c1:
                st.markdown(f"""
                <div class="expense-item">
                    <div>
                        <div class="expense-name">{exp['name']}</div>
                        <div class="expense-cat">{exp['category']}</div>
                    </div>
                    <div class="expense-amt">${exp['amount']:.2f}</div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("✕", key=f"del_{i}"):
                    st.session_state.expenses.pop(i)
                    st.rerun()

        # ── Junk food health warning ──────────────────────────
        if junk_total > income * 0.08:
            st.markdown(f"""
            <div class="alert-danger">
                🚨 <strong>${junk_total:.2f} spent on junk food</strong> — that's {(junk_total/income*100):.1f}% of your income going toward ultra-processed food. Over time: energy crashes, poor sleep, weight gain. See the analysis below for healthier, cheaper swaps.
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Analyze button ────────────────────────────────────
        if st.button("🧠  Get My Full Analysis", type="primary"):
            expenses_text = "\n".join([
                f"{e['category']}: {e['name']} — ${e['amount']:.2f}"
                for e in st.session_state.expenses
            ])
            with st.spinner("Analyzing your budget and health..."):
                msg = client.messages.create(
                    model="claude-haiku-4-5-20251001",
                    max_tokens=1000,
                    system="""You are BreakEven, a sharp, honest budget and health coach for college students.
Structure your response with these exact sections:
💰 BUDGET BREAKDOWN — totals, % of income per category, what's left
🍔 HEALTH REALITY — for any junk food: body impact + specific cheaper healthier swaps
📊 SPENDING SCORE — X/10 with one-line reason
💡 3 ACTIONS FOR NEXT MONTH — specific, numbered, actionable
Be direct, zero fluff, use real numbers from their data.""",
                    messages=[{
                        "role": "user",
                        "content": f"Monthly income: ${income}\n\nExpenses:\n{expenses_text}"
                    }]
                )
                st.session_state.analysis = msg.content[0].text

        if st.session_state.analysis:
            st.markdown(f"""
            <div class="analysis-box">
                {st.session_state.analysis.replace(chr(10), '<br>')}
            </div>
            """, unsafe_allow_html=True)

        # ── Clear all ─────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Clear All Expenses", key="clear"):
            st.session_state.expenses = []
            st.session_state.analysis = ""
            st.rerun()
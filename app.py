import hashlib
import html
import io
import json
import os
from typing import Any

import docx
import pdfplumber
import streamlit as st
from dotenv import load_dotenv

from analyzer import analyze_contract, answer_contract_question

load_dotenv()

st.set_page_config(
    page_title="ContractGuard AI",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

COLORS = {
    "bg": "#0A0D14",
    "panel": "#111827",
    "panel2": "#182132",
    "border": "#283548",
    "text": "#F8FAFC",
    "muted": "#A8B3C5",
    "accent": "#7C5CFC",
    "accent2": "#5B8CFF",
    "high": "#F05252",
    "medium": "#F6AD55",
    "low": "#38C98A",
}

RISK_META = {
    "high": {
        "label": "High risk",
        "color": COLORS["high"],
        "bg": "rgba(240,82,82,.12)",
    },
    "medium": {
        "label": "Medium risk",
        "color": COLORS["medium"],
        "bg": "rgba(246,173,85,.12)",
    },
    "low": {
        "label": "Low risk",
        "color": COLORS["low"],
        "bg": "rgba(56,201,138,.12)",
    },
}

st.markdown(
    f"""
<style>
:root {{
    --bg: {COLORS["bg"]};
    --panel: {COLORS["panel"]};
    --panel2: {COLORS["panel2"]};
    --border: {COLORS["border"]};
    --text: {COLORS["text"]};
    --muted: {COLORS["muted"]};
    --accent: {COLORS["accent"]};
}}

html, body, [class*="css"] {{
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}}

.stApp {{
    background:
        radial-gradient(circle at 8% 0%, rgba(124,92,252,.16), transparent 26rem),
        radial-gradient(circle at 100% 0%, rgba(91,140,255,.12), transparent 22rem),
        var(--bg);
    color: var(--text);
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

[data-testid="stSidebar"] {{
    background: rgba(17,24,39,.96);
    border-right: 1px solid var(--border);
}}

[data-testid="stSidebar"] * {{
    color: var(--text);
}}

h1, h2, h3 {{
    color: var(--text);
    letter-spacing: -0.025em;
}}

.cg-nav {{
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:18px;
    padding:8px 0 20px;
    border-bottom:1px solid var(--border);
    margin-bottom:28px;
}}

.cg-brand {{
    display:flex;
    gap:12px;
    align-items:center;
}}

.cg-logo {{
    width:42px;
    height:42px;
    border-radius:13px;
    display:flex;
    align-items:center;
    justify-content:center;
    background:linear-gradient(135deg,{COLORS["accent"]},{COLORS["accent2"]});
    color:white;
    font-weight:900;
    box-shadow:0 12px 28px rgba(124,92,252,.28);
}}

.cg-brand strong {{
    display:block;
    font-size:1.05rem;
}}

.cg-brand span {{
    color:var(--muted);
    font-size:.78rem;
}}

.cg-chip {{
    border:1px solid var(--border);
    background:rgba(17,24,39,.8);
    color:var(--muted);
    padding:8px 12px;
    border-radius:999px;
    font-size:.78rem;
}}

.cg-hero {{
    max-width:960px;
    margin:0 auto 34px;
    text-align:center;
    padding:24px 20px;
}}

.cg-eyebrow {{
    color:{COLORS["accent2"]};
    text-transform:uppercase;
    letter-spacing:.14em;
    font-weight:800;
    font-size:.74rem;
    margin-bottom:14px;
}}

.cg-hero h1 {{
    font-size:clamp(2.4rem,6vw,4.7rem);
    line-height:1.04;
    margin:0 0 16px;
}}

.cg-hero p {{
    color:var(--muted);
    line-height:1.7;
    max-width:760px;
    margin:0 auto;
    font-size:1.04rem;
}}

.cg-section {{
    background:rgba(17,24,39,.88);
    border:1px solid var(--border);
    border-radius:20px;
    padding:22px;
    box-shadow:0 18px 55px rgba(0,0,0,.18);
    margin-bottom:22px;
}}

.cg-section-title {{
    font-size:1.35rem;
    font-weight:800;
    margin-bottom:4px;
}}

.cg-section-subtitle {{
    color:var(--muted);
    margin-bottom:16px;
}}

[data-testid="stFileUploaderDropzone"] {{
    min-height:170px;
    background:var(--panel2);
    border:1px dashed var(--border);
    border-radius:16px;
}}

[data-testid="stFileUploaderDropzone"]:hover {{
    border-color:var(--accent);
    background:rgba(124,92,252,.08);
}}

[data-testid="stFileUploaderDropzone"] button {{
    background:var(--panel);
    color:var(--text);
    border:1px solid var(--border);
    border-radius:10px;
}}

.stTextArea textarea,
.stTextInput input {{
    background:var(--panel2) !important;
    border:1px solid var(--border) !important;
    color:var(--text) !important;
    border-radius:12px !important;
}}

.stButton > button {{
    width:100%;
    min-height:48px;
    border-radius:12px;
    border:1px solid transparent;
    background:linear-gradient(135deg,{COLORS["accent"]},{COLORS["accent2"]});
    color:white;
    font-weight:800;
}}

.stButton > button:hover {{
    filter:brightness(1.08);
    color:white;
}}

.cg-file {{
    padding:14px 16px;
    border:1px solid var(--border);
    background:var(--panel2);
    border-radius:12px;
    color:var(--muted);
    margin-top:12px;
}}

.cg-summary {{
    background:linear-gradient(180deg,rgba(24,33,50,.96),rgba(17,24,39,.96));
    border:1px solid var(--border);
    border-radius:18px;
    padding:24px;
    margin-bottom:18px;
}}

.cg-label {{
    color:{COLORS["accent2"]};
    text-transform:uppercase;
    letter-spacing:.12em;
    font-size:.72rem;
    font-weight:900;
    margin-bottom:10px;
}}

.cg-badge {{
    display:inline-flex;
    border-radius:999px;
    padding:6px 10px;
    font-size:.72rem;
    font-weight:900;
    text-transform:uppercase;
    letter-spacing:.04em;
    color:var(--risk);
    background:var(--risk-bg);
    margin-bottom:12px;
}}

.cg-summary p {{
    color:var(--muted);
    line-height:1.7;
    margin-bottom:0;
}}

.cg-metrics {{
    display:grid;
    grid-template-columns:repeat(4,minmax(0,1fr));
    gap:12px;
    margin-bottom:20px;
}}

.cg-metric {{
    background:var(--panel);
    border:1px solid var(--border);
    border-radius:15px;
    padding:18px;
}}

.cg-value {{
    font-size:2rem;
    font-weight:900;
    color:var(--metric,var(--text));
}}

.cg-metric-label {{
    color:var(--muted);
    font-size:.8rem;
    margin-top:6px;
}}

.cg-priority {{
    background:rgba(124,92,252,.10);
    border:1px solid rgba(124,92,252,.30);
    border-radius:14px;
    padding:18px;
    margin-bottom:20px;
}}

.cg-priority-item {{
    color:var(--muted);
    margin-top:8px;
}}

.cg-clause {{
    position:relative;
    overflow:hidden;
    background:var(--panel);
    border:1px solid var(--border);
    border-radius:15px;
    padding:20px;
    margin-bottom:14px;
}}

.cg-clause:before {{
    content:"";
    position:absolute;
    left:0;
    top:0;
    bottom:0;
    width:4px;
    background:var(--risk);
}}

.cg-clause-head {{
    display:flex;
    justify-content:space-between;
    gap:12px;
}}

.cg-category {{
    font-size:1.05rem;
    font-weight:800;
}}

.cg-number {{
    color:var(--muted);
    font-size:.78rem;
}}

.cg-quote {{
    background:var(--panel2);
    border:1px solid var(--border);
    border-radius:10px;
    padding:13px;
    color:var(--muted);
    margin:14px 0;
    line-height:1.55;
}}

.cg-subhead {{
    color:var(--text);
    font-size:.8rem;
    font-weight:900;
    margin-top:12px;
}}

.cg-copy {{
    color:var(--muted);
    line-height:1.62;
    margin-top:4px;
}}

.cg-negotiation {{
    border-top:1px solid var(--border);
    padding-top:12px;
    margin-top:14px;
}}

.cg-chat {{
    background:rgba(17,24,39,.92);
    border:1px solid var(--border);
    border-radius:18px;
    padding:22px;
    margin-top:26px;
}}

[data-testid="stChatMessage"] {{
    background:var(--panel2);
    border:1px solid var(--border);
    border-radius:14px;
}}

.cg-footer {{
    text-align:center;
    color:var(--muted);
    font-size:.8rem;
    border-top:1px solid var(--border);
    padding-top:22px;
    margin:38px 0 16px;
}}

@media(max-width:900px) {{
    .cg-metrics {{
        grid-template-columns:repeat(2,1fr);
    }}
}}

@media(max-width:620px) {{
    .cg-chip {{
        display:none;
    }}
    .cg-metrics {{
        grid-template-columns:1fr;
    }}
    .cg-clause-head {{
        flex-direction:column;
    }}
}}
</style>
""",
    unsafe_allow_html=True,
)


def safe(value: Any) -> str:
    return html.escape(str(value or "").strip())


def extract_text(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    uploaded_file.seek(0)
    raw = uploaded_file.read()

    if name.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(raw)) as pdf:
            return "\n\n".join(
                (page.extract_text() or "")
                for page in pdf.pages
            ).strip()

    if name.endswith(".docx"):
        document = docx.Document(io.BytesIO(raw))
        parts = [
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        for table in document.tables:
            for row in table.rows:
                line = " | ".join(
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                )
                if line:
                    parts.append(line)

        return "\n\n".join(parts).strip()

    if name.endswith(".txt"):
        return raw.decode("utf-8", errors="ignore").strip()

    raise ValueError("Unsupported file type.")


def contract_hash(text: str) -> str:
    normalized = " ".join(text.split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def get_saved_api_key() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets:
            return str(st.secrets["GROQ_API_KEY"])
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "")


def calculate_score(clauses: list[dict[str, Any]]) -> int:
    if not clauses:
        return 0

    weights = {
        "high": 18,
        "medium": 8,
        "low": 1,
    }

    total_penalty = sum(
        weights.get(
            str(clause.get("risk_level", "")).lower(),
            8,
        )
        for clause in clauses
    )

    maximum = len(clauses) * 18
    return max(0, min(100, round(100 - (total_penalty / maximum) * 100)))


def render_clause(clause: dict[str, Any], index: int) -> None:
    risk = str(clause.get("risk_level", "medium")).lower()
    meta = RISK_META.get(risk, RISK_META["medium"])

    category = safe(clause.get("category", "Other"))
    clause_text = safe(clause.get("clause_text"))
    explanation = safe(clause.get("plain_english"))
    impact = safe(clause.get("business_impact"))
    negotiation = safe(clause.get("suggested_negotiation"))

    impact_html = ""
    if impact:
        impact_html = (
            '<div class="cg-subhead">Business impact</div>'
            f'<div class="cg-copy">{impact}</div>'
        )

    negotiation_html = ""
    if negotiation:
        negotiation_html = (
            '<div class="cg-negotiation">'
            f'<div class="cg-subhead" style="color:{COLORS["accent2"]};">'
            'Suggested negotiation'
            '</div>'
            f'<div class="cg-copy">{negotiation}</div>'
            '</div>'
        )

    card_html = (
        f'<div class="cg-clause" style="--risk:{meta["color"]};">'
        '<div class="cg-clause-head">'
        '<div>'
        f'<div class="cg-badge" '
        f'style="--risk:{meta["color"]};--risk-bg:{meta["bg"]};">'
        f'{meta["label"]}'
        '</div>'
        f'<div class="cg-category">{category}</div>'
        '</div>'
        f'<div class="cg-number">Clause {index:02d}</div>'
        '</div>'
        f'<div class="cg-quote">“{clause_text}”</div>'
        '<div class="cg-subhead">Plain-English explanation</div>'
        f'<div class="cg-copy">{explanation}</div>'
        f'{impact_html}'
        f'{negotiation_html}'
        '</div>'
    )

    st.markdown(card_html, unsafe_allow_html=True)


for key, default in {
    "analysis_result": None,
    "analysis_hash": None,
    "analysis_contract_text": "",
    "chat_messages": [],
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


with st.sidebar:
    st.markdown("## ⚖️ ContractGuard AI")
    st.caption("DEVELOP BY: Caleb Adewale, Kelvin Iyenoma, Donal Rahill | Natasha Chewe Mulenga.")
    st.caption("Contract intelligence for freelancers and small businesses.")
    st.caption("DISCLAIMER: Not a substitute for legal advice.")
    st.divider()

    api_key = st.text_input(
        "Groq API key",
        value=get_saved_api_key(),
        type="password",
        placeholder="Enter your Groq API key",
        help="You may also store GROQ_API_KEY in a .env file.",
    )

    if api_key:
        st.success("API key detected.")
    else:
        st.info("Enter a Groq API key before analysis.")

    st.divider()
    st.markdown("### Supported files")
    st.caption("PDF, DOCX, and TXT.")

    st.markdown("### Included tools")
    st.caption("Risk analysis, plain-English explanations, negotiation suggestions, JSON export, and follow-up chat.")

    if st.button("Reset application", use_container_width=True):
        st.session_state.analysis_result = None
        st.session_state.analysis_hash = None
        st.session_state.analysis_contract_text = ""
        st.session_state.chat_messages = []
        st.rerun()

    st.divider()
    st.caption("Informational analysis only. This is not legal advice.")


st.markdown(
    """
<div class="cg-nav">
    <div class="cg-brand">
        <div class="cg-logo">CG</div>
        <div>
            <strong>ContractGuard AI </strong>
            <span>Commercial contract intelligence</span>
        </div>
    </div>
    <div class="cg-chip">Analyze. Understand. Negotiate.</div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="cg-hero">
    <div class="cg-eyebrow">AI contract review</div>
    <h1>Understand the agreement before you sign it.</h1>
    <p>
        ContractGuard AI reviews the current contract, identifies important clauses,
        explains business risks, suggests negotiation positions, and answers follow-up
        questions after the analysis.
        DISCLAIMER: Not a substitute for legal advice.
    </p>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown('<div class="cg-section">', unsafe_allow_html=True)
st.markdown('<div class="cg-section-title">Review a contract</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="cg-section-subtitle">Upload a contract or paste the complete text.</div>',
    unsafe_allow_html=True,
)

upload_tab, paste_tab = st.tabs(["Upload document", "Paste contract text"])

contract_text = ""
file_label = ""

with upload_tab:
    uploaded_file = st.file_uploader(
        "Upload contract",
        type=["pdf", "docx", "txt"],
        help="Text-based PDFs work best. Scanned PDFs may require OCR.",
    )

    if uploaded_file is not None:
        try:
            contract_text = extract_text(uploaded_file)
            file_label = uploaded_file.name

            if contract_text:
                st.markdown(
                    f"""
<div class="cg-file">
    <strong>{safe(file_label)}</strong><br>
    {len(contract_text):,} readable characters extracted.
</div>
""",
                    unsafe_allow_html=True,
                )
            else:
                st.warning("No readable text was found.")

        except Exception as exc:
            st.error(f"Could not read the file: {exc}")

with paste_tab:
    pasted = st.text_area(
        "Paste full contract",
        height=280,
        placeholder="Paste the complete contract here.",
    )

    if pasted.strip():
        contract_text = pasted.strip()
        file_label = "Pasted contract"

st.markdown("</div>", unsafe_allow_html=True)

current_hash = contract_hash(contract_text) if contract_text.strip() else None

if (
    current_hash
    and st.session_state.analysis_hash
    and current_hash != st.session_state.analysis_hash
):
    st.session_state.analysis_result = None
    st.session_state.analysis_hash = None
    st.session_state.analysis_contract_text = ""
    st.session_state.chat_messages = []

run_analysis = st.button(
    "Analyze Contract",
    type="primary",
    use_container_width=True,
)

if run_analysis:
    if not contract_text.strip():
        st.error("Upload a contract or paste contract text first.")
        st.stop()

    if not api_key.strip():
        st.error("Enter a valid Groq API key.")
        st.stop()

    with st.spinner("Analyzing the current contract..."):
        result = analyze_contract(contract_text, api_key.strip())

    st.session_state.analysis_result = result
    st.session_state.analysis_hash = current_hash
    st.session_state.analysis_contract_text = contract_text
    st.session_state.chat_messages = []

result = st.session_state.analysis_result

if result:
    if result.get("mode") == "error":
        st.error(result.get("overall_summary", "The analysis failed."))
        if result.get("error"):
            st.code(result["error"])
        st.stop()

    clauses = result.get("clauses", [])
    overall_risk = str(result.get("overall_risk_level", "medium")).lower()
    meta = RISK_META.get(overall_risk, RISK_META["medium"])

    high = sum(str(c.get("risk_level", "")).lower() == "high" for c in clauses)
    medium = sum(str(c.get("risk_level", "")).lower() == "medium" for c in clauses)
    low = sum(str(c.get("risk_level", "")).lower() == "low" for c in clauses)
    score = calculate_score(clauses)

    st.markdown('<div class="cg-section">', unsafe_allow_html=True)
    st.markdown("## Contract analysis")

    st.markdown(
        f"""
<div class="cg-summary">
    <div class="cg-label">Executive summary</div>
    <div
        class="cg-badge"
        style="--risk:{meta['color']};--risk-bg:{meta['bg']};"
    >
        {meta['label']}
    </div>
    <h2>{safe(result.get('contract_title', 'Commercial Agreement'))}</h2>
    <p>{safe(result.get('overall_summary'))}</p>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
<div class="cg-metrics">
    <div class="cg-metric">
        <div class="cg-value">{score}</div>
        <div class="cg-metric-label">Contract score</div>
    </div>
    <div class="cg-metric">
        <div class="cg-value" style="--metric:{COLORS['high']};">{high}</div>
        <div class="cg-metric-label">High risk</div>
    </div>
    <div class="cg-metric">
        <div class="cg-value" style="--metric:{COLORS['medium']};">{medium}</div>
        <div class="cg-metric-label">Medium risk</div>
    </div>
    <div class="cg-metric">
        <div class="cg-value" style="--metric:{COLORS['low']};">{low}</div>
        <div class="cg-metric-label">Low risk</div>
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    priority = result.get("priority_issues", [])
    if priority:
        items = "".join(
            f'<div class="cg-priority-item"><strong>{i:02d}</strong>&nbsp;&nbsp;{safe(item)}</div>'
            for i, item in enumerate(priority, 1)
        )
        st.markdown(
            f'<div class="cg-priority"><strong>Priority issues</strong>{items}</div>',
            unsafe_allow_html=True,
        )

    ordered = sorted(
        clauses,
        key=lambda c: {
            "high": 0,
            "medium": 1,
            "low": 2,
        }.get(str(c.get("risk_level", "")).lower(), 3),
    )

    all_tab, high_tab, medium_tab, low_tab = st.tabs(
        [
            f"All ({len(clauses)})",
            f"High ({high})",
            f"Medium ({medium})",
            f"Low ({low})",
        ]
    )

    with all_tab:
        for index, clause in enumerate(ordered, 1):
            render_clause(clause, index)

    with high_tab:
        subset = [c for c in ordered if str(c.get("risk_level", "")).lower() == "high"]
        if not subset:
            st.success("No high-risk clauses were identified.")
        for index, clause in enumerate(subset, 1):
            render_clause(clause, index)

    with medium_tab:
        subset = [c for c in ordered if str(c.get("risk_level", "")).lower() == "medium"]
        if not subset:
            st.info("No medium-risk clauses were identified.")
        for index, clause in enumerate(subset, 1):
            render_clause(clause, index)

    with low_tab:
        subset = [c for c in ordered if str(c.get("risk_level", "")).lower() == "low"]
        if not subset:
            st.info("No low-risk clauses were identified.")
        for index, clause in enumerate(subset, 1):
            render_clause(clause, index)

    st.download_button(
        "Download JSON Analysis",
        data=json.dumps(result, indent=2, ensure_ascii=False),
        file_name="contractguard_analysis.json",
        mime="application/json",
        use_container_width=True,
    )

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="cg-chat">', unsafe_allow_html=True)
    st.markdown("## Ask ContractGuard AI")
    st.caption("Ask questions about the contract that was just analyzed.")

    prompt_columns = st.columns(3)
    suggested_prompts = [
        "What are the payment terms?",
        "How can either party terminate?",
        "What should I negotiate first?",
    ]

    selected_prompt = None

    for column, label in zip(prompt_columns, suggested_prompts):
        with column:
            if st.button(label, key=f"suggested_{label}", use_container_width=True):
                selected_prompt = label

    for message in st.session_state.chat_messages:
        avatar = "⚖️" if message["role"] == "assistant" else "👤"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    typed_prompt = st.chat_input("Ask a question about this contract...")
    prompt = selected_prompt or typed_prompt

    if prompt:
        st.session_state.chat_messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar="⚖️"):
            try:
                with st.spinner("Reviewing the contract..."):
                    answer = answer_contract_question(
                        contract_text=st.session_state.analysis_contract_text,
                        analysis_result=result,
                        question=prompt,
                        chat_history=st.session_state.chat_messages[:-1],
                        api_key=api_key.strip(),
                    )

                st.markdown(answer)
                st.session_state.chat_messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as exc:
                error_text = f"I could not answer the question. {exc}"
                st.error(error_text)
                st.session_state.chat_messages.append(
                    {"role": "assistant", "content": error_text}
                )

    if st.button("Clear contract chat", use_container_width=True):
        st.session_state.chat_messages = []
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    """
<div class="cg-footer">
    ContractGuard AI provides informational analysis only.
    Consult a licensed attorney for legal advice.
    <br><br>
    © 2026 ContractGuard AI
</div>
""",
    unsafe_allow_html=True,
)

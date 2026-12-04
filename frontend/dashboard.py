import html
import os
import time

import requests
import streamlit as st
from components.cursor_effects import inject_cursor_effects
from components.voice_orb import render_live_command_center
from timeline_chart import create_timeline_chart

from backend.config import GROQ_API_KEY

API = os.getenv("API_URL", "http://127.0.0.1:8000")


def fetch_with_retry(method, endpoint, retries=5, delay=3, **kwargs):
    """Attempt an HTTP request multiple times if connection fails (e.g. backend still booting)."""
    for attempt in range(retries):
        try:
            if method == "GET":
                resp = requests.get(f"{API}{endpoint}", **kwargs)
            else:
                resp = requests.post(f"{API}{endpoint}", **kwargs)
            return resp
        except requests.exceptions.ConnectionError:
            if attempt < retries - 1:
                time.sleep(delay)
            else:
                raise


def _inject_obsidian_biolume_css() -> None:
    """Inject Obsidian Biolume & Champagne Gold theme, typography, and spotlight CSS."""
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@600;700&display=swap');

            :root {
                --fs-bg: #06080D;
                --fs-glass: rgba(14, 19, 29, 0.65);
                --fs-border: rgba(255, 255, 255, 0.07);
                --fs-specular: inset 0 1px 0 rgba(255, 255, 255, 0.08);
                --fs-text: #F4F7FB;
                --fs-muted: #94A3B8;
                --fs-dim: #64748B;
                --fs-mint: #00F0B5;
                --fs-gold: #E2B979;
                --fs-crimson: #FF4D6D;
                --fs-amber: #FFB703;
                --fs-display: 'Space Grotesk', sans-serif;
                --fs-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
                --fs-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
            }

            /* De-Streamlit the Chrome */
            #MainMenu, footer, [data-testid="stDecoration"], [data-testid="stToolbar"] {
                display: none !important;
            }
            [data-testid="stHeader"] {
                background: transparent !important;
                height: 2.25rem;
            }
            [data-testid="collapsedControl"],
            [data-testid="stSidebarCollapsedControl"] {
                background: rgba(14, 19, 29, 0.72) !important;
                backdrop-filter: blur(14px) saturate(140%) !important;
                border: 1px solid var(--fs-border) !important;
                border-radius: 999px !important;
                box-shadow: var(--fs-specular) !important;
                top: 0.75rem !important;
                left: 0.75rem !important;
            }

            @keyframes fsMeshDrift {
                0%, 100% { background-position: 0% 0%, 0 0; }
                50% { background-position: 100% 60%, 0 0; }
            }

            @keyframes fsBeaconPulse {
                0%, 100% { transform: scale(1); opacity: 1; }
                50% { transform: scale(1.45); opacity: 0.6; }
            }

            /* Primary Canvas: Deep Void Obsidian + Ambient Mesh + 24px Micro-Dot Grid */
            .stApp {
                background-color: var(--fs-bg);
                background-image:
                    radial-gradient(ellipse 75% 55% at 18% 12%, rgba(0, 240, 181, 0.08), transparent 60%),
                    radial-gradient(ellipse 65% 50% at 85% 22%, rgba(79, 70, 229, 0.08), transparent 62%),
                    radial-gradient(rgba(255, 255, 255, 0.065) 1px, transparent 1px);
                background-size: 140% 140%, 140% 140%, 24px 24px;
                animation: fsMeshDrift 26s ease-in-out infinite;
                color: var(--fs-text);
                font-family: var(--fs-sans);
            }

            .block-container {
                padding-top: 1.15rem;
                padding-bottom: 2.25rem;
                max-width: 1420px;
                position: relative;
                z-index: 1;
            }

            h1, h2, h3, h4, h5 {
                font-family: var(--fs-display) !important;
                letter-spacing: -0.03em !important;
                color: var(--fs-text) !important;
            }

            .fs-tabular,
            [data-testid="stMetricValue"] {
                font-variant-numeric: tabular-nums;
                font-family: var(--fs-mono);
            }

            /* Bento Spotlight & Glassmorphism */
            .fs-header,
            .fs-kpi-card,
            .fs-bento-card,
            [data-testid="stVerticalBlockBorderWrapper"] {
                position: relative;
                overflow: hidden;
                background: var(--fs-glass) !important;
                backdrop-filter: blur(18px) saturate(140%);
                -webkit-backdrop-filter: blur(18px) saturate(140%);
                border: 1px solid var(--fs-border) !important;
                box-shadow: var(--fs-specular), 0 14px 36px rgba(0, 0, 0, 0.32);
                border-radius: 14px !important;
                transition: transform 0.2s ease, border-color 0.25s ease;
            }

            .fs-header::before,
            .fs-kpi-card::before,
            .fs-bento-card::before,
            [data-testid="stVerticalBlockBorderWrapper"]::before {
                content: "";
                position: absolute;
                inset: 0;
                pointer-events: none;
                border-radius: inherit;
                background: radial-gradient(
                    290px circle at var(--mouse-x, -999px) var(--mouse-y, -999px),
                    rgba(0, 240, 181, 0.18),
                    rgba(226, 185, 121, 0.075) 45%,
                    transparent 75%
                );
                opacity: 0;
                transition: opacity 0.25s ease;
                z-index: 0;
            }

            .fs-header:hover::before,
            .fs-kpi-card:hover::before,
            .fs-bento-card:hover::before,
            [data-testid="stVerticalBlockBorderWrapper"]:hover::before {
                opacity: 1;
            }

            /* Custom Command Header */
            .fs-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                flex-wrap: wrap;
                gap: 14px;
                padding: 16px 20px;
                margin-bottom: 12px;
            }

            .fs-brand-title {
                font-family: var(--fs-display);
                font-size: 1.45rem;
                font-weight: 700;
                letter-spacing: -0.03em;
                color: var(--fs-text);
                display: flex;
                align-items: center;
                gap: 10px;
            }

            .fs-brand-accent {
                color: var(--fs-mint);
            }

            .fs-brand-sub {
                font-size: 0.82rem;
                color: var(--fs-muted);
                margin-top: 2px;
            }

            .fs-status-cluster {
                display: flex;
                align-items: center;
                gap: 10px;
                flex-wrap: wrap;
            }

            .fs-conn-pill {
                display: inline-flex;
                align-items: center;
                gap: 7px;
                font-family: var(--fs-mono);
                font-size: 0.72rem;
                letter-spacing: 0.04em;
                color: var(--fs-mint);
                background: rgba(0, 240, 181, 0.09);
                border: 1px solid rgba(0, 240, 181, 0.28);
                padding: 5px 11px;
                border-radius: 999px;
            }

            .fs-conn-dot {
                width: 7px;
                height: 7px;
                border-radius: 50%;
                background: var(--fs-mint);
                box-shadow: 0 0 10px rgba(0, 240, 181, 0.9);
                animation: fsBeaconPulse 1.9s ease-in-out infinite;
            }

            .fs-gold-pill {
                font-family: var(--fs-mono);
                font-size: 0.72rem;
                letter-spacing: 0.04em;
                color: var(--fs-gold);
                background: rgba(226, 185, 121, 0.09);
                border: 1px solid rgba(226, 185, 121, 0.28);
                padding: 5px 11px;
                border-radius: 999px;
            }

            /* Inputs & Dropzone */
            [data-testid="stFileUploaderDropzone"] {
                background: rgba(6, 8, 13, 0.65);
                border: 1px dashed rgba(0, 240, 181, 0.32);
                border-radius: 12px;
            }

            textarea, input, [data-baseweb="select"] > div {
                border-radius: 9px !important;
                border-color: var(--fs-border) !important;
                background-color: rgba(6, 8, 13, 0.75) !important;
            }

            /* Magnetic + Shimmer Buttons */
            .stButton > button {
                position: relative;
                overflow: hidden;
                border-radius: 10px;
                font-weight: 600;
                font-family: var(--fs-sans);
                border: 1px solid var(--fs-border);
                background: rgba(14, 19, 29, 0.78);
                color: var(--fs-text);
                transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.2s ease, filter 0.2s ease;
            }

            .stButton > button:hover {
                border-color: rgba(226, 185, 121, 0.4);
                color: var(--fs-gold);
            }

            .stButton > button[kind="primary"] {
                background: linear-gradient(135deg, #00F0B5 0%, #00C49A 100%) !important;
                color: #06080D !important;
                border: none !important;
                box-shadow: 0 4px 18px rgba(0, 240, 181, 0.22);
            }

            .stButton > button[kind="primary"]::after {
                content: "";
                position: absolute;
                top: 0;
                left: -120%;
                width: 75%;
                height: 100%;
                background: linear-gradient(
                    110deg,
                    transparent 0%,
                    rgba(255, 255, 255, 0.38) 50%,
                    transparent 100%
                );
                transition: left 0.65s ease;
                pointer-events: none;
            }

            .stButton > button[kind="primary"]:hover::after {
                left: 140%;
            }

            /* KPI Cards */
            .fs-kpi-row {
                display: grid;
                grid-template-columns: repeat(4, minmax(0, 1fr));
                gap: 12px;
                margin: 10px 0 16px 0;
            }

            .fs-kpi-card {
                padding: 13px 15px;
                transform-style: preserve-3d;
            }

            .fs-kpi-label {
                font-family: var(--fs-mono);
                font-size: 0.68rem;
                font-weight: 600;
                letter-spacing: 0.08em;
                text-transform: uppercase;
                color: var(--fs-dim);
                margin-bottom: 5px;
            }

            .fs-kpi-val {
                font-family: var(--fs-display);
                font-size: 1.08rem;
                font-weight: 700;
                color: var(--fs-text);
                font-variant-numeric: tabular-nums;
            }

            /* Champagne Gold Entity Chips */
            .fs-pill {
                display: inline-flex;
                align-items: center;
                gap: 6px;
                font-size: 0.78rem;
                font-weight: 500;
                padding: 4px 11px;
                margin: 3px 6px 3px 0;
                border-radius: 999px;
                background: rgba(226, 185, 121, 0.09);
                border: 1px solid rgba(226, 185, 121, 0.32);
                color: #F7E5C4;
            }

            .fs-badge-low { color: var(--fs-mint); }
            .fs-badge-mod { color: var(--fs-amber); }
            .fs-badge-high { color: var(--fs-crimson); }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _risk_meta(risk_obj) -> tuple[str, int | str, str]:
    """Return (level_label, numeric_score, css_class) for a risk payload."""
    if isinstance(risk_obj, dict):
        score = risk_obj.get("score", "N/A")
        level = str(risk_obj.get("risk_level", "Low"))
    else:
        score = "N/A"
        level = str(risk_obj or "Low")

    lower = level.lower()
    if "high" in lower or (isinstance(score, (int, float)) and score >= 50):
        css_cls = "fs-badge-high"
    elif "mod" in lower or (isinstance(score, (int, float)) and score >= 20):
        css_cls = "fs-badge-mod"
    else:
        css_cls = "fs-badge-low"
    return level, score, css_cls


def _format_entities_html(entities) -> str:
    """Render extracted financial entities as Champagne Gold HTML chips."""
    if not entities:
        return (
            '<span style="color:#64748B;font-size:0.85rem;">No financial entities detected.</span>'
        )

    pills = []
    for item in entities:
        if isinstance(item, dict):
            raw_kw = str(item.get("entity", "")).strip()
            raw_amt = str(item.get("amount", "")).strip()
            kw = html.escape(raw_kw.title())
            amt = html.escape(raw_amt)
        else:
            raw_kw = str(item).strip()
            raw_amt = ""
            kw = html.escape(raw_kw.title())
            amt = ""

        if raw_amt and raw_amt.lower() == raw_kw.lower():
            pills.append(
                f'<span class="fs-pill"><span style="color:#00F0B5;font-family:JetBrains Mono,monospace;">{amt}</span></span>'
            )
        elif amt:
            amt_html = (
                f'<span style="color:#00F0B5;font-family:JetBrains Mono,monospace;">{amt}</span>'
            )
            pills.append(f'<span class="fs-pill">{kw} {amt_html}</span>')
        else:
            pills.append(f'<span class="fs-pill">{kw}</span>')
    return "".join(pills)


def _render_command_header() -> str:
    """Render the custom Command Header and segmented mode switcher."""
    conn_label = "Connected • Groq LPU" if GROQ_API_KEY else "Connected • Local Stream"
    st.markdown(
        f"""
        <div class="fs-header">
            <div>
                <div class="fs-brand-title">
                    Fin<span class="fs-brand-accent">Sense</span>
                </div>
                <div class="fs-brand-sub">
                    Next-gen quantitative conversation intelligence &amp; real-time risk telemetry
                </div>
            </div>
            <div class="fs-status-cluster">
                <span class="fs-conn-pill">
                    <span class="fs-conn-dot"></span>
                    {html.escape(conn_label)}
                </span>
                <span class="fs-gold-pill">{html.escape(API)}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    modes = [
        ("Live Streaming", "Live Streaming"),
        ("Batch Capture", "Batch Capture"),
        ("Conversation Vault", "Conversation Vault"),
    ]
    if "active_mode" not in st.session_state:
        st.session_state["active_mode"] = "Live Streaming"

    nav_cols = st.columns(3, gap="small")
    for col, (mode_key, label) in zip(nav_cols, modes, strict=True):
        with col:
            is_active = st.session_state["active_mode"] == mode_key
            if st.button(
                label,
                key=f"nav_mode_{mode_key}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["active_mode"] = mode_key
                st.rerun()

    return st.session_state["active_mode"]


def _render_capture_tab() -> None:
    """Render the Batch Capture (Audio Upload & Recording) view."""
    if not GROQ_API_KEY:
        st.warning(
            "Batch Capture requires a Groq API key. Live Streaming remains available without it."
        )

    col_upload, col_record = st.columns(2, gap="medium")

    with col_upload:
        with st.container(border=True):
            st.markdown("##### Upload Audio Asset")
            uploaded_file = st.file_uploader(
                "Drop a financial recording (.wav, .mp3)",
                type=["wav", "mp3"],
            )

    with col_record:
        with st.container(border=True):
            st.markdown("##### Direct Microphone Capture")
            audio_value = st.audio_input("Record a financial conversation directly")

    audio_to_process = audio_value or uploaded_file

    lang_options = {
        "Auto-Detect": "",
        "English": "en",
        "Hindi": "hi",
        "Telugu": "te",
        "Tamil": "ta",
        "Kannada": "kn",
        "Malayalam": "ml",
        "Marathi": "mr",
        "Bengali": "bn",
        "Gujarati": "gu",
        "Tinglish (Telugu+English)": "te",
        "Hinglish (Hindi+English)": "hi",
    }

    ctrl_left, ctrl_right = st.columns([2, 1], gap="medium")
    with ctrl_left:
        selected_lang = st.selectbox(
            "Spoken language hint (improves regional transcription accuracy)",
            options=list(lang_options.keys()),
            index=0,
        )
    lang_hint = lang_options[selected_lang]

    with ctrl_right:
        st.markdown("<div style='height: 27px;'></div>", unsafe_allow_html=True)
        analyze_clicked = st.button(
            "Analyze Conversation",
            type="primary",
            disabled=(not audio_to_process or not GROQ_API_KEY),
            use_container_width=True,
        )

    if audio_to_process and analyze_clicked:
        with st.status("Running FinSense quantitative pipeline...", expanded=True) as status:
            try:
                filename = getattr(audio_to_process, "name", "recording.wav")
                form_data = {}
                if lang_hint:
                    form_data["language_hint"] = (None, lang_hint)

                status.write("Uploading audio & transcribing via Groq Whisper...")
                response = fetch_with_retry(
                    "POST",
                    "/upload_audio",
                    retries=8,
                    delay=6,
                    files={"file": (filename, audio_to_process.getvalue()), **form_data},
                )
                if response.status_code == 200:
                    status.write("Extracting financial entities, sentiment, and risk telemetry...")
                    st.session_state.result = response.json()
                    status.update(label="Analysis complete", state="complete", expanded=False)
                else:
                    status.update(label="Analysis failed", state="error", expanded=True)
                    st.error(f"Error from backend: {response.text}")
            except Exception as exc:
                status.update(label="Connection error", state="error", expanded=True)
                st.error(f"Backend server error: {exc}")

    if st.session_state.result:
        res = st.session_state.result
        risk_level, risk_score, risk_cls = _risk_meta(res.get("risk", {}))
        emotion_val = res.get("emotion", "Neutral")
        if isinstance(emotion_val, dict):
            emotion_val = emotion_val.get("label", "Neutral")
        entities = res.get("entities", [])

        st.markdown(
            f"""
            <div class="fs-kpi-row">
                <div class="fs-kpi-card">
                    <div class="fs-kpi-label">Detected Language</div>
                    <div class="fs-kpi-val">{html.escape(str(res.get("language", "Unknown")))}</div>
                </div>
                <div class="fs-kpi-card">
                    <div class="fs-kpi-label">Sentiment / Emotion</div>
                    <div class="fs-kpi-val">{html.escape(str(emotion_val))}</div>
                </div>
                <div class="fs-kpi-card">
                    <div class="fs-kpi-label">Risk Telemetry</div>
                    <div class="fs-kpi-val {risk_cls}">{html.escape(risk_level)} ({html.escape(str(risk_score))})</div>
                </div>
                <div class="fs-kpi-card">
                    <div class="fs-kpi-label">Gold Entities</div>
                    <div class="fs-kpi-val" style="color:#E2B979;">{len(entities)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns(2, gap="medium")
        with col1:
            with st.container(border=True):
                st.markdown("##### Transcript & Translation")
                st.caption("Native Audio Script")
                edited_native = st.text_area(
                    "Edit native transcript",
                    value=res.get("transcript", ""),
                    key=f"capture_native_{res.get('_id', 'temp')}",
                    height=115,
                    label_visibility="collapsed",
                )

                st.caption("English Translation")
                edited_english = st.text_area(
                    "Edit English translation",
                    value=res.get("translated_transcript", ""),
                    key=f"capture_english_{res.get('_id', 'temp')}",
                    height=115,
                    label_visibility="collapsed",
                )

                doc_id = res.get("_id")
                if doc_id and st.button("Save Transcript Edits", key=f"save_capture_{doc_id}"):
                    try:
                        save_resp = requests.post(
                            f"{API}/edit_conversation",
                            json={
                                "_id": doc_id,
                                "transcript": edited_native,
                                "translated_transcript": edited_english,
                            },
                        )
                        if save_resp.status_code == 200 and save_resp.json().get("success"):
                            st.success("Transcript edits saved.")
                            res["transcript"] = edited_native
                            res["translated_transcript"] = edited_english
                        else:
                            st.error("Failed to save edits.")
                    except Exception as exc:
                        st.error(f"Error saving: {exc}")

                st.caption("Captured Financial Entities")
                st.markdown(_format_entities_html(entities), unsafe_allow_html=True)

        with col2:
            with st.container(border=True):
                st.markdown("##### AI Structured Insights")
                summary = res.get("summary", {})
                if isinstance(summary, dict):
                    st.markdown(f"**Topic:** {summary.get('topic', 'N/A')}")
                    st.markdown(f"**Intent:** {summary.get('intent', 'N/A')}")

                    decisions = summary.get("decisions", [])
                    if decisions:
                        st.markdown("**Decisions**")
                        for decision in decisions:
                            st.markdown(f"- {decision}")

                    risks = summary.get("risks", [])
                    if risks:
                        st.markdown("**Identified Risks**")
                        for risk_item in risks:
                            st.error(f"- {risk_item}")
                else:
                    st.info(summary)


def _render_history_tab() -> None:
    """Render the Master-Detail Conversation Vault & Risk Trajectory."""
    top_left, top_right = st.columns([3, 1])
    with top_left:
        st.markdown("##### Conversation Vault & Quantitative Archive")
    with top_right:
        refresh_clicked = st.button("Refresh Vault", type="primary", use_container_width=True)

    if refresh_clicked:
        try:
            with st.spinner("Syncing conversations from database..."):
                response = fetch_with_retry("GET", "/history", retries=8, delay=6)
            if response.status_code == 200:
                st.session_state["history_data"] = response.json()
                st.session_state["selected_history_idx"] = 0
                st.session_state["confirm_delete_id"] = None
            else:
                st.error("Failed to fetch history.")
        except Exception as exc:
            st.error(f"Failed to connect to backend: {exc}")

    data = st.session_state.get("history_data", [])
    if not data:
        if st.session_state.get("history_data") is not None:
            st.info("No conversations recorded yet.")
        else:
            st.caption("Click Refresh Vault to load archived conversations and risk analytics.")
        return

    high_risk_count = 0
    risk_scores = []
    timeline_data = []
    for conv in data:
        level, score, _ = _risk_meta(conv.get("risk", {}))
        if "high" in level.lower():
            high_risk_count += 1
        if isinstance(score, (int, float)):
            risk_scores.append(score)
        if "timeline" in conv:
            timeline_data.append(conv["timeline"])

    avg_risk = round(sum(risk_scores) / len(risk_scores), 1) if risk_scores else 0.0
    st.markdown(
        f"""
        <div class="fs-kpi-row">
            <div class="fs-kpi-card">
                <div class="fs-kpi-label">Archived Sessions</div>
                <div class="fs-kpi-val">{len(data)}</div>
            </div>
            <div class="fs-kpi-card">
                <div class="fs-kpi-label">High-Risk Alerts</div>
                <div class="fs-kpi-val fs-badge-high">{high_risk_count}</div>
            </div>
            <div class="fs-kpi-card">
                <div class="fs-kpi-label">Mean Risk Score</div>
                <div class="fs-kpi-val" style="color:#E2B979;">{avg_risk}</div>
            </div>
            <div class="fs-kpi-card">
                <div class="fs-kpi-label">Timeline Points</div>
                <div class="fs-kpi-val">{len(timeline_data)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "selected_history_idx" not in st.session_state:
        st.session_state["selected_history_idx"] = 0
    if st.session_state["selected_history_idx"] >= len(data):
        st.session_state["selected_history_idx"] = 0

    master_col, detail_col = st.columns([1.05, 1.95], gap="medium")

    with master_col:
        with st.container(border=True):
            search_q = (
                st.text_input(
                    "Filter conversations",
                    placeholder="Search topic, transcript, or language...",
                    label_visibility="collapsed",
                )
                .strip()
                .lower()
            )

            for idx, conv in enumerate(data):
                summary = conv.get("summary", {})
                topic = (
                    summary.get("topic", "Financial Discussion")
                    if isinstance(summary, dict)
                    else "Financial Discussion"
                )
                transcript_preview = (
                    conv.get("translated_transcript") or conv.get("transcript") or ""
                ).strip()
                language = conv.get("language", "")
                timestamp = conv.get("created_at", "")

                haystack = f"{topic} {transcript_preview} {language} {timestamp}".lower()
                if search_q and search_q not in haystack:
                    continue

                risk_level, _, _ = _risk_meta(conv.get("risk", {}))
                is_selected = idx == st.session_state["selected_history_idx"]
                btn_label = f"#{idx + 1} · {topic[:30]}  [{risk_level}]"
                if st.button(
                    btn_label,
                    key=f"select_conv_{idx}_{conv.get('_id', idx)}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True,
                ):
                    st.session_state["selected_history_idx"] = idx
                    st.session_state["confirm_delete_id"] = None
                    st.rerun()
                st.caption(f"{timestamp or 'No timestamp'} · {language or 'Unknown'}")

    selected_idx = st.session_state["selected_history_idx"]
    conv = data[selected_idx]
    doc_id = conv.get("_id", "")
    risk_level, risk_score, risk_cls = _risk_meta(conv.get("risk", {}))
    emotion_val = conv.get("emotion", "Neutral")
    if isinstance(emotion_val, dict):
        emotion_val = emotion_val.get("label", "Neutral")

    with detail_col:
        with st.container(border=True):
            st.markdown(f"##### Vault Record #{selected_idx + 1}")
            st.caption(
                f"Created: {conv.get('created_at', 'N/A')}  ·  Language: {conv.get('language', 'Unknown')}"
            )

            edited_transcript = st.text_area(
                "Native Transcript",
                value=conv.get("transcript", ""),
                key=f"transcript_{doc_id}_{selected_idx}",
                height=105,
            )
            edited_translation = st.text_area(
                "English Translation",
                value=conv.get("translated_transcript", ""),
                key=f"translation_{doc_id}_{selected_idx}",
                height=105,
            )

            info_left, info_right = st.columns(2)
            with info_left:
                summary = conv.get("summary", {})
                if isinstance(summary, dict):
                    st.markdown(f"**Topic:** {summary.get('topic', 'N/A')}")
                    st.markdown(f"**Intent:** {summary.get('intent', 'N/A')}")
                st.markdown(
                    f"**Risk:** <span class='{risk_cls} fs-tabular'>{html.escape(risk_level)} ({html.escape(str(risk_score))})</span>",
                    unsafe_allow_html=True,
                )
                st.markdown(f"**Emotion:** {emotion_val}")

            with info_right:
                st.markdown("**Extracted Gold Entities**")
                st.markdown(
                    _format_entities_html(conv.get("entities", [])),
                    unsafe_allow_html=True,
                )

            st.divider()
            save_col, del_col, confirm_col = st.columns([1.2, 1, 1.5])
            with save_col:
                if st.button(
                    "Save Changes", key=f"save_{doc_id}_{selected_idx}", use_container_width=True
                ):
                    if doc_id:
                        payload = {
                            "_id": doc_id,
                            "transcript": edited_transcript,
                            "translated_transcript": edited_translation,
                        }
                        try:
                            save_resp = requests.post(f"{API}/edit_conversation", json=payload)
                            if save_resp.status_code == 200 and save_resp.json().get("success"):
                                conv["transcript"] = edited_transcript
                                conv["translated_transcript"] = edited_translation
                                st.success("Saved.")
                            else:
                                st.error("Failed to save.")
                        except Exception as exc:
                            st.error(f"Error: {exc}")

            with del_col:
                if st.button(
                    "Delete", key=f"del_{doc_id}_{selected_idx}", use_container_width=True
                ):
                    st.session_state["confirm_delete_id"] = doc_id

            with confirm_col:
                if doc_id and st.session_state.get("confirm_delete_id") == doc_id:
                    c1, c2 = st.columns(2)
                    with c1:
                        if st.button("Confirm", key=f"confirm_del_{doc_id}", type="primary"):
                            try:
                                del_resp = requests.post(
                                    f"{API}/delete_conversation", json={"_id": doc_id}
                                )
                                if del_resp.status_code == 200 and del_resp.json().get("success"):
                                    st.session_state["history_data"].pop(selected_idx)
                                    st.session_state["confirm_delete_id"] = None
                                    st.session_state["selected_history_idx"] = max(
                                        0, selected_idx - 1
                                    )
                                    st.rerun()
                                else:
                                    st.error("Failed to delete.")
                            except Exception as exc:
                                st.error(f"Error: {exc}")
                    with c2:
                        if st.button("Cancel", key=f"cancel_del_{doc_id}"):
                            st.session_state["confirm_delete_id"] = None
                            st.rerun()

    if timeline_data:
        with st.container(border=True):
            try:
                chart = create_timeline_chart(timeline_data)
                st.plotly_chart(chart, use_container_width=True)
            except Exception as exc:
                st.error(f"Could not render timeline: {exc}")


st.set_page_config(
    page_title="FinSense · Quantitative Intelligence Terminal",
    layout="wide",
    initial_sidebar_state="collapsed",
)
_inject_obsidian_biolume_css()
inject_cursor_effects()

if "result" not in st.session_state:
    st.session_state.result = None

active_mode = _render_command_header()

if active_mode == "Live Streaming":
    render_live_command_center(API)
elif active_mode == "Batch Capture":
    _render_capture_tab()
else:
    _render_history_tab()

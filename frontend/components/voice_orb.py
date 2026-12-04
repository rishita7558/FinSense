import json

import streamlit.components.v1 as components


def render_live_command_center(api_url: str, height: int = 800) -> None:
    """Render the Obsidian Biolume & Champagne Gold Voice Orb and Live HUD."""
    api_base_json = json.dumps(api_url)

    live_html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <link rel="preconnect" href="https://fonts.googleapis.com" />
      <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
      <link
        href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@600;700&display=swap"
        rel="stylesheet"
      />
      <style>
        :root {{
          --bg-obsidian: #06080D;
          --bg-glass: rgba(14, 19, 29, 0.65);
          --border-hairline: rgba(255, 255, 255, 0.07);
          --specular-top: inset 0 1px 0 rgba(255, 255, 255, 0.08);
          --text-primary: #F4F7FB;
          --text-secondary: #94A3B8;
          --text-muted: #64748B;
          --mint: #00F0B5;
          --gold: #E2B979;
          --crimson: #FF4D6D;
          --amber: #FFB703;
          --display: "Space Grotesk", sans-serif;
          --sans: "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
          --mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
        }}

        * {{
          box-sizing: border-box;
          margin: 0;
          padding: 0;
        }}

        body {{
          background: transparent;
          color: var(--text-primary);
          font-family: var(--sans);
          -webkit-font-smoothing: antialiased;
        }}

        .fs-command-center {{
          display: flex;
          flex-direction: column;
          gap: 14px;
          padding: 4px;
        }}

        /* Top split stage: Left Orb + Controls | Right Live Transcript */
        .fs-stage {{
          display: grid;
          grid-template-columns: 360px 1fr;
          gap: 16px;
          align-items: stretch;
        }}

        @media (max-width: 860px) {{
          .fs-stage {{
            grid-template-columns: 1fr;
          }}
        }}

        /* Glassmorphic Bento Panel with 250px cursor spotlight */
        .fs-panel {{
          position: relative;
          overflow: hidden;
          background: var(--bg-glass);
          backdrop-filter: blur(18px) saturate(140%);
          -webkit-backdrop-filter: blur(18px) saturate(140%);
          border: 1px solid var(--border-hairline);
          box-shadow: var(--specular-top), 0 16px 40px rgba(0, 0, 0, 0.35);
          border-radius: 14px;
          padding: 18px;
          display: flex;
          flex-direction: column;
        }}

        .fs-spotlight::before {{
          content: "";
          position: absolute;
          inset: 0;
          pointer-events: none;
          border-radius: inherit;
          background: radial-gradient(
            290px circle at var(--mouse-x, -999px) var(--mouse-y, -999px),
            rgba(0, 240, 181, 0.18),
            rgba(226, 185, 121, 0.07) 45%,
            transparent 75%
          );
          opacity: 0;
          transition: opacity 0.25s ease;
          z-index: 0;
        }}

        .fs-spotlight:hover::before {{
          opacity: 1;
        }}

        .fs-panel > * {{
          position: relative;
          z-index: 1;
        }}

        .fs-panel-header {{
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-bottom: 12px;
          padding-bottom: 10px;
          border-bottom: 1px solid var(--border-hairline);
        }}

        .fs-panel-title {{
          font-family: var(--display);
          font-size: 11px;
          font-weight: 700;
          letter-spacing: 0.09em;
          text-transform: uppercase;
          color: var(--gold);
        }}

        .fs-session-id {{
          font-family: var(--mono);
          font-size: 11px;
          color: var(--text-muted);
          font-variant-numeric: tabular-nums;
          max-width: 180px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }}

        /* Orb container */
        .fs-orb-stage {{
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          padding: 4px 0 12px 0;
        }}

        #fs-orb-canvas {{
          width: 244px;
          height: 244px;
          display: block;
        }}

        .fs-orb-telemetry {{
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 10px;
          margin-top: 6px;
        }}

        .fs-timer {{
          font-family: var(--mono);
          font-size: 14px;
          font-weight: 600;
          font-variant-numeric: tabular-nums;
          color: var(--text-primary);
          background: rgba(6, 8, 13, 0.72);
          border: 1px solid var(--border-hairline);
          border-radius: 8px;
          padding: 5px 11px;
        }}

        .fs-status-pill {{
          display: inline-flex;
          align-items: center;
          gap: 7px;
          font-family: var(--mono);
          font-size: 11px;
          font-weight: 600;
          letter-spacing: 0.06em;
          text-transform: uppercase;
          padding: 5px 11px;
          border-radius: 999px;
          border: 1px solid var(--border-hairline);
          background: rgba(14, 19, 29, 0.8);
          color: var(--text-secondary);
          transition: all 0.25s ease;
        }}

        .fs-status-dot {{
          width: 7px;
          height: 7px;
          border-radius: 50%;
          background: var(--gold);
          box-shadow: 0 0 8px rgba(226, 185, 121, 0.7);
          transition: background 0.25s ease, box-shadow 0.25s ease;
        }}

        @keyframes fsBeaconPulse {{
          0%, 100% {{ transform: scale(1); opacity: 1; }}
          50% {{ transform: scale(1.45); opacity: 0.65; }}
        }}

        .fs-status-pill[data-state="listening"] {{
          background: rgba(0, 240, 181, 0.11);
          border-color: rgba(0, 240, 181, 0.35);
          color: var(--mint);
        }}
        .fs-status-pill[data-state="listening"] .fs-status-dot {{
          background: var(--mint);
          box-shadow: 0 0 12px rgba(0, 240, 181, 0.95);
          animation: fsBeaconPulse 1.8s ease-in-out infinite;
        }}

        .fs-status-pill[data-state="processing"] {{
          background: rgba(226, 185, 121, 0.12);
          border-color: rgba(226, 185, 121, 0.38);
          color: var(--gold);
        }}
        .fs-status-pill[data-state="processing"] .fs-status-dot {{
          background: var(--gold);
          box-shadow: 0 0 12px rgba(226, 185, 121, 0.95);
          animation: fsBeaconPulse 1.1s ease-in-out infinite;
        }}

        .fs-status-pill[data-state="risk_alert"] {{
          background: rgba(255, 77, 109, 0.14);
          border-color: rgba(255, 77, 109, 0.45);
          color: var(--crimson);
        }}
        .fs-status-pill[data-state="risk_alert"] .fs-status-dot {{
          background: var(--crimson);
          box-shadow: 0 0 12px rgba(255, 77, 109, 0.95);
          animation: fsBeaconPulse 0.95s ease-in-out infinite;
        }}

        /* Controls */
        .fs-controls-stack {{
          display: flex;
          flex-direction: column;
          gap: 10px;
          margin-top: auto;
          padding-top: 12px;
          border-top: 1px solid var(--border-hairline);
        }}

        .fs-input {{
          width: 100%;
          padding: 9px 12px;
          border-radius: 9px;
          border: 1px solid var(--border-hairline);
          background: rgba(6, 8, 13, 0.78);
          color: var(--text-primary);
          font-family: var(--sans);
          font-size: 13px;
          outline: none;
          transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }}

        .fs-input:focus {{
          border-color: rgba(0, 240, 181, 0.55);
          box-shadow: 0 0 0 3px rgba(0, 240, 181, 0.1);
        }}

        .fs-input::placeholder {{
          color: var(--text-muted);
        }}

        .fs-btn-row {{
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 10px;
        }}

        .fs-btn {{
          position: relative;
          overflow: hidden;
          border: 1px solid transparent;
          border-radius: 9px;
          padding: 10px 14px;
          font-family: var(--sans);
          font-size: 13px;
          font-weight: 600;
          cursor: pointer;
          transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), filter 0.2s ease, border-color 0.2s ease;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          gap: 6px;
        }}

        /* Shimmer light-sweep on primary buttons */
        .fs-btn-primary::after {{
          content: "";
          position: absolute;
          top: 0;
          left: -120%;
          width: 75%;
          height: 100%;
          background: linear-gradient(
            110deg,
            transparent 0%,
            rgba(255, 255, 255, 0.35) 50%,
            transparent 100%
          );
          transition: left 0.65s ease;
          pointer-events: none;
        }}

        .fs-btn-primary:hover:not(:disabled)::after {{
          left: 140%;
        }}

        .fs-btn-primary {{
          background: linear-gradient(135deg, #00F0B5 0%, #00C49A 100%);
          color: #06080D;
          box-shadow: 0 4px 18px rgba(0, 240, 181, 0.22);
        }}

        .fs-btn-primary:hover:not(:disabled) {{
          filter: brightness(1.06);
        }}

        .fs-btn-secondary {{
          background: rgba(255, 255, 255, 0.04);
          border-color: rgba(226, 185, 121, 0.25);
          color: var(--gold);
        }}

        .fs-btn-secondary:hover:not(:disabled) {{
          background: rgba(255, 77, 109, 0.14);
          border-color: rgba(255, 77, 109, 0.45);
          color: var(--crimson);
        }}

        .fs-btn:disabled {{
          opacity: 0.38;
          cursor: not-allowed;
          transform: none !important;
        }}

        .fs-conn-status {{
          font-family: var(--mono);
          font-size: 11px;
          color: var(--text-muted);
          text-align: center;
          min-height: 16px;
        }}

        /* Right column: Terminal Live Transcript Stream */
        .fs-transcript-feed {{
          flex: 1;
          min-height: 360px;
          max-height: 416px;
          overflow-y: auto;
          display: flex;
          flex-direction: column;
          gap: 10px;
          padding-right: 6px;
        }}

        .fs-transcript-feed::-webkit-scrollbar {{
          width: 5px;
        }}
        .fs-transcript-feed::-webkit-scrollbar-track {{
          background: transparent;
        }}
        .fs-transcript-feed::-webkit-scrollbar-thumb {{
          background: rgba(255, 255, 255, 0.12);
          border-radius: 3px;
        }}

        .fs-empty-feed {{
          margin: auto;
          text-align: center;
          color: var(--text-muted);
          font-size: 13px;
          line-height: 1.55;
          max-width: 320px;
        }}

        @keyframes fsFadeUp {{
          from {{ opacity: 0; transform: translateY(8px); }}
          to {{ opacity: 1; transform: translateY(0); }}
        }}

        @keyframes fsPartialShimmer {{
          0% {{ background-position: -200% 0; }}
          100% {{ background-position: 200% 0; }}
        }}

        .fs-seg {{
          background: rgba(6, 8, 13, 0.55);
          border: 1px solid var(--border-hairline);
          border-radius: 10px;
          padding: 10px 13px;
          animation: fsFadeUp 0.28s ease forwards;
        }}

        .fs-seg.partial {{
          background: linear-gradient(
            90deg,
            rgba(0, 240, 181, 0.04) 0%,
            rgba(226, 185, 121, 0.07) 50%,
            rgba(0, 240, 181, 0.04) 100%
          );
          background-size: 200% 100%;
          animation: fsFadeUp 0.25s ease forwards, fsPartialShimmer 2.8s linear infinite;
          border-style: dashed;
          border-color: rgba(0, 240, 181, 0.28);
        }}

        .fs-seg-meta {{
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-bottom: 5px;
          gap: 8px;
        }}

        .fs-seg-badges {{
          display: flex;
          align-items: center;
          gap: 6px;
        }}

        .fs-speaker-badge {{
          font-family: var(--mono);
          font-size: 10px;
          font-weight: 600;
          letter-spacing: 0.06em;
          text-transform: uppercase;
          padding: 2px 7px;
          border-radius: 4px;
          background: rgba(226, 185, 121, 0.14);
          border: 1px solid rgba(226, 185, 121, 0.28);
          color: var(--gold);
        }}

        .fs-seg-type {{
          font-family: var(--mono);
          font-size: 10px;
          font-weight: 600;
          letter-spacing: 0.05em;
          text-transform: uppercase;
          color: var(--mint);
        }}

        .fs-seg.partial .fs-seg-type {{
          color: var(--amber);
        }}

        .fs-seg-time {{
          font-family: var(--mono);
          font-size: 11px;
          color: var(--text-muted);
          font-variant-numeric: tabular-nums;
        }}

        .fs-seg-text {{
          font-size: 13.5px;
          line-height: 1.55;
          color: var(--text-primary);
          word-break: break-word;
        }}

        .fs-seg-translation {{
          margin-top: 6px;
          padding-top: 6px;
          border-top: 1px solid rgba(255, 255, 255, 0.06);
          font-size: 12.5px;
          line-height: 1.5;
          color: var(--text-secondary);
          word-break: break-word;
          display: flex;
          align-items: baseline;
          gap: 7px;
        }}

        .fs-lang-tag {{
          font-family: var(--mono);
          font-size: 9.5px;
          font-weight: 600;
          letter-spacing: 0.06em;
          text-transform: uppercase;
          color: var(--mint);
          background: rgba(0, 240, 181, 0.08);
          border: 1px solid rgba(0, 240, 181, 0.22);
          border-radius: 4px;
          padding: 1px 5px;
          flex-shrink: 0;
        }}

        .fs-seg.partial .fs-seg-text {{
          color: var(--text-secondary);
          font-style: italic;
        }}

        /* Bottom Live Financial Intelligence HUD */
        .fs-intel-strip {{
          display: flex;
          flex-direction: column;
          gap: 12px;
        }}

        .fs-intel-grid {{
          display: grid;
          grid-template-columns: repeat(5, minmax(0, 1fr));
          gap: 10px;
        }}

        @media (max-width: 860px) {{
          .fs-intel-grid {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
          }}
        }}

        .fs-metric-card {{
          position: relative;
          overflow: hidden;
          background: rgba(6, 8, 13, 0.55);
          border: 1px solid var(--border-hairline);
          box-shadow: var(--specular-top);
          border-radius: 10px;
          padding: 11px 12px;
          min-width: 0;
          transition: transform 0.2s ease, border-color 0.2s ease;
          transform-style: preserve-3d;
        }}

        .fs-metric-card:hover {{
          border-color: rgba(226, 185, 121, 0.25);
        }}

        .fs-metric-label {{
          font-family: var(--mono);
          font-size: 10px;
          font-weight: 600;
          letter-spacing: 0.07em;
          text-transform: uppercase;
          color: var(--text-muted);
          margin-bottom: 4px;
        }}

        .fs-metric-value {{
          font-family: var(--display);
          font-size: 14px;
          font-weight: 600;
          letter-spacing: -0.02em;
          color: var(--text-primary);
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
          font-variant-numeric: tabular-nums;
        }}

        .fs-metric-value.mono {{
          font-family: var(--mono);
        }}

        .fs-progress-track {{
          margin-top: 7px;
          width: 100%;
          height: 3px;
          border-radius: 999px;
          background: rgba(255, 255, 255, 0.07);
          overflow: hidden;
        }}

        .fs-progress-bar {{
          height: 100%;
          width: 0%;
          border-radius: 999px;
          background: var(--mint);
          transition: width 0.45s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.3s ease;
        }}

        .fs-risk-low {{ color: var(--mint); }}
        .fs-risk-mod {{ color: var(--amber); }}
        .fs-risk-high {{ color: var(--crimson); }}

        .fs-entities-row {{
          display: flex;
          align-items: center;
          flex-wrap: wrap;
          gap: 8px;
          padding-top: 10px;
          border-top: 1px solid var(--border-hairline);
        }}

        .fs-entities-label {{
          font-family: var(--mono);
          font-size: 10px;
          font-weight: 600;
          letter-spacing: 0.08em;
          text-transform: uppercase;
          color: var(--gold);
          margin-right: 4px;
        }}

        .fs-entity-pill {{
          display: inline-flex;
          align-items: center;
          gap: 6px;
          font-size: 11.5px;
          font-weight: 500;
          padding: 4px 10px;
          border-radius: 999px;
          background: rgba(226, 185, 121, 0.09);
          border: 1px solid rgba(226, 185, 121, 0.32);
          color: #F7E5C4;
          font-variant-numeric: tabular-nums;
          animation: fsFadeUp 0.25s ease forwards;
        }}

        .fs-entity-amt {{
          font-family: var(--mono);
          font-size: 11px;
          color: var(--mint);
        }}

        .fs-entity-empty {{
          font-size: 12px;
          color: var(--text-muted);
        }}
      </style>
    </head>
    <body>
      <div class="fs-command-center">
        <div class="fs-stage">
          <!-- Left Column: Voice Orb + Controls -->
          <div class="fs-panel fs-spotlight">
            <div class="fs-panel-header">
              <span class="fs-panel-title">Biolume Acoustic Core</span>
              <span class="fs-session-id" id="fs-session">NO ACTIVE SESSION</span>
            </div>

            <div class="fs-orb-stage">
              <canvas id="fs-orb-canvas" width="488" height="488"></canvas>
              <div class="fs-orb-telemetry">
                <div class="fs-timer" id="fs-duration">00:00</div>
                <div class="fs-status-pill" id="fs-orb-pill" data-state="idle">
                  <span class="fs-status-dot"></span>
                  <span id="fs-orb-state-text">IDLE</span>
                </div>
              </div>
            </div>

            <div class="fs-controls-stack">
              <select id="fs-language" class="fs-input">
                <option value="">Language: Auto-Detect</option>
                <option value="hi">Hindi (hi) / Hinglish</option>
                <option value="te">Telugu (te) / Tinglish</option>
                <option value="ta">Tamil (ta)</option>
                <option value="kn">Kannada (kn)</option>
                <option value="ml">Malayalam (ml)</option>
                <option value="mr">Marathi (mr)</option>
                <option value="bn">Bengali (bn)</option>
                <option value="gu">Gujarati (gu)</option>
                <option value="en">English (en)</option>
              </select>
              <div class="fs-btn-row">
                <button class="fs-btn fs-btn-primary" id="fs-start">Start Session</button>
                <button class="fs-btn fs-btn-secondary" id="fs-stop" disabled>Finalize &amp; Save</button>
              </div>
              <div class="fs-conn-status" id="fs-status">Ready for live microphone capture.</div>
            </div>
          </div>

          <!-- Right Column: Terminal Live Transcript Stream -->
          <div class="fs-panel fs-spotlight">
            <div class="fs-panel-header">
              <span class="fs-panel-title">Terminal Transcript Stream</span>
              <span class="fs-session-id" id="fs-segment-count">0 segments</span>
            </div>
            <div class="fs-transcript-feed" id="fs-transcript-feed">
              <div class="fs-empty-feed">
                Initialize a live session to stream microphone audio. Partial hypotheses shimmer in real time before locking into final timestamped segments.
              </div>
            </div>
          </div>
        </div>

        <!-- Live Financial Intelligence HUD -->
        <div class="fs-panel fs-spotlight fs-intel-strip">
          <div class="fs-intel-grid">
            <div class="fs-metric-card fs-spotlight fs-tilt">
              <div class="fs-metric-label">Topic</div>
              <div class="fs-metric-value" id="fs-topic">-</div>
            </div>
            <div class="fs-metric-card fs-spotlight fs-tilt">
              <div class="fs-metric-label">Detected Intent</div>
              <div class="fs-metric-value" id="fs-intent">-</div>
            </div>
            <div class="fs-metric-card fs-spotlight fs-tilt">
              <div class="fs-metric-label">Sentiment</div>
              <div class="fs-metric-value" id="fs-sentiment">-</div>
            </div>
            <div class="fs-metric-card fs-spotlight fs-tilt">
              <div class="fs-metric-label">Risk Telemetry</div>
              <div class="fs-metric-value mono" id="fs-risk">-</div>
              <div class="fs-progress-track"><div class="fs-progress-bar" id="fs-risk-bar"></div></div>
            </div>
            <div class="fs-metric-card fs-spotlight fs-tilt">
              <div class="fs-metric-label">Confidence</div>
              <div class="fs-metric-value mono" id="fs-confidence">0%</div>
              <div class="fs-progress-track"><div class="fs-progress-bar" id="fs-conf-bar"></div></div>
            </div>
          </div>
          <div class="fs-entities-row" id="fs-entities-row">
            <span class="fs-entities-label">Gold Entities</span>
            <span class="fs-entity-empty">No financial entities detected yet</span>
          </div>
        </div>
      </div>

      <script>
        (function() {{
          // Local iframe cursor spotlight, 3D tilt, and magnetic button handlers
          const isTouch = window.matchMedia("(pointer: coarse)").matches;
          const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
          if (!isTouch && !reducedMotion) {{
            document.querySelectorAll(".fs-spotlight").forEach((elNode) => {{
              elNode.addEventListener("mousemove", (e) => {{
                const rect = elNode.getBoundingClientRect();
                elNode.style.setProperty("--mouse-x", `${{e.clientX - rect.left}}px`);
                elNode.style.setProperty("--mouse-y", `${{e.clientY - rect.top}}px`);
              }});
            }});
            document.querySelectorAll(".fs-tilt").forEach((card) => {{
              card.addEventListener("mousemove", (e) => {{
                const rect = card.getBoundingClientRect();
                const px = (e.clientX - rect.left) / rect.width;
                const py = (e.clientY - rect.top) / rect.height;
                const rotY = (px - 0.5) * 6;
                const rotX = (0.5 - py) * 6;
                card.style.transform =
                  `perspective(800px) rotateX(${{rotX.toFixed(2)}}deg) rotateY(${{rotY.toFixed(2)}}deg)`;
              }});
              card.addEventListener("mouseleave", () => {{
                card.style.transform = "perspective(800px) rotateX(0deg) rotateY(0deg)";
              }});
            }});
            document.querySelectorAll(".fs-btn").forEach((btn) => {{
              btn.addEventListener("mousemove", (e) => {{
                if (btn.disabled) return;
                const rect = btn.getBoundingClientRect();
                const dx = (e.clientX - (rect.left + rect.width / 2)) * 0.14;
                const dy = (e.clientY - (rect.top + rect.height / 2)) * 0.2;
                btn.style.transform = `translate3d(${{dx.toFixed(1)}}px, ${{dy.toFixed(1)}}px, 0)`;
              }});
              btn.addEventListener("mouseleave", () => {{
                btn.style.transform = "translate3d(0px, 0px, 0)";
              }});
            }});
          }}

          const configuredApiBase = {api_base_json};
          let pageOrigin = window.location.origin;
          if (!pageOrigin || pageOrigin === "null" || pageOrigin === "about://srcdoc") {{
            try {{
              pageOrigin = window.parent.location.origin;
            }} catch (e) {{
              pageOrigin = "http://localhost:8501";
            }}
          }}
          const pageMappedBackend = pageOrigin.includes("8501")
            ? pageOrigin.replace("8501", "8000")
            : pageOrigin;
          const apiBase = configuredApiBase || pageMappedBackend;

          let sessionId = null;
          let ws = null;
          let recorder = null;
          let stream = null;
          let audioCtx = null;
          let analyser = null;
          let freqData = null;
          let chunkIndex = 0;
          let startTime = null;
          let timerInterval = null;
          let audioChunks = [];
          let isSessionActive = false;
          let isProcessingChunk = false;
          let hasRiskAlert = false;

          const el = (id) => document.getElementById(id);
          const setStatus = (text) => {{ el("fs-status").textContent = text; }};
          const setValue = (id, text) => {{ el(id).textContent = text; }};

          // --- Voice Orb Canvas Engine (Biolume Mint #00F0B5 & Champagne Gold #E2B979) ---
          const canvas = el("fs-orb-canvas");
          const ctx = canvas.getContext("2d");
          const dpr = Math.min(window.devicePixelRatio || 1, 2);
          canvas.width = 244 * dpr;
          canvas.height = 244 * dpr;
          ctx.scale(dpr, dpr);

          const STATE_THEMES = {{
            idle: {{
              label: "IDLE",
              c1: [0, 240, 181],     // Biolume Mint
              c2: [226, 185, 121],   // Champagne Gold
              c3: [100, 116, 139],   // Slate
              baseAmp: 2.6,
              speed: 0.85,
              glow: 0.24,
            }},
            listening: {{
              label: "LISTENING",
              c1: [0, 240, 181],     // Electric Biolume Mint
              c2: [226, 185, 121],   // Champagne Gold
              c3: [52, 245, 200],    // Bright Mint Highlight
              baseAmp: 5.5,
              speed: 1.85,
              glow: 0.58,
            }},
            processing: {{
              label: "TRANSCRIBING",
              c1: [226, 185, 121],   // Champagne Gold
              c2: [0, 240, 181],     // Biolume Mint
              c3: [247, 229, 196],   // Soft Gold Specular
              baseAmp: 7.0,
              speed: 2.75,
              glow: 0.66,
            }},
            risk_alert: {{
              label: "RISK ALERT",
              c1: [255, 77, 109],    // Neon Crimson #FF4D6D
              c2: [255, 183, 3],     // Solar Amber #FFB703
              c3: [226, 185, 121],   // Champagne Gold
              baseAmp: 9.0,
              speed: 2.5,
              glow: 0.74,
            }},
          }};

          let targetState = "idle";
          let currentTheme = {{
            c1: [...STATE_THEMES.idle.c1],
            c2: [...STATE_THEMES.idle.c2],
            c3: [...STATE_THEMES.idle.c3],
            baseAmp: STATE_THEMES.idle.baseAmp,
            speed: STATE_THEMES.idle.speed,
            glow: STATE_THEMES.idle.glow,
          }};
          let smoothedVol = 0;
          let smoothedLow = 0;
          let smoothedMid = 0;
          let smoothedHigh = 0;
          let phase = 0;

          function updateOrbStatePill() {{
            let next = "idle";
            if (isSessionActive) {{
              if (hasRiskAlert) next = "risk_alert";
              else if (isProcessingChunk) next = "processing";
              else next = "listening";
            }}
            targetState = next;
            const pill = el("fs-orb-pill");
            pill.setAttribute("data-state", next);
            el("fs-orb-state-text").textContent = STATE_THEMES[next].label;
          }}

          function lerp(a, b, t) {{ return a + (b - a) * t; }}

          function lerpRgb(curr, tgt, t) {{
            curr[0] = lerp(curr[0], tgt[0], t);
            curr[1] = lerp(curr[1], tgt[1], t);
            curr[2] = lerp(curr[2], tgt[2], t);
          }}

          function rgbStr(rgb, alpha) {{
            return `rgba(${{Math.round(rgb[0])}}, ${{Math.round(rgb[1])}}, ${{Math.round(rgb[2])}}, ${{alpha}})`;
          }}

          function sampleAudioBands() {{
            if (!analyser || !freqData || !isSessionActive) {{
              smoothedVol = lerp(smoothedVol, 0, 0.08);
              smoothedLow = lerp(smoothedLow, 0, 0.08);
              smoothedMid = lerp(smoothedMid, 0, 0.08);
              smoothedHigh = lerp(smoothedHigh, 0, 0.08);
              return;
            }}
            analyser.getByteFrequencyData(freqData);
            const len = freqData.length;
            let low = 0, mid = 0, high = 0;
            const lowEnd = Math.floor(len * 0.15);
            const midEnd = Math.floor(len * 0.5);
            for (let i = 0; i < len; i++) {{
              const v = freqData[i] / 255;
              if (i < lowEnd) low += v;
              else if (i < midEnd) mid += v;
              else high += v;
            }}
            low /= Math.max(1, lowEnd);
            mid /= Math.max(1, midEnd - lowEnd);
            high /= Math.max(1, len - midEnd);
            const vol = low * 0.45 + mid * 0.4 + high * 0.15;

            smoothedVol = lerp(smoothedVol, vol, 0.24);
            smoothedLow = lerp(smoothedLow, low, 0.24);
            smoothedMid = lerp(smoothedMid, mid, 0.24);
            smoothedHigh = lerp(smoothedHigh, high, 0.24);
          }}

          function drawOrganicRing(cx, cy, baseR, amp, freqMult, phaseOffset, strokeStyle, fillStyle, lineWidth) {{
            const points = 96;
            ctx.beginPath();
            for (let i = 0; i <= points; i++) {{
              const angle = (i / points) * Math.PI * 2;
              const n1 = Math.sin(angle * 3 + phase * freqMult + phaseOffset);
              const n2 = Math.cos(angle * 5 - phase * (freqMult * 0.7) + phaseOffset * 1.4);
              const n3 = Math.sin(angle * 2 + phase * 0.5);
              const r = baseR + (n1 * 0.5 + n2 * 0.32 + n3 * 0.18) * amp;
              const x = cx + Math.cos(angle) * r;
              const y = cy + Math.sin(angle) * r;
              if (i === 0) ctx.moveTo(x, y);
              else ctx.lineTo(x, y);
            }}
            ctx.closePath();
            if (fillStyle) {{
              ctx.fillStyle = fillStyle;
              ctx.fill();
            }}
            if (strokeStyle) {{
              ctx.strokeStyle = strokeStyle;
              ctx.lineWidth = lineWidth || 1.5;
              ctx.stroke();
            }}
          }}

          function renderOrb() {{
            const theme = STATE_THEMES[targetState];
            lerpRgb(currentTheme.c1, theme.c1, 0.06);
            lerpRgb(currentTheme.c2, theme.c2, 0.06);
            lerpRgb(currentTheme.c3, theme.c3, 0.06);
            currentTheme.baseAmp = lerp(currentTheme.baseAmp, theme.baseAmp, 0.06);
            currentTheme.speed = lerp(currentTheme.speed, theme.speed, 0.06);
            currentTheme.glow = lerp(currentTheme.glow, theme.glow, 0.06);

            sampleAudioBands();
            phase += 0.018 * currentTheme.speed + smoothedVol * 0.06;

            const w = 244, h = 244;
            const cx = w / 2, cy = h / 2;
            ctx.clearRect(0, 0, w, h);

            const breathe = Math.sin(phase * 0.7) * 2.4;
            const dynamicRadius = 56 + breathe + smoothedVol * 22;
            const dynamicGlow = Math.min(1, currentTheme.glow + smoothedVol * 0.55);

            // 1. Ambient Mint & Gold outer aura
            const auraGrad = ctx.createRadialGradient(cx, cy, dynamicRadius * 0.35, cx, cy, 116);
            auraGrad.addColorStop(0, rgbStr(currentTheme.c1, dynamicGlow * 0.44));
            auraGrad.addColorStop(0.55, rgbStr(currentTheme.c2, dynamicGlow * 0.18));
            auraGrad.addColorStop(1, "rgba(6, 8, 13, 0)");
            ctx.fillStyle = auraGrad;
            ctx.beginPath();
            ctx.arc(cx, cy, 116, 0, Math.PI * 2);
            ctx.fill();

            // 2. Layered organic frequency-reactive wave rings
            const ampBase = currentTheme.baseAmp;
            drawOrganicRing(
              cx, cy,
              dynamicRadius + 17 + smoothedHigh * 14,
              ampBase + smoothedHigh * 16,
              1.1, 0.0,
              rgbStr(currentTheme.c2, 0.34 + smoothedHigh * 0.3),
              null, 1.2
            );
            drawOrganicRing(
              cx, cy,
              dynamicRadius + 9 + smoothedMid * 12,
              ampBase + smoothedMid * 18,
              1.4, 2.1,
              rgbStr(currentTheme.c1, 0.46 + smoothedMid * 0.35),
              rgbStr(currentTheme.c1, 0.05), 1.5
            );
            drawOrganicRing(
              cx, cy,
              dynamicRadius + 3 + smoothedLow * 10,
              ampBase * 0.85 + smoothedLow * 14,
              1.0, 4.2,
              rgbStr(currentTheme.c2, 0.62 + smoothedLow * 0.3),
              rgbStr(currentTheme.c1, 0.09), 1.8
            );

            // 3. 3D-style core sphere with specular highlight
            ctx.save();
            drawOrganicRing(cx, cy, dynamicRadius - 2, ampBase * 0.35 + smoothedVol * 6, 0.9, 1.0, null, null, 0);
            ctx.clip();

            const sphereGrad = ctx.createRadialGradient(
              cx - dynamicRadius * 0.3,
              cy - dynamicRadius * 0.32,
              dynamicRadius * 0.08,
              cx,
              cy,
              dynamicRadius * 1.15
            );
            sphereGrad.addColorStop(0, "rgba(255, 255, 255, 0.88)");
            sphereGrad.addColorStop(0.24, rgbStr(currentTheme.c3, 0.9));
            sphereGrad.addColorStop(0.62, rgbStr(currentTheme.c1, 0.88));
            sphereGrad.addColorStop(1, "rgba(6, 8, 13, 0.94)");
            ctx.fillStyle = sphereGrad;
            ctx.fillRect(0, 0, w, h);

            const specGrad = ctx.createRadialGradient(
              cx - dynamicRadius * 0.35,
              cy - dynamicRadius * 0.35,
              1,
              cx - dynamicRadius * 0.25,
              cy - dynamicRadius * 0.25,
              dynamicRadius * 0.55
            );
            specGrad.addColorStop(0, "rgba(255, 255, 255, 0.58)");
            specGrad.addColorStop(1, "rgba(255, 255, 255, 0)");
            ctx.fillStyle = specGrad;
            ctx.fillRect(0, 0, w, h);
            ctx.restore();

            // 4. Rotating luminous telemetry ring during processing/transcribing
            if (targetState === "processing" || isProcessingChunk) {{
              ctx.save();
              ctx.translate(cx, cy);
              ctx.rotate(phase * 1.85);
              ctx.strokeStyle = rgbStr(currentTheme.c2, 0.85);
              ctx.lineWidth = 2;
              ctx.setLineDash([18, 14, 6, 14]);
              ctx.beginPath();
              ctx.arc(0, 0, dynamicRadius + 24, 0, Math.PI * 2);
              ctx.stroke();
              ctx.restore();
            }}

            requestAnimationFrame(renderOrb);
          }}
          requestAnimationFrame(renderOrb);

          // --- Transcript & Intelligence UI Helpers ---
          function formatDuration(ms) {{
            const totalSec = Math.max(0, Math.floor(ms / 1000));
            const mins = String(Math.floor(totalSec / 60)).padStart(2, "0");
            const secs = String(totalSec % 60).padStart(2, "0");
            return `${{mins}}:${{secs}}`;
          }}

          function formatSegTime(seg) {{
            if (seg.created_at) {{
              const d = new Date(seg.created_at);
              if (!isNaN(d.getTime())) {{
                return d.toLocaleTimeString([], {{ hour12: false, hour: "2-digit", minute: "2-digit", second: "2-digit" }});
              }}
            }}
            if (typeof seg.start_ms === "number") return formatDuration(seg.start_ms);
            return "--:--";
          }}

          function escapeHtml(str) {{
            return String(str)
              .replace(/&/g, "&amp;")
              .replace(/</g, "&lt;")
              .replace(/>/g, "&gt;")
              .replace(/"/g, "&quot;");
          }}

          function renderTranscriptFeed(state) {{
            const feed = el("fs-transcript-feed");
            const segments = Array.isArray(state.transcript_segments) ? state.transcript_segments : [];
            setValue("fs-segment-count", `${{segments.length}} segment${{segments.length === 1 ? "" : "s"}}`);

            if (segments.length === 0 && !state.final_transcript && !state.latest_partial_text) {{
              feed.innerHTML = `<div class="fs-empty-feed">Listening... Speak into your microphone to stream financial dialogue.</div>`;
              return;
            }}

            let html = "";
            if (segments.length > 0) {{
              for (const seg of segments) {{
                const isFinal = Boolean(seg.is_final);
                const speaker = seg.speaker || "MIC";
                const timeStr = formatSegTime(seg);
                const englishText = (seg.text || "").trim();
                const nativeText = (seg.native_text || englishText).trim();
                if (!nativeText && !englishText) continue;
                const hasTranslation = englishText && nativeText && englishText !== nativeText;
                html += `
                  <div class="fs-seg ${{isFinal ? "final" : "partial"}}">
                    <div class="fs-seg-meta">
                      <div class="fs-seg-badges">
                        <span class="fs-speaker-badge">${{escapeHtml(speaker)}}</span>
                        <span class="fs-seg-type">${{isFinal ? "FINAL" : "PARTIAL"}}</span>
                      </div>
                      <span class="fs-seg-time">${{escapeHtml(timeStr)}}</span>
                    </div>
                    <div class="fs-seg-text">${{
                      hasTranslation
                        ? `<span class="fs-lang-tag" style="margin-right:6px;color:var(--gold);border-color:rgba(226,185,121,0.3);background:rgba(226,185,121,0.08);">NATIVE</span>`
                        : ""
                    }}${{escapeHtml(nativeText || englishText)}}</div>
                    ${{
                      hasTranslation
                        ? `<div class="fs-seg-translation"><span class="fs-lang-tag">EN</span><span>${{escapeHtml(englishText)}}</span></div>`
                        : ""
                    }}
                  </div>
                `;
              }}
            }} else {{
              const finalNative = (state.native_transcript || state.final_transcript || "").trim();
              const finalEn = (state.final_transcript || "").trim();
              if (finalNative || finalEn) {{
                const hasTranslation = finalEn && finalNative && finalEn !== finalNative;
                html += `
                  <div class="fs-seg final">
                    <div class="fs-seg-meta">
                      <div class="fs-seg-badges">
                        <span class="fs-speaker-badge">MIC</span>
                        <span class="fs-seg-type">FINAL</span>
                      </div>
                    </div>
                    <div class="fs-seg-text">${{
                      hasTranslation
                        ? `<span class="fs-lang-tag" style="margin-right:6px;color:var(--gold);border-color:rgba(226,185,121,0.3);background:rgba(226,185,121,0.08);">NATIVE</span>`
                        : ""
                    }}${{escapeHtml(finalNative || finalEn)}}</div>
                    ${{
                      hasTranslation
                        ? `<div class="fs-seg-translation"><span class="fs-lang-tag">EN</span><span>${{escapeHtml(finalEn)}}</span></div>`
                        : ""
                    }}
                  </div>
                `;
              }}
              if (state.latest_partial_text && state.latest_partial_text !== state.final_transcript) {{
                html += `
                  <div class="fs-seg partial">
                    <div class="fs-seg-meta">
                      <div class="fs-seg-badges">
                        <span class="fs-speaker-badge">MIC</span>
                        <span class="fs-seg-type">PARTIAL</span>
                      </div>
                    </div>
                    <div class="fs-seg-text">${{escapeHtml(state.latest_partial_text)}}</div>
                  </div>
                `;
              }}
            }}

            feed.innerHTML = html || `<div class="fs-empty-feed">Awaiting speech segments...</div>`;
            feed.scrollTop = feed.scrollHeight;
          }}

          function renderEntities(entitiesObj) {{
            const row = el("fs-entities-row");
            const values = entitiesObj ? Object.values(entitiesObj) : [];
            let html = `<span class="fs-entities-label">Gold Entities</span>`;
            if (!values.length) {{
              html += `<span class="fs-entity-empty">No financial entities detected yet</span>`;
              row.innerHTML = html;
              return;
            }}
            for (const item of values) {{
              const name = String(typeof item === "object" ? (item.entity || item.name || "Entity") : item).trim();
              const amt = String(typeof item === "object" && item.amount ? item.amount : "").trim();
              const isDup = amt && amt.toLowerCase() === name.toLowerCase();
              html += isDup
                ? `<span class="fs-entity-pill"><span class="fs-entity-amt">${{escapeHtml(amt)}}</span></span>`
                : `
                <span class="fs-entity-pill">
                  <span>${{escapeHtml(name)}}</span>
                  ${{amt ? `<span class="fs-entity-amt">${{escapeHtml(amt)}}</span>` : ""}}
                </span>
              `;
            }}
            row.innerHTML = html;
          }}

          function updateFromState(state) {{
            if (!state) return;
            setValue("fs-session", state.session_id || sessionId || "ACTIVE");
            setValue("fs-topic", state.current_topic || "-");
            setValue("fs-intent", state.current_intent || "-");

            const riskScore = Math.max(0, Math.min(100, Number(state.risk_score || 0)));
            const riskEl = el("fs-risk");
            const riskBar = el("fs-risk-bar");
            const riskLabel = riskScore >= 50 ? "High" : riskScore >= 20 ? "Moderate" : "Low";
            riskEl.textContent = `${{riskLabel}} (${{riskScore}})`;
            riskEl.className = "fs-metric-value mono " + (
              riskScore >= 50 ? "fs-risk-high" : riskScore >= 20 ? "fs-risk-mod" : "fs-risk-low"
            );
            riskBar.style.width = `${{riskScore}}%`;
            riskBar.style.backgroundColor =
              riskScore >= 50 ? "#FF4D6D" : riskScore >= 20 ? "#FFB703" : "#00F0B5";

            const timeline = state.sentiment_timeline || [];
            const lastSentiment = timeline.length ? timeline[timeline.length - 1] : null;
            const sentLabel = lastSentiment ? String(lastSentiment.label || "Neutral") : "-";
            const sentScore = lastSentiment && lastSentiment.score !== undefined ? ` (${{lastSentiment.score}})` : "";
            setValue("fs-sentiment", `${{sentLabel}}${{sentScore}}`);

            const confPct = Math.max(0, Math.min(100, Math.round((state.confidence_score || 0) * 100)));
            setValue("fs-confidence", `${{confPct}}%`);
            el("fs-conf-bar").style.width = `${{confPct}}%`;

            const lowerSent = sentLabel.toLowerCase();
            hasRiskAlert = riskScore >= 50 || lowerSent.includes("negative") || lowerSent.includes("fear") || lowerSent.includes("anger");
            updateOrbStatePill();

            renderTranscriptFeed(state);
            renderEntities(state.entities);
          }}

          // --- Session Lifecycle ---
          async function startSession() {{
            setStatus("Initializing live session...");
            try {{
              const startResp = await fetch(`${{apiBase}}/stream/start`, {{ method: "POST" }});
              if (startResp.ok) {{
                const payload = await startResp.json();
                sessionId = payload.session_id;
              }}
            }} catch (e) {{}}
            if (!sessionId) {{
              sessionId = window.crypto && crypto.randomUUID
                ? crypto.randomUUID()
                : `session-${{Date.now()}}-${{Math.random().toString(16).slice(2)}}`;
            }}

            startTime = Date.now();
            chunkIndex = 0;
            audioChunks = [];
            hasRiskAlert = false;
            isSessionActive = true;
            setValue("fs-session", sessionId);
            setValue("fs-duration", "00:00");
            updateOrbStatePill();

            if (timerInterval) clearInterval(timerInterval);
            timerInterval = setInterval(() => {{
              if (startTime) setValue("fs-duration", formatDuration(Date.now() - startTime));
            }}, 500);

            const wsBase = apiBase.startsWith("https://")
              ? apiBase.replace("https://", "wss://")
              : apiBase.replace("http://", "ws://");
            ws = new WebSocket(`${{wsBase}}/ws/live/${{sessionId}}`);
            ws.onmessage = (event) => {{
              try {{
                const message = JSON.parse(event.data);
                if (message.state) updateFromState(message.state);
              }} catch (error) {{
                console.error(error);
              }}
            }};
            ws.onopen = () => setStatus("WebSocket connected. Streaming microphone...");
            ws.onclose = () => {{
              if (isSessionActive) setStatus("WebSocket disconnected.");
            }};
            ws.onerror = () => setStatus("WebSocket connection error.");

            stream = await navigator.mediaDevices.getUserMedia({{ audio: true }});

            const AudioContextCls = window.AudioContext || window.webkitAudioContext;
            audioCtx = new AudioContextCls();
            if (audioCtx.state === "suspended") await audioCtx.resume();
            const source = audioCtx.createMediaStreamSource(stream);
            analyser = audioCtx.createAnalyser();
            analyser.fftSize = 256;
            analyser.smoothingTimeConstant = 0.82;
            source.connect(analyser);
            freqData = new Uint8Array(analyser.frequencyBinCount);

            const mimeOpt = MediaRecorder.isTypeSupported("audio/webm") ? {{ mimeType: "audio/webm" }} : undefined;
            recorder = mimeOpt ? new MediaRecorder(stream, mimeOpt) : new MediaRecorder(stream);

            recorder.ondataavailable = async (event) => {{
              if (!event.data || event.data.size === 0 || !sessionId) return;
              audioChunks.push(event.data);
              const blob = new Blob(audioChunks, {{ type: recorder.mimeType || "audio/webm" }});

              const form = new FormData();
              form.append("file", blob, `chunk-${{chunkIndex}}.webm`);
              form.append("sequence", "0");
              const language = el("fs-language").value.trim();
              if (language) form.append("language_hint", language);
              form.append("is_final", "true");
              chunkIndex += 1;

              isProcessingChunk = true;
              updateOrbStatePill();
              try {{
                const upload = await fetch(`${{apiBase}}/stream/audio/${{sessionId}}`, {{
                  method: "POST",
                  body: form,
                }});
                if (!upload.ok) throw new Error("Chunk upload failed");
              }} catch (error) {{
                console.error(error);
                setStatus("Chunk upload failed — check backend connection.");
              }} finally {{
                isProcessingChunk = false;
                updateOrbStatePill();
              }}
            }};

            recorder.start(3000);
            el("fs-start").disabled = true;
            el("fs-stop").disabled = false;
            setStatus("Live session active.");
          }}

          async function stopSession() {{
            isSessionActive = false;
            isProcessingChunk = false;
            if (timerInterval) {{
              clearInterval(timerInterval);
              timerInterval = null;
            }}
            if (recorder && recorder.state !== "inactive") recorder.stop();
            if (stream) stream.getTracks().forEach((track) => track.stop());
            if (audioCtx) {{
              try {{ await audioCtx.close(); }} catch (e) {{}}
              audioCtx = null;
              analyser = null;
              freqData = null;
            }}
            updateOrbStatePill();
            setStatus("Finalizing and saving session...");

            if (sessionId) {{
              try {{
                const response = await fetch(`${{apiBase}}/stream/finalize/${{sessionId}}`, {{
                  method: "POST",
                }});
                if (response.ok) {{
                  const data = await response.json();
                  if (data) updateFromState(data);
                }}
              }} catch (error) {{
                console.error(error);
              }}
            }}
            if (ws) ws.close();
            hasRiskAlert = false;
            updateOrbStatePill();
            el("fs-start").disabled = false;
            el("fs-stop").disabled = true;
            setStatus("Session finalized and saved to Conversation Vault.");
          }}

          el("fs-start").addEventListener("click", async () => {{
            try {{
              sessionId = null;
              await startSession();
            }} catch (error) {{
              console.error(error);
              isSessionActive = false;
              updateOrbStatePill();
              setStatus("Could not start session. Check microphone permissions and backend URL.");
            }}
          }});

          el("fs-stop").addEventListener("click", async () => {{
            await stopSession();
          }});
        }})();
      </script>
    </body>
    </html>
    """

    components.html(live_html, height=height, scrolling=False)

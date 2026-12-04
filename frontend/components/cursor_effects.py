import streamlit.components.v1 as components


def inject_cursor_effects() -> None:
    """Inject parent-DOM cursor spotlight, fluid aura, 3D tilt, and magnetic button controller."""
    js_html = """
    <script>
      (function() {
        const parentWin = window.parent;
        const parentDoc = parentWin.document;
        if (!parentWin || !parentDoc) return;

        // Guard against duplicate listeners across Streamlit reruns
        if (parentWin.__finsenseUIBound) {
          if (typeof parentWin.__finsenseRefreshNodes === "function") {
            parentWin.__finsenseRefreshNodes();
          }
          return;
        }

        const isTouch = parentWin.matchMedia("(pointer: coarse)").matches;
        const reducedMotion = parentWin.matchMedia("(prefers-reduced-motion: reduce)").matches;
        if (isTouch || reducedMotion) {
          parentWin.__finsenseUIBound = true;
          return;
        }

        parentWin.__finsenseUIBound = true;

        // Inject ambient cursor aura element into parent body
        let aura = parentDoc.getElementById("fs-cursor-aura");
        if (!aura) {
          aura = parentDoc.createElement("div");
          aura.id = "fs-cursor-aura";
          aura.style.cssText = [
            "position: fixed",
            "top: 0",
            "left: 0",
            "width: 480px",
            "height: 480px",
            "border-radius: 50%",
            "pointer-events: none",
            "z-index: 0",
            "opacity: 0",
            "transform: translate3d(-50%, -50%, 0)",
            "background: radial-gradient(circle, rgba(0,240,181,0.14) 0%, rgba(226,185,121,0.065) 40%, rgba(6,8,13,0) 72%)",
            "transition: opacity 0.35s ease",
            "will-change: transform",
          ].join(";");
          parentDoc.body.appendChild(aura);
        }

        let targetX = -999;
        let targetY = -999;
        let currX = -999;
        let currY = -999;
        let rafActive = false;

        function animateAura() {
          currX += (targetX - currX) * 0.14;
          currY += (targetY - currY) * 0.14;
          aura.style.transform = `translate3d(${currX - 240}px, ${currY - 240}px, 0)`;
          if (Math.abs(targetX - currX) > 0.25 || Math.abs(targetY - currY) > 0.25) {
            parentWin.requestAnimationFrame(animateAura);
          } else {
            rafActive = false;
          }
        }

        const CARD_SELECTOR = [
          ".fs-kpi-card",
          ".fs-bento-card",
          ".fs-header",
          '[data-testid="stVerticalBlockBorderWrapper"]',
        ].join(",");

        const TILT_SELECTOR = ".fs-kpi-card, .fs-tilt-card";
        const MAGNET_SELECTOR = '.stButton > button[kind="primary"], .fs-magnetic-btn';

        function bindCardsAndButtons() {
          const cards = parentDoc.querySelectorAll(CARD_SELECTOR);
          cards.forEach((card) => {
            if (card.dataset.fsBound === "1") return;
            card.dataset.fsBound = "1";
            card.addEventListener("mousemove", (e) => {
              const rect = card.getBoundingClientRect();
              const x = e.clientX - rect.left;
              const y = e.clientY - rect.top;
              card.style.setProperty("--mouse-x", `${x}px`);
              card.style.setProperty("--mouse-y", `${y}px`);
            });
          });

          const tiltCards = parentDoc.querySelectorAll(TILT_SELECTOR);
          tiltCards.forEach((card) => {
            if (card.dataset.fsTiltBound === "1") return;
            card.dataset.fsTiltBound = "1";
            card.addEventListener("mousemove", (e) => {
              const rect = card.getBoundingClientRect();
              const px = (e.clientX - rect.left) / rect.width;
              const py = (e.clientY - rect.top) / rect.height;
              const rotY = (px - 0.5) * 6;   // capped at +/- 3deg
              const rotX = (0.5 - py) * 6;   // capped at +/- 3deg
              card.style.transform =
                `perspective(900px) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) translateZ(0)`;
            });
            card.addEventListener("mouseleave", () => {
              card.style.transform = "perspective(900px) rotateX(0deg) rotateY(0deg) translateZ(0)";
            });
          });

          const buttons = parentDoc.querySelectorAll(MAGNET_SELECTOR);
          buttons.forEach((btn) => {
            if (btn.dataset.fsMagBound === "1") return;
            btn.dataset.fsMagBound = "1";
            btn.addEventListener("mousemove", (e) => {
              const rect = btn.getBoundingClientRect();
              const dx = (e.clientX - (rect.left + rect.width / 2)) * 0.16;
              const dy = (e.clientY - (rect.top + rect.height / 2)) * 0.22;
              btn.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`;
            });
            btn.addEventListener("mouseleave", () => {
              btn.style.transform = "translate3d(0px, 0px, 0)";
            });
          });
        }

        parentWin.__finsenseRefreshNodes = bindCardsAndButtons;

        parentDoc.addEventListener("mousemove", (e) => {
          targetX = e.clientX;
          targetY = e.clientY;
          if (currX < 0) {
            currX = targetX;
            currY = targetY;
          }
          aura.style.opacity = "1";
          if (!rafActive) {
            rafActive = true;
            parentWin.requestAnimationFrame(animateAura);
          }
        });

        parentDoc.addEventListener("mouseleave", () => {
          aura.style.opacity = "0";
        });

        bindCardsAndButtons();

        // Re-bind seamlessly whenever Streamlit re-renders DOM nodes
        const observer = new parentWin.MutationObserver(() => {
          bindCardsAndButtons();
        });
        observer.observe(parentDoc.body, { childList: true, subtree: true });
      })();
    </script>
    """
    components.html(js_html, height=0, width=0)

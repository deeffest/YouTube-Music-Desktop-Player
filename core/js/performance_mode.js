(function () {
    if (!location.href.startsWith("https://music.youtube.com/")) return;

    const style = document.createElement("style");
    style.textContent = `
        * {
            scroll-behavior: auto !important;
            will-change: auto !important;
            backdrop-filter: none !important;
            -webkit-backdrop-filter: none !important;
        }
        ytmusic-responsive-list-item-renderer,
        ytmusic-two-row-item-renderer,
        ytmusic-player-queue-item {
            content-visibility: auto;
            contain-intrinsic-size: auto 56px;
        }
    `;
    (document.head || document.documentElement).appendChild(style);

    if (typeof document.getAnimations !== "function") {
        style.textContent += `* { animation-duration: 0s !important; transition-duration: 0s !important; }`;
        return;
    }

    let raf = 0;
    const run = () => {
        raf = 0;
        let busy = false;
        for (const a of document.getAnimations()) {
            if (a.playState === "finished") continue;
            try {
                a.finish();
                busy = true;
            } catch (_) {}
        }
        if (busy) raf = requestAnimationFrame(run);
    };
    const wake = () => {
        if (!raf) raf = requestAnimationFrame(run);
    };

    for (const t of [
        "pointerdown",
        "keydown",
        "wheel",
        "transitionrun",
        "animationstart",
    ])
        addEventListener(t, wake, { capture: true, passive: true });
    new MutationObserver(wake).observe(document, {
        subtree: true,
        childList: true,
        attributes: true,
    });
})();

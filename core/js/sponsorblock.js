(function () {
    if (!location.href.startsWith("https://music.youtube.com/")) return;

    const API = "https://sponsor.ajay.app/api/skipSegments/";
    const COLORS = {
        sponsor: "#00d400",
        selfpromo: "#ffff00",
        exclusive_access: "#008a5c",
        interaction: "#cc00ff",
        outro: "#0202ed",
        music_offtopic: "#ff9900",
    };
    const EVENTS = ["loadedmetadata", "durationchange", "play", "seeked"];

    let video = null;
    let currentId = null;
    let segments = [];
    let timer = null;

    const isAdPlaying = () =>
        !!document.querySelector(".ad-showing, .ad-interrupting, .ytp-ad-text");

    const fetchSegments = async (id) => {
        const hash = await crypto.subtle.digest(
            "SHA-256",
            new TextEncoder().encode(id),
        );
        const prefix = [...new Uint8Array(hash)]
            .slice(0, 2)
            .map((b) => b.toString(16).padStart(2, "0"))
            .join("");
        const params = new URLSearchParams({
            categories: JSON.stringify(Object.keys(COLORS)),
            actionTypes: JSON.stringify(["skip"]),
        });

        const res = await fetch(`${API}${prefix}?${params}`);
        if (!res.ok) return [];
        const data = await res.json();
        return (data.find((v) => v.videoID === id)?.segments ?? [])
            .map((s) => [...s.segment, s.category])
            .sort((a, b) => a[0] - b[0]);
    };

    const getBar = () => {
        const bar = document.querySelector(
            "ytmusic-player-bar #progress-bar #progressContainer",
        );
        if (bar) return bar;

        const input = document.querySelector(".ytMusicMiniPlayerProgressBar");
        if (!input) return null;

        let overlay = input.parentElement.querySelector(".sb-overlay");
        if (overlay) return overlay;

        overlay = document.createElement("div");
        overlay.className = "sb-overlay";
        Object.assign(overlay.style, {
            position: "absolute",
            pointerEvents: "none",
            zIndex: "1",
        });
        input.after(overlay);

        new ResizeObserver(() =>
            Object.assign(overlay.style, {
                left: `${input.offsetLeft}px`,
                top: `${input.offsetTop}px`,
                width: `${input.offsetWidth}px`,
                height: `${input.offsetHeight}px`,
            }),
        ).observe(input);
        return overlay;
    };

    const render = () => {
        const bar = getBar();
        if (!bar) return;

        bar.querySelectorAll(".sb-segment").forEach((el) => el.remove());

        const duration = video.duration;
        if (!duration) return;

        for (const [start, end, category] of segments) {
            const el = document.createElement("div");
            el.className = "sb-segment";
            Object.assign(el.style, {
                position: "absolute",
                top: "0",
                bottom: "0",
                left: `${(start / duration) * 100}%`,
                width: `${((end - start) / duration) * 100}%`,
                background: COLORS[category],
                pointerEvents: "none",
            });
            bar.appendChild(el);
        }
    };

    const schedule = () => {
        clearTimeout(timer);
        if (video.paused || isAdPlaying()) return;

        const t = video.currentTime;
        const seg = segments.find(([, end]) => t < end);
        if (!seg) return;

        if (t >= seg[0]) {
            video.currentTime = seg[1];
            return;
        }
        timer = setTimeout(
            schedule,
            ((seg[0] - t) / video.playbackRate) * 1000,
        );
    };

    const update = () => {
        const link = document.querySelector(".ytp-title-link");
        const id = link?.href ? new URL(link.href).searchParams.get("v") : null;
        if (id && id !== currentId && !isAdPlaying()) {
            currentId = id;
            segments = [];
            render();
            fetchSegments(id)
                .then((s) => {
                    if (id !== currentId) return;
                    segments = s;
                    render();
                    schedule();
                })
                .catch(() => {});
        }
        schedule();
    };

    const addVideoListeners = () => {
        const el = document.querySelector("video");
        if (!el || el._sbBound) return;

        el._sbBound = true;
        video = el;
        EVENTS.forEach((e) => el.addEventListener(e, update));
        update();
    };

    addVideoListeners();
    new MutationObserver(addVideoListeners).observe(document.body, {
        childList: true,
        subtree: true,
    });
})();


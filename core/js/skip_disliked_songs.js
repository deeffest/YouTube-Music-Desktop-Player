(function () {
    if (!location.href.startsWith("https://music.youtube.com/")) return;

    const CHECK_MS = 500;
    const SETTLE_MS = 1000;

    let currentId = null;
    let since = 0;
    let checked = false;

    const isAdPlaying = () =>
        !!document.querySelector(".ad-showing, .ad-interrupting, .ytp-ad-text");

    setInterval(() => {
        if (isAdPlaying()) return;

        const link = document.querySelector(".ytp-title-link");
        const id = link?.href ? new URL(link.href).searchParams.get("v") : null;
        if (!id) return;

        if (id !== currentId) {
            currentId = id;
            since = Date.now();
            checked = false;
            return;
        }
        if (checked || Date.now() - since < SETTLE_MS) return;
        checked = true;

        const status = document
            .querySelector(
                "ytmusic-player-bar ytmusic-like-button-renderer#like-button-renderer",
            )
            ?.getAttribute("like-status");

        if (status?.toUpperCase() === "DISLIKE") {
            document.querySelector(".next-button")?.click();
        }
    }, CHECK_MS);
})();

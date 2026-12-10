if (typeof qt !== "undefined" && qt.webChannelTransport) {
    new QWebChannel(qt.webChannelTransport, (channel) => {
        if (location.href.startsWith("https://m.youtube.com/")) return;

        const backend = channel.objects.backend;
        let lastSongState = "",
            lastSongInfo = {},
            lastLikeStatus = "";
        let debounceTimer = null,
            DEBOUNCE_DELAY = 500;

        const isAdPlaying = () =>
            !!document.querySelector(
                ".ad-showing, .ad-interrupting, .ytp-ad-text",
            );

        const getTitle = (title) => {
            const bar =
                document
                    .querySelector(".title.style-scope.ytmusic-player-bar")
                    ?.textContent.trim() ||
                document
                    .querySelector(".ytmusicTrackInfoTitle")
                    ?.getAttribute("title") ||
                "";
            const idx = bar.lastIndexOf(title);
            if (idx === -1) return title;
            return (
                bar
                    .slice(0, idx)
                    .replace(/\s*-\s*$/, "")
                    .trim() || title
            );
        };

        const getArtist = (runs) => {
            const boundary = runs.findIndex((r) => r.text.trim() === "•");
            return runs
                .slice(0, boundary === -1 ? runs.length : boundary)
                .filter((_, i) => i % 2 === 0)
                .map((r) => r.text.trim())
                .filter(Boolean);
        };

        const getArtistFromByline = (root) => {
            if (!root) return [];
            const list = [];
            const walker = document.createTreeWalker(
                root,
                NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT,
            );
            for (let n = walker.nextNode(); n; n = walker.nextNode()) {
                if (
                    n.nodeType === Node.TEXT_NODE &&
                    n.textContent.includes("•")
                ) {
                    const text = n.textContent
                        .split("•")[0]
                        .replace(/^[^\p{L}\p{N}]+/u, "")
                        .trim();
                    if (text) list.push(text);
                    break;
                }
                if (n.nodeName === "A") list.push(n.textContent.trim());
            }
            return list;
        };

        const getArtwork = () => {
            const src = (
                document.querySelector(
                    ".thumbnail-image-wrapper .image.style-scope.ytmusic-player-bar",
                ) ?? document.querySelector(".ytmusicTrackInfoThumbnail")
            )?.src;
            return /w\d+-h\d+/.test(src)
                ? src.replace(/w\d+-h\d+/, "w544-h544")
                : src;
        };

        const updateSongInfo = () => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                const link = document.querySelector(".ytp-title-link");
                if (!link?.textContent.trim()) {
                    if (lastSongInfo.videoId !== "") {
                        backend.song_info_changed("", "", "", "", "", 0);
                        lastSongInfo = {
                            title: "",
                            artist: "",
                            artwork: "",
                            videoId: "",
                            playlistId: "",
                            duration: 0,
                        };
                    }
                    return;
                }

                let title = getTitle(link.textContent.trim());
                const playerBar = document.querySelector("ytmusic-player-bar");
                let artist = (
                    playerBar
                        ? getArtist(
                              playerBar.inst?.__data?.displayedMetadata
                                  ?.bylineText?.[0]?.runs ?? [],
                          )
                        : getArtistFromByline(
                              document.querySelector(
                                  ".ytMusicMiniPlayerHost .ytmusicTrackInfoByline",
                              ),
                          )
                ).join(", ");
                let artwork = getArtwork();

                if (!title || !artist || !artwork) {
                    const m = navigator.mediaSession?.metadata;
                    if (m) {
                        title = m.title;
                        artist = m.artist;
                        artwork = m.artwork.at(-1)?.src ?? "";
                    }
                }

                const linkParams = link?.href
                    ? new URL(link.href).searchParams
                    : null;
                const videoId = linkParams?.get("v") || "";
                const playlistId = linkParams?.get("list") || "";
                const duration = Math.floor(
                    document.querySelector("video")?.duration || 0,
                );

                if (!Number.isFinite(duration) || duration <= 0) return;

                const changed =
                    title !== lastSongInfo.title ||
                    artist !== lastSongInfo.artist ||
                    artwork !== lastSongInfo.artwork ||
                    videoId !== lastSongInfo.videoId ||
                    playlistId !== lastSongInfo.playlistId;
                if (!changed || isAdPlaying()) return;

                backend.song_info_changed(
                    title,
                    artist,
                    artwork,
                    videoId,
                    playlistId,
                    duration,
                );
                lastSongInfo = {
                    title,
                    artist,
                    artwork,
                    videoId,
                    playlistId,
                    duration,
                };

                updateSongStatus();
            }, DEBOUNCE_DELAY);
        };

        const updateSongState = () => {
            const video = document.querySelector("video");
            const state =
                video?.readyState === 4
                    ? video.paused
                        ? "Paused"
                        : "Playing"
                    : "NoSong";
            if (state !== lastSongState) {
                if (isAdPlaying()) return;
                backend.song_state_changed(state);
                lastSongState = state;
            }
        };

        const updateSongProgress = (e) => {
            if (isAdPlaying()) return;
            backend.song_progress_changed(e.target.currentTime.toFixed(2));
        };

        const getLikeStatus = () => {
            const likeButton = document.querySelector(
                "ytmusic-player-bar #like-button-renderer",
            );
            if (likeButton) {
                const status = likeButton.getAttribute("like-status");
                return (
                    status &&
                    status.charAt(0).toUpperCase() +
                        status.slice(1).toLowerCase()
                );
            }

            const host = document.querySelector(".ytMusicMiniPlayerHost");
            if (!host?.querySelector(".ytLikeButtonViewModelHost")) return;

            const pressed = (cls) =>
                host
                    .querySelector(`.${cls} button`)
                    ?.getAttribute("aria-pressed") === "true";

            return pressed("ytLikeButtonViewModelHost")
                ? "Like"
                : pressed("ytDislikeButtonViewModelHost")
                  ? "Dislike"
                  : "Indifferent";
        };

        const updateSongStatus = () => {
            const likeStatus = getLikeStatus();
            if (!likeStatus || likeStatus === lastLikeStatus || isAdPlaying())
                return;
            backend.song_status_changed(likeStatus);
            lastLikeStatus = likeStatus;
        };

        const observe = (el, fn, opts) =>
            el && new MutationObserver(fn).observe(el, opts);

        observe(
            document.querySelector(
                ".middle-controls.style-scope.ytmusic-player-bar",
            ),
            updateSongInfo,
            { childList: true, subtree: true },
        );
        observe(
            document.querySelector(".ytMusicMiniPlayerLeftSection"),
            updateSongInfo,
            { childList: true, subtree: true },
        );
        observe(document.querySelector("ytmusic-player"), updateSongState, {
            childList: true,
            subtree: true,
        });
        observe(
            document.querySelector(
                "ytmusic-player-bar ytmusic-like-button-renderer#like-button-renderer",
            ),
            updateSongStatus,
            { attributes: true, attributeFilter: ["like-status"] },
        );
        observe(
            document.querySelector(".ytMusicMiniPlayerHost"),
            updateSongStatus,
            {
                attributes: true,
                attributeFilter: ["aria-pressed"],
                subtree: true,
            },
        );

        const addVideoListeners = () => {
            const video = document.querySelector("video");
            if (!video || video._ytBound) return;

            video._ytBound = true;
            video.addEventListener("loadedmetadata", updateSongInfo);
            video.addEventListener("durationchange", updateSongInfo);
            video.addEventListener("timeupdate", updateSongProgress);
        };

        addVideoListeners();
        observe(document.body, addVideoListeners, {
            childList: true,
            subtree: true,
        });

        updateSongInfo();
        updateSongState();
        updateSongStatus();
    });
}

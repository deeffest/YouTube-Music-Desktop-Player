(
    document.querySelector(
        "ytmusic-player-bar ytmusic-like-button-renderer yt-button-shape.like button",
    ) ??
    document.querySelector(
        ".ytMusicMiniPlayerHost .ytLikeButtonViewModelHost button",
    )
)?.click();

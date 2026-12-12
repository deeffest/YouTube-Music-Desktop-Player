(
    document.querySelector(
        "ytmusic-player-bar ytmusic-like-button-renderer yt-button-shape.dislike button",
    ) ??
    document.querySelector(
        ".ytMusicMiniPlayerHost .ytDislikeButtonViewModelHost button",
    )
)?.click();

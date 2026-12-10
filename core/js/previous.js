var b =
    document.querySelector("ytmusic-player-bar .previous-button") ??
    document.querySelector(
        ".ytMusicMiniPlayerHost .ytmusicPlayerControlsPreviousButton button",
    );
b ? b.click() : document.querySelector("#movie_player")?.previousVideo?.();

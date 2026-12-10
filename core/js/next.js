var b =
    document.querySelector("ytmusic-player-bar .next-button") ??
    document.querySelector(
        ".ytMusicMiniPlayerHost .ytmusicPlayerControlsNextButton button",
    );
b ? b.click() : document.querySelector("#movie_player")?.nextVideo?.();

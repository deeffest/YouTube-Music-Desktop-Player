var s =
    document.querySelector("ytmusic-player-bar .volume-slider") ??
    document.querySelector(".ytMusicMiniPlayerVolumePopup input");
s &&
    ((s.value = Math.max(+s.value - 5, 0)),
    s.dispatchEvent(
        s.matches(".volume-slider")
            ? new Event("change")
            : new Event("input", { bubbles: true }),
    ));

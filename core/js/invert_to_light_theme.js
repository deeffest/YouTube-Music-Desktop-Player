(function () {
    if (!location.href.startsWith("https://music.youtube.com/")) return;

    const COLOR =
        /(?<!url\(["']?)#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})\b|rgba?\([\d\s.,\/%]+\)|(?<![\w-])(?:white|black)(?![\w-])/gi;
    const done = new WeakSet();

    function flip(color) {
        let r,
            g,
            b,
            a = 1;
        if (/^(white|black)$/i.test(color)) {
            r = g = b = color.toLowerCase() === "white" ? 255 : 0;
        } else if (color[0] === "#") {
            let hex = color.slice(1);
            if (hex.length < 5) hex = [...hex].map((c) => c + c).join("");
            [r, g, b, a = 255] = hex.match(/../g).map((h) => parseInt(h, 16));
            a /= 255;
        } else {
            [r, g, b, a = 1] = color
                .match(/[\d.]+%?/g)
                .map((v) => (v.endsWith("%") ? parseFloat(v) / 100 : +v));
        }
        if (Math.max(r, g, b) - Math.min(r, g, b) >= 60) return color;
        const shift = 255 - Math.max(r, g, b) - Math.min(r, g, b);
        return `rgba(${r + shift}, ${g + shift}, ${b + shift}, ${a})`;
    }

    function walk(rules) {
        for (const rule of rules) {
            if (rule.style && !done.has(rule)) {
                done.add(rule);
                const css = rule.style.cssText;
                const fixed = css
                    .replace(COLOR, flip)
                    .replace("color-scheme: dark", "color-scheme: light");
                if (fixed !== css) rule.style.cssText = fixed;
            }
            if (rule.cssRules) walk(rule.cssRules);
        }
    }

    function scan() {
        for (const sheet of [
            ...document.styleSheets,
            ...document.adoptedStyleSheets,
        ]) {
            try {
                walk(sheet.cssRules);
            } catch {}
        }
    }

    let timer;
    const schedule = () => {
        clearTimeout(timer);
        timer = setTimeout(scan, 200);
    };
    new MutationObserver(schedule).observe(document.head, {
        childList: true,
        subtree: true,
    });
    document.addEventListener(
        "load",
        (e) => e.target.localName === "link" && schedule(),
        true,
    );
    scan();

    fetch("/img/on_platform_logo_dark.svg")
        .then((r) => r.text())
        .then((svg) => {
            const black = encodeURIComponent(
                svg.replace('<g fill="#fff">', '<g fill="#000">'),
            );
            document.head.appendChild(
                Object.assign(document.createElement("style"), {
                    textContent: `ytmusic-logo img[src*="on_platform_logo_dark"] {
                content: url("data:image/svg+xml,${black}");
            }`,
                }),
            );
        });
})();

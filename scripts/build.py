"""Generates the profile README artwork (assets/*.svg).

Run: python scripts/build.py
Everything is static SVG so GitHub can render it through <img>.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

# Palette: solder mask, copper/ENIG gold, silkscreen, signal
MASK = "#0D3A2C"
MASK_EDGE = "#1F5C47"
MASK_DARK = "#092A20"
GOLD = "#D6A84E"
SILK = "#EEF1EA"
SILK_DIM = "#9FB8AC"
SIGNAL = "#7FE3F0"

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "Consolas, 'SF Mono', Menlo, 'DejaVu Sans Mono', monospace"


def t(x, y, s, size, fill=SILK, family=SANS, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


def hole(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="{GOLD}" stroke-width="3"/>'
            f'<circle cx="{x}" cy="{y}" r="3.5" fill="{MASK_DARK}"/>')


def chip(x, y, w, h, label, ref, note):
    """IC footprint: body, pins top and bottom, refdes and a note in silkscreen."""
    parts = []
    pins = max(2, int(w // 16))
    step = w / pins
    for i in range(pins):
        px = x + step * i + step / 2 - 3
        parts.append(f'<rect x="{px:.1f}" y="{y - 6}" width="6" height="6" fill="{GOLD}"/>')
        parts.append(f'<rect x="{px:.1f}" y="{y + h}" width="6" height="6" fill="{GOLD}"/>')
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#15201C" stroke="{SILK_DIM}" stroke-width="1"/>')
    parts.append(f'<circle cx="{x + 7}" cy="{y + 7}" r="2" fill="{SILK_DIM}"/>')
    parts.append(t(x + w / 2, y + h / 2 + 5, label, 14, SILK, MONO, 700, "middle"))
    parts.append(t(x, y - 13, ref, 10, SILK_DIM, MONO))
    parts.append(t(x + w / 2, y + h + 22, note, 11, SILK_DIM, SANS, 400, "middle"))
    return "\n".join(parts)


def hero():
    W, H = 880, 340
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Aurélio Magalhães: firmware, backends and voice AI built end to end">']
    s.append(f"""<style>
  .pulse {{ animation: run 6s linear infinite; }}
  @keyframes run {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: -1400; }} }}
  @media (prefers-reduced-motion: reduce) {{ .pulse {{ animation: none; opacity: 0; }} }}
</style>""")
    s.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{MASK}" stroke="{MASK_EDGE}" stroke-width="2"/>')
    # faint ground-pour hatching
    s.append(f'<pattern id="pour" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             f'<line x1="0" y1="0" x2="0" y2="10" stroke="{MASK_EDGE}" stroke-width="1" opacity="0.35"/></pattern>')
    s.append(f'<rect x="560" y="22" width="296" height="120" rx="8" fill="url(#pour)"/>')
    for (hx, hy) in [(24, 24), (W - 24, 24), (24, H - 24), (W - 24, H - 24)]:
        s.append(hole(hx, hy))

    # Title block
    s.append(t(52, 74, "Aurélio Magalhães", 38, SILK, SANS, 700))
    s.append(t(52, 106, "Computer engineering student at UFPB, João Pessoa, Brazil", 16, SILK_DIM))
    s.append(t(52, 132, "I build systems end to end: from the board and its firmware", 16, SILK))
    s.append(t(52, 154, "to the backend and the voice AI on top of it.", 16, SILK))

    # Signal chain of the voice tutor robot
    y, h = 214, 40
    comps = [  # x, w, label, ref, note
        (126, 112, "ESP32-S3", "U1", "C++ firmware"),
        (300, 104, "FastAPI", "U2", "Python backend"),
        (466, 70, "STT", "U3", "speech to text"),
        (588, 70, "LLM", "U4", "OpenAI API"),
        (710, 70, "TTS", "U5", "text to speech"),
    ]
    mid = y + h / 2
    # mic and speaker on the left
    s.append(f'<circle cx="62" cy="{mid - 10}" r="12" fill="none" stroke="{SILK_DIM}" stroke-width="1.5"/>')
    s.append(f'<circle cx="62" cy="{mid - 10}" r="4" fill="{GOLD}"/>')
    s.append(t(62, mid - 30, "MIC", 10, SILK_DIM, MONO, 400, "middle"))
    s.append(f'<path d="M50 {mid + 26} h8 l10 -8 v28 l-10 -8 h-8 z" fill="none" stroke="{SILK_DIM}" stroke-width="1.5"/>')
    s.append(t(62, mid + 60, "SPK", 10, SILK_DIM, MONO, 400, "middle"))

    # Trace: mic -> U1 -> U2 -> U3 -> U4 -> U5, then return under the parts to U1 -> speaker
    ret = 300
    path = (f"M74 {mid - 10} H126 "
            f"M238 {mid} H300 M404 {mid} H466 M536 {mid} H588 M658 {mid} H710 "
            f"M780 {mid} H826 V{ret} H232 V{y + h + 6} "
            f"M126 {mid + 12} H100 V{mid + 32} H72")
    loop = (f"M74 {mid - 10} H126 M238 {mid} H710 M780 {mid} H826 V{ret} H232 V{y + h + 6} "
            f"M126 {mid + 12} H100 V{mid + 32} H72")
    s.append(f'<path d="{path}" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linejoin="round"/>')
    s.append(f'<path class="pulse" d="{loop}" fill="none" stroke="{SIGNAL}" stroke-width="3" '
             f'stroke-linecap="round" stroke-dasharray="26 1374"/>')
    for vx, vy in [(826, ret), (232, ret)]:
        s.append(f'<circle cx="{vx}" cy="{vy}" r="5" fill="{MASK}" stroke="{GOLD}" stroke-width="3"/>')
    s.append(t(269, mid - 8, "WebSocket", 10, SILK_DIM, MONO, 400, "middle"))
    s.append(t(508, ret - 8, "audio back to the robot", 10, SILK_DIM, MONO, 400, "middle"))
    for c in comps:
        s.append(chip(c[0], y, c[1], h, c[2], c[3], c[4]))

    s.append(t(W - 52, 322, "assistant-robot  ·  voice tutor pipeline", 10, SILK_DIM, MONO, 400, "end"))
    s.append("</svg>")
    return "\n".join(s)


def card(title, kind, desc, stack, metric=None):
    W, H = 430, 196
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="{escape(title)}: {escape(desc)}">']
    s.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{MASK}" stroke="{MASK_EDGE}" stroke-width="2"/>')
    # edge connector fingers on the left
    for i in range(9):
        s.append(f'<rect x="1" y="{22 + i * 17}" width="12" height="10" rx="2" fill="{GOLD}"/>')
    x = 34
    s.append(t(x, 42, title, 21, SILK, SANS, 700))
    s.append(t(x, 64, kind, 12, SILK_DIM, MONO))
    if metric:
        s.append(t(W - 22, 42, metric, 15, SIGNAL, MONO, 700, "end"))
    for i, line in enumerate(wrap(desc, 52)):
        s.append(t(x, 94 + i * 20, line, 14, SILK))
    # stack as silkscreen outlined pads
    cx = x
    for item in stack:
        w = 8 * len(item) + 16
        s.append(f'<rect x="{cx}" y="{H - 40}" width="{w}" height="22" rx="4" fill="none" stroke="{GOLD}" stroke-width="1.2"/>')
        s.append(t(cx + w / 2, H - 25, item, 11.5, GOLD, MONO, 400, "middle"))
        cx += w + 8
    s.append("</svg>")
    return "\n".join(s)


def bom():
    rows = [
        ("Firmware & hardware", "C, C++, ESP32-S3, ESP32-CAM, Arduino, I2S audio, PCB design",
         "TRIL voice robot, flight computer"),
        ("Backend & AI", "Python, FastAPI, WebSocket, OpenAI API, pytest, SQLite, PostgreSQL, Docker",
         "TRIL voice robot, ExternaGran"),
        ("Web & mobile", "TypeScript, React, React Native / Expo, Node.js / Express, OpenAPI",
         "ExternaGran"),
        ("Machine learning", "scikit-learn, OpenCV", "PropertyClassification"),
        ("Tools", "Git, GitHub, Claude Code, VS Code", "every project"),
    ]
    W = 880
    cols = [(34, "Area"), (220, "Parts"), (640, "Used in")]
    line_h = 19
    body = []
    y = 96
    for area, parts, used in rows:
        p_lines = wrap(parts, 50)
        u_lines = wrap(used, 26)
        n = max(len(p_lines), len(u_lines))
        body.append(t(34, y, area, 14, SILK, SANS, 700))
        for i, l in enumerate(p_lines):
            body.append(t(220, y + i * line_h, l, 13.5, SILK, MONO))
        for i, l in enumerate(u_lines):
            body.append(t(640, y + i * line_h, l, 13.5, SILK_DIM))
        y += n * line_h + 14
        body.append(f'<line x1="34" y1="{y - 20}" x2="{W - 34}" y2="{y - 20}" stroke="{MASK_EDGE}" stroke-width="1"/>')
    H = y + 6
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Bill of materials: the technologies I use and where I used them">']
    s.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{MASK}" stroke="{MASK_EDGE}" stroke-width="2"/>')
    s.append(t(34, 40, "Bill of materials", 20, SILK, SANS, 700))
    for cx, label in cols:
        s.append(t(cx, 70, label, 11, GOLD, MONO))
    s.append(f'<line x1="34" y1="78" x2="{W - 34}" y2="78" stroke="{GOLD}" stroke-width="1"/>')
    s.extend(body)
    s.append("</svg>")
    return "\n".join(s)


CARDS = {
    "card-assistant-robot": card(
        "assistant-robot", "firmware + backend + PWA",
        "Voice tutor robot: ESP32-S3 streams audio over WebSocket to a FastAPI "
        "backend with STT, an LLM and TTS, plus an admin PWA.",
        ["C++", "Python", "FastAPI", "OpenAI"]),
    "card-flight-computer": card(
        "Flight computer", "PCB + firmware",
        "Flight computer for model rockets: board design and altimetry firmware that "
        "validates payload ejection.",
        ["C++", "embedded", "PCB"]),
    "card-property-classification": card(
        "PropertyClassification", "machine learning",
        "Sorts 24,450 residential properties into four price tiers with a Random Forest "
        "and stratified 10-fold validation.",
        ["Python", "scikit-learn"], metric="F1 0.88"),
    "card-store-inventory": card(
        "store-inventory-manager", "IoT firmware",
        "ESP32-CAM firmware that captures photos on a button press and sends them to an "
        "inventory API that decodes the QR codes.",
        ["C++", "ESP32-CAM", "HTTP"]),
}


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "hero.svg").write_text(hero(), encoding="utf-8")
    (OUT / "stack.svg").write_text(bom(), encoding="utf-8")
    for name, svg in CARDS.items():
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()

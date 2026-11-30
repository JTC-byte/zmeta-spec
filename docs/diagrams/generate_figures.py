"""Generate the data-driven SVG figures used by docs/zmeta_professional_overview.md.

These figures are vendor-neutral and reproducible. They are built only from the
ZMeta spec repo's own example events (examples/*.jsonl), the policy pack
(policy/profiles.yaml), the repo encoding modules (zmeta_cbor, zmeta_compact,
zmeta_proto), and, for the G series, the reference adapters run on the made-up
inputs in docs/diagrams/raw_inputs.json. Output is plain SVG so it renders
inline on GitHub and scales cleanly.

Usage:
    python docs/diagrams/generate_figures.py

Outputs (written to docs/img/):
    b1-event-anatomy.svg        Annotated anatomy of a ZMeta event envelope
    b2-lineage-chain.svg        based_on lineage: observation -> inference -> fusion -> state
    b3-encoding-sizes.svg       Wire-size comparison: JSON / CBOR / compact CBOR / protobuf
    b4-profile-matrix.svg       Export profiles (H/M/L) vs allowed event families
    b5-triangulation.svg        Multi-LOB triangulation and error-ellipse reduction
    d1-authority-stack.svg      The conflict-resolution authority stack, tier by tier
    d2-promotion-chain.svg      Promotion pipeline with schema/policy requirements per stage
    d3-true-today.svg           Counts of what exists today, read from the manifests
    e1-adapt-once.svg           Point-to-point bridges vs adapt-once, counted from adapters/
    e2-translation-pipeline.svg Native input -> normalize -> canonical event -> projections
    e3-wire-matrix.svg          Measured bytes across encodings and profiles
    e4-proof-surface.svg        The conformance proof surface, counted from the fixture suites
    f1-thin-waist.svg           The thin waist: replaceable products above and below one locked contract
    f2-behind-the-icon.svg      One display icon decomposed into the real event chain that carried it
    g1-raw-vs-zmeta.svg         One source record in, one ZMeta event out, measured per source
    g2-profile-ladder.svg       One STATE_EVENT at Profiles H, M and L, held to the projection validators
    g3-profile-bytes.svg        Bytes per event family at each profile
    g4-link-budget.svg          Events per second a link's payload rate carries
    g5-edge-footprint.svg       Gateway CPU per event and memory, from edge_footprint.json
    g6-adapter-path.svg         The adapter authoring path and validation ladder, held to adapters/AUTHORING.md

The B through F figures use the standard library only. The G figures run the
reference adapters on the made-up inputs in raw_inputs.json and schema-check
every event, so they need the runtime requirements (requirements.txt). g6
reads adapters/AUTHORING.md and is not drawn if the guide no longer has a
heading, ladder rung, statement or tool the figure shows.
"""

from __future__ import annotations

import json
import math
import re
import sys
from html import escape
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

EXAMPLES = ROOT / "examples"
IMG_DIR = ROOT / "docs" / "img"

# Palette (dark ink on a white card so figures stay legible in light or dark themes).
BG = "#ffffff"
INK = "#1b2330"
MUTED = "#5b6b7b"
PANEL = "#f3f6fa"
PANEL_STROKE = "#cdd8e3"
GRID = "#e4ebf2"
FAMILY = {
    "OBSERVATION_EVENT": "#2f6f9f",
    "INFERENCE_EVENT": "#7a5ea8",
    "FUSION_EVENT": "#2e8b6f",
    "STATE_EVENT": "#c47f2a",
    "COMMAND_EVENT": "#b5483d",
    "SYSTEM_EVENT": "#6b7785",
}
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


# --------------------------------------------------------------------------- #
# Minimal SVG builder
# --------------------------------------------------------------------------- #
class Svg:
    def __init__(self, width: int, height: int, title: str = "") -> None:
        self.w = width
        self.h = height
        self.parts: List[str] = []
        self.parts.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" font-family="{SANS}" role="img" '
            f'aria-label="{escape(title)}">'
        )
        self.rect(0, 0, width, height, fill=BG, rx=0)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1.0, rx=0, dash=None, opacity=1.0):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' opacity="{opacity}"' if opacity != 1.0 else ""
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{o}/>'
        )

    def line(self, x1, y1, x2, y2, stroke=INK, sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def text(self, x, y, s, size=14, fill=INK, anchor="start", weight="normal", family=SANS):
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}" font-family="{family}">{escape(str(s))}</text>'
        )

    def ellipse(self, cx, cy, rx, ry, angle=0.0, fill="none", stroke=INK, sw=1.5, opacity=1.0):
        t = f' transform="rotate({angle:.2f} {cx:.1f} {cy:.1f})"' if angle else ""
        self.parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"{t}/>'
        )

    def circle(self, cx, cy, r, fill=INK, stroke="none", sw=1.0):
        self.parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"/>'
        )

    def poly(self, pts: List[Tuple[float, float]], fill=INK, stroke="none", sw=1.0):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.parts.append(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def arrow(self, x1, y1, x2, y2, color=INK, sw=2.0, head=8.0, dash=None):
        ang = math.atan2(y2 - y1, x2 - x1)
        bx = x2 - head * math.cos(ang)
        by = y2 - head * math.sin(ang)
        self.line(x1, y1, bx, by, stroke=color, sw=sw, dash=dash)
        left = (x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45))
        right = (x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45))
        self.poly([(x2, y2), left, right], fill=color)

    def save(self, path: Path) -> None:
        self.parts.append("</svg>")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(self.parts) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- #
# Data helpers
# --------------------------------------------------------------------------- #
def load_jsonl(name: str) -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    for line in (EXAMPLES / name).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            events.append(json.loads(line))
    return events


def short_id(event_id: str) -> str:
    return event_id[-8:] if event_id else "?"


def event_type(ev: Dict[str, Any]) -> str:
    return ev.get("event", {}).get("event_type", "UNKNOWN")


def parse_profiles() -> Dict[str, List[str]]:
    """Parse policy/profiles.yaml without a YAML dependency."""
    text = (ROOT / "policy" / "profiles.yaml").read_text(encoding="utf-8")
    profiles: Dict[str, List[str]] = {}
    current: Optional[str] = None
    for line in text.splitlines():
        m = re.match(r"^  ([A-Z]):\s*$", line)
        if m:
            current = m.group(1)
            profiles[current] = []
            continue
        m = re.match(r"^\s*-\s*([A-Z_]+)\s*$", line)
        if m and current:
            profiles[current].append(m.group(1))
    return profiles


def encoding_sizes(event: Dict[str, Any]) -> Dict[str, Optional[int]]:
    import zmeta_cbor
    import zmeta_compact
    import zmeta_proto

    sizes: Dict[str, Optional[int]] = {}
    sizes["JSON"] = len(json.dumps(event, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    for name, fn in (("CBOR", zmeta_cbor.dumps), ("Compact", zmeta_compact.dumps), ("Protobuf", zmeta_proto.dumps)):
        try:
            sizes[name] = len(fn(event))
        except Exception as exc:  # noqa: BLE001 - report and continue
            print(f"  note: {name} encoding skipped ({exc})")
            sizes[name] = None
    return sizes


# --------------------------------------------------------------------------- #
# B1 - Anatomy of a ZMeta event
# --------------------------------------------------------------------------- #
def figure_event_anatomy() -> None:
    events = load_jsonl("zmeta-profile-H-examples.jsonl")
    inf = next(e for e in events if event_type(e) == "INFERENCE_EVENT")
    pretty = json.dumps(inf, indent=2, ensure_ascii=False).splitlines()

    line_h = 17
    pad = 22
    panel_x, panel_y = 26, 70
    panel_w = 470
    panel_h = pad * 2 + line_h * len(pretty)
    height = max(panel_y + panel_h + 30, 600)
    s = Svg(940, height, "Anatomy of a ZMeta event")

    s.text(26, 34, "Anatomy of a ZMeta event", size=21, weight="700")
    s.text(26, 56, "Every event is self-describing: identity, origin, meaning, trust, and lineage travel together.",
           size=13, fill=MUTED)

    s.rect(panel_x, panel_y, panel_w, panel_h, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    # Map JSON top-level keys to a callout color.
    key_color = {
        '"zmeta_version"': "#3a7ca5",
        '"event"': FAMILY["INFERENCE_EVENT"],
        '"source"': "#2e8b6f",
        '"payload"': "#c47f2a",
        '"confidence"': "#b5483d",
        '"lineage"': "#7a5ea8",
        '"profile"': "#6b7785",
    }
    y = panel_y + pad + 4
    for raw in pretty:
        color = INK
        for key, col in key_color.items():
            if raw.lstrip().startswith(key):
                color = col
                break
        s.text(panel_x + 14, y, raw, size=12.5, family=MONO, fill=color)
        y += line_h

    # Callouts on the right.
    cx = panel_x + panel_w + 40
    callouts = [
        ("#3a7ca5", "zmeta_version", "Exact version dispatch - the schema validates strictly by this."),
        (FAMILY["INFERENCE_EVENT"], "event", "Identity + family: UUIDv7 event_id, event_type/subtype, UTC ts."),
        ("#2e8b6f", "source", "Who produced it: platform, node role, producer - basis for authority."),
        ("#c47f2a", "payload", "Family-specific body. Here: an AI claim with model + version."),
        ("#b5483d", "confidence", "Calibrated trust - present or prohibited per event family."),
        ("#7a5ea8", "lineage", "based_on links back to source observations; transform records the adapter."),
        ("#6b7785", "profile", "Export tier (H/M/L) governing what may be thinned for the wire."),
    ]
    cy = panel_y + 6
    for color, key, desc in callouts:
        s.rect(cx, cy, 12, 12, fill=color, rx=3)
        s.text(cx + 22, cy + 11, key, size=13.5, weight="700", fill=color)
        # wrap description to ~46 chars
        words = desc.split()
        lines: List[str] = []
        cur = ""
        for w in words:
            if len(cur) + len(w) + 1 > 50:
                lines.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        if cur:
            lines.append(cur)
        ty = cy + 29
        for ln in lines:
            s.text(cx + 22, ty, ln, size=12, fill=INK)
            ty += 15
        cy = ty + 10

    s.save(IMG_DIR / "b1-event-anatomy.svg")
    print("  wrote b1-event-anatomy.svg")


# --------------------------------------------------------------------------- #
# B2 - Lineage chain
# --------------------------------------------------------------------------- #
def figure_lineage_chain() -> None:
    events = load_jsonl("zmeta-profile-H-examples.jsonl")
    chain_types = ["OBSERVATION_EVENT", "INFERENCE_EVENT", "FUSION_EVENT", "STATE_EVENT"]
    nodes = []
    for t in chain_types:
        ev = next((e for e in events if event_type(e) == t), None)
        if ev:
            nodes.append(ev)

    s = Svg(1000, 320, "ZMeta lineage chain")
    s.text(26, 34, "Lineage you can audit", size=21, weight="700")
    s.text(26, 56, "Each derived event carries based_on back to its evidence - no stage silently becomes the next.",
           size=13, fill=MUTED)

    box_w, box_h = 206, 96
    gap = (1000 - 52 - box_w * len(nodes)) / max(len(nodes) - 1, 1)
    y = 110
    centers = []
    for i, ev in enumerate(nodes):
        x = 26 + i * (box_w + gap)
        et = event_type(ev)
        color = FAMILY.get(et, MUTED)
        s.rect(x, y, box_w, box_h, fill=PANEL, stroke=color, sw=2, rx=10)
        s.rect(x, y, box_w, 26, fill=color, rx=10)
        s.rect(x, y + 14, box_w, 12, fill=color)  # square off lower corners of header
        s.text(x + 12, y + 18, et, size=12.5, weight="700", fill="#ffffff")
        eid = ev.get("event", {}).get("event_id", "")
        s.text(x + 12, y + 48, "event_id", size=11, fill=MUTED)
        s.text(x + 12, y + 64, "..." + short_id(eid), size=13, family=MONO, fill=INK)
        based = ev.get("lineage", {}).get("based_on", []) or ev.get("payload", {}).get("based_on", [])
        if based:
            s.text(x + 12, y + 84, "based_on ..." + short_id(based[0]), size=11, family=MONO, fill=MUTED)
        else:
            s.text(x + 12, y + 84, "root (measured fact)", size=11, fill=MUTED)
        centers.append((x, x + box_w, y + box_h / 2))

    for i in range(len(centers) - 1):
        _, x_end, yc = centers[i]
        x_start = centers[i + 1][0]
        s.arrow(x_end + 6, yc, x_start - 6, yc, color=MUTED, sw=2.2, head=9)
        midx = (x_end + x_start) / 2
        s.text(midx, yc - 10, "based_on", size=10.5, fill=MUTED, anchor="middle")

    s.text(26, y + box_h + 46, "COMMAND_EVENT and SYSTEM_EVENT reference this same chain, so retasking intent and "
           "task acknowledgements stay tied to the evidence that justified them.", size=12, fill=MUTED)
    s.save(IMG_DIR / "b2-lineage-chain.svg")
    print("  wrote b2-lineage-chain.svg")


# --------------------------------------------------------------------------- #
# B3 - Encoding sizes
# --------------------------------------------------------------------------- #
def figure_encoding_sizes() -> None:
    l_events = load_jsonl("zmeta-profile-L-examples.jsonl")
    state = next(e for e in l_events if event_type(e) == "STATE_EVENT")
    sizes = encoding_sizes(state)

    order = ["JSON", "CBOR", "Compact", "Protobuf"]
    colors = {"JSON": "#3a7ca5", "CBOR": "#2e8b6f", "Compact": "#c47f2a", "Protobuf": "#7a5ea8"}
    vals = [(k, sizes.get(k)) for k in order if sizes.get(k) is not None]
    max_v = max(v for _, v in vals)
    json_v = sizes.get("JSON") or max_v

    s = Svg(780, 470, "ZMeta wire-size comparison")
    s.text(26, 34, "Same event, four wire formats", size=21, weight="700")
    s.text(26, 56, "Profile L STATE_EVENT (TRACK_STATE). Decoding always recovers the identical canonical JSON.",
           size=13, fill=MUTED)

    base_y = 380
    chart_x = 70
    chart_w = 660
    bar_w = 96
    slot = chart_w / len(vals)
    top = 96
    # gridlines
    for frac in (0, 0.25, 0.5, 0.75, 1.0):
        gy = base_y - frac * (base_y - top)
        s.line(chart_x, gy, chart_x + chart_w, gy, stroke=GRID, sw=1)
        s.text(chart_x - 10, gy + 4, f"{int(frac * max_v)}", size=10.5, fill=MUTED, anchor="end")
    s.text(28, top - 14, "bytes", size=11, fill=MUTED)

    for i, (name, v) in enumerate(vals):
        bx = chart_x + slot * i + (slot - bar_w) / 2
        bh = (v / max_v) * (base_y - top)
        s.rect(bx, base_y - bh, bar_w, bh, fill=colors.get(name, MUTED), rx=6)
        s.text(bx + bar_w / 2, base_y - bh - 22, f"{v} B", size=15, weight="700", anchor="middle")
        if name != "JSON":
            red = round((1 - v / json_v) * 100)
            s.text(bx + bar_w / 2, base_y - bh - 6, f"-{red}% vs JSON", size=10.5, fill=MUTED, anchor="middle")
        s.text(bx + bar_w / 2, base_y + 20, name, size=13, weight="600", anchor="middle")
    s.line(chart_x, base_y, chart_x + chart_w, base_y, stroke=INK, sw=1.4)

    s.text(26, 442, "Compact CBOR (integer keys, binary UUID, epoch-ms time) is sized for tight Profile L packet budgets.",
           size=12, fill=MUTED)
    s.save(IMG_DIR / "b3-encoding-sizes.svg")
    print("  wrote b3-encoding-sizes.svg  sizes=" + ", ".join(f"{k}:{sizes[k]}" for k in order if sizes.get(k)))


# --------------------------------------------------------------------------- #
# B4 - Profile / event-family matrix
# --------------------------------------------------------------------------- #
def figure_profile_matrix() -> None:
    profiles = parse_profiles()
    families = ["OBSERVATION_EVENT", "INFERENCE_EVENT", "FUSION_EVENT", "STATE_EVENT", "COMMAND_EVENT", "SYSTEM_EVENT"]
    rows = ["H", "M", "L"]
    row_use = {
        "H": "high-fidelity / audit",
        "M": "moderate (no inference)",
        "L": "constrained tactical",
    }

    s = Svg(1000, 430, "Export profiles and allowed event families")
    s.text(26, 34, "Profiles thin the stream without changing meaning", size=21, weight="700")
    s.text(26, 56, "Which event families each export profile may carry (policy/profiles.yaml).", size=13, fill=MUTED)

    grid_x = 250
    col_w = 116
    head_y = 110
    row_h = 70
    grid_top = head_y + 14

    # column headers (event families, rotated-free: stacked short labels)
    for j, fam in enumerate(families):
        cx = grid_x + j * col_w + col_w / 2
        color = FAMILY[fam]
        short = fam.replace("_EVENT", "")
        s.rect(grid_x + j * col_w + 8, head_y - 22, col_w - 16, 24, fill=color, rx=6)
        s.text(cx, head_y - 5, short, size=11.5, weight="700", fill="#ffffff", anchor="middle")

    for i, prof in enumerate(rows):
        ry = grid_top + i * row_h
        allowed = set(profiles.get(prof, []))
        s.text(40, ry + row_h / 2 - 2, f"Profile {prof}", size=16, weight="700")
        s.text(40, ry + row_h / 2 + 16, row_use[prof], size=11, fill=MUTED)
        for j, fam in enumerate(families):
            cx = grid_x + j * col_w + col_w / 2
            cell_x = grid_x + j * col_w + 8
            cell_w = col_w - 16
            s.rect(cell_x, ry + 8, cell_w, row_h - 16, fill=PANEL, stroke=PANEL_STROKE, sw=1, rx=8)
            if fam in allowed:
                color = FAMILY[fam]
                s.circle(cx, ry + row_h / 2, 13, fill=color)
                # check mark
                s.parts.append(
                    f'<path d="M {cx-6:.1f} {ry+row_h/2:.1f} l 4 5 l 8 -10" fill="none" '
                    f'stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
                )
            else:
                s.text(cx, ry + row_h / 2 + 5, "\u2014", size=18, fill="#b9c4d0", anchor="middle")

    s.text(26, 410, "Allowed families are preserved in full; profile projection never strips identity, lineage, "
           "timing, or risk labels.", size=12, fill=MUTED)
    s.save(IMG_DIR / "b4-profile-matrix.svg")
    print("  wrote b4-profile-matrix.svg")


# --------------------------------------------------------------------------- #
# B5 - Triangulation + error ellipse
# --------------------------------------------------------------------------- #
def _solve(sensors: List[Tuple[float, float, float]]) -> Optional[Dict[str, float]]:
    """Least-squares intersection of bearing lines + (unscaled) covariance ellipse.

    sensors: (x, y, bearing_deg), bearing measured from +x axis (math convention).
    Each LOB contributes a constraint normal to its direction: n . (p - s) = 0.
    Covariance is the inverse of the summed information matrix (unit variance per LOB),
    so semi-axes are sqrt(eigenvalues); callers apply a shared pixel scale.
    """
    info11 = info12 = info22 = 0.0
    b1 = b2 = 0.0
    for (sx, sy, bdeg) in sensors:
        br = math.radians(bdeg)
        nx, ny = -math.sin(br), math.cos(br)
        info11 += nx * nx
        info12 += nx * ny
        info22 += ny * ny
        proj = nx * sx + ny * sy
        b1 += nx * proj
        b2 += ny * proj
    det = info11 * info22 - info12 * info12
    if abs(det) < 1e-9:
        return None
    px = (b1 * info22 - b2 * info12) / det
    py = (info11 * b2 - info12 * b1) / det
    c11 = info22 / det
    c12 = -info12 / det
    c22 = info11 / det
    tr = c11 + c22
    diff = math.sqrt(max((c11 - c22) ** 2 + 4 * c12 * c12, 0.0))
    lam1 = (tr + diff) / 2
    lam2 = (tr - diff) / 2
    return {
        "px": px,
        "py": py,
        "lam1": lam1,
        "lam2": lam2,
        "angle": math.degrees(0.5 * math.atan2(2 * c12, c11 - c22)),
        "gdop": math.sqrt(max(tr, 0.0)),
    }


def _draw_triangulation(s: Svg, ox: float, oy: float, w: float, h: float, title: str,
                        sensors: List[Tuple[float, float, float]], emitter: Tuple[float, float],
                        sol: Dict[str, float], scale: float, area_ref: float) -> None:
    s.rect(ox, oy, w, h, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    s.text(ox + 16, oy + 26, title, size=14.5, weight="700")

    def tx(x):
        return ox + 30 + x

    def ty(y):
        return oy + h - 44 - y

    for (sx, sy, bdeg) in sensors:
        br = math.radians(bdeg)
        ex = sx + 210 * math.cos(br)
        ey = sy + 210 * math.sin(br)
        s.line(tx(sx), ty(sy), tx(ex), ty(ey), stroke="#9fb0c0", sw=1.6, dash="5 4")

    sma = scale * math.sqrt(max(sol["lam1"], 1e-6))
    smi = scale * math.sqrt(max(sol["lam2"], 1e-6))
    s.ellipse(tx(sol["px"]), ty(sol["py"]), max(sma, 6), max(smi, 4), angle=-sol["angle"],
              fill=FAMILY["FUSION_EVENT"], stroke="none", opacity=0.16)
    s.ellipse(tx(sol["px"]), ty(sol["py"]), max(sma, 6), max(smi, 4), angle=-sol["angle"],
              fill="none", stroke=FAMILY["FUSION_EVENT"], sw=2)
    area = math.pi * sma * smi
    s.text(ox + 16, oy + h - 16,
           f"GDOP {sol['gdop']:.2f}    ellipse area {area / area_ref:.2f}x",
           size=12.5, weight="700", fill=FAMILY["FUSION_EVENT"])

    ex, ey = emitter
    s.circle(tx(ex), ty(ey), 4.5, fill=FAMILY["COMMAND_EVENT"])
    s.text(tx(ex) + 9, ty(ey) + 4, "emitter", size=11, fill=FAMILY["COMMAND_EVENT"])

    for idx, (sx, sy, _b) in enumerate(sensors, 1):
        s.poly([(tx(sx), ty(sy) - 6), (tx(sx) - 6, ty(sy) + 5), (tx(sx) + 6, ty(sy) + 5)],
               fill=FAMILY["OBSERVATION_EVENT"])
        s.text(tx(sx) + 9, ty(sy) + 4, f"S{idx}", size=11, fill=FAMILY["OBSERVATION_EVENT"])


def figure_triangulation() -> None:
    s = Svg(1000, 430, "Multi-LOB triangulation and error-ellipse reduction")
    s.text(26, 34, "Fusion: more bearings, tighter fix", size=21, weight="700")
    s.text(26, 56, "Independent RF lines of bearing intersect into a track; geometry drives the error ellipse.",
           size=13, fill=MUTED)

    # Before: 2 LOBs from a short baseline -> shallow crossing -> elongated ellipse.
    before = [(40, 55, 42.0), (110, 42, 63.0)]
    # After: retask a platform to add a 3rd LOB with a strong crossing angle.
    after = [(40, 55, 42.0), (110, 42, 63.0), (300, 90, 150.0)]
    emitter = (170, 170)

    sb = _solve(before)
    sa = _solve(after)
    # Shared scale: size the (larger) "before" major axis to a fixed pixel target.
    scale = 125.0 / math.sqrt(sb["lam1"]) if sb else 32.0
    area_ref = math.pi * (scale * math.sqrt(sb["lam1"])) * (scale * math.sqrt(sb["lam2"]))

    _draw_triangulation(s, 26, 78, 460, 320, "2 LOBs - single retask pending", before, emitter, sb, scale, area_ref)
    _draw_triangulation(s, 514, 78, 460, 320, "3 LOBs - after retasking", after, emitter, sa, scale, area_ref)

    s.arrow(489, 238, 511, 238, color=MUTED, sw=2.4, head=9)
    s.save(IMG_DIR / "b5-triangulation.svg")
    print(f"  wrote b5-triangulation.svg  gdop {sb['gdop']:.2f} -> {sa['gdop']:.2f}")


def figure_at_a_glance() -> None:
    s = Svg(1000, 360, "ZMeta at a glance")
    s.text(26, 34, "ZMeta at a glance", size=21, weight="700")
    s.text(26, 56, "Sensors become governed events that move - lane by lane - to operator display and bounded "
           "mission intent.", size=13, fill=MUTED)

    chips = [
        ("collect", "Sensors", MUTED, "SDR / EO-IR / MAVLink"),
        ("translate", "OBSERVATION", FAMILY["OBSERVATION_EVENT"], "edge adapter normalizes"),
        ("infer", "INFERENCE", FAMILY["INFERENCE_EVENT"], "AI / analytic claim"),
        ("fuse", "FUSION", FAMILY["FUSION_EVENT"], "track identity"),
        ("project", "STATE", FAMILY["STATE_EVENT"], "CoT to TAK / ATAK"),
        ("retask", "COMMAND", FAMILY["COMMAND_EVENT"], "bounded mission intent"),
    ]
    n = len(chips)
    x0, cw, cy, ch = 26, 138, 96, 86
    gap = (1000 - 2 * 26 - cw * n) / (n - 1)
    centers: List[Tuple[float, float, float]] = []
    for i, (verb, fam, color, note) in enumerate(chips):
        x = x0 + i * (cw + gap)
        s.text(x + cw / 2, cy - 8, verb, size=11, fill=MUTED, anchor="middle")
        s.rect(x, cy, cw, ch, fill=PANEL, stroke=color, sw=2, rx=10)
        s.rect(x, cy, cw, 8, fill=color, rx=4)
        s.rect(x, cy + 4, cw, 5, fill=color)
        s.text(x + cw / 2, cy + 40, fam, size=14, weight="700", fill=color, anchor="middle")
        s.text(x + cw / 2, cy + 62, note, size=10.5, fill=INK, anchor="middle")
        centers.append((x, x + cw, cy + ch / 2))

    for i in range(n - 1):
        _, xe, yc = centers[i]
        xs = centers[i + 1][0]
        s.arrow(xe + 4, yc, xs - 4, yc, color=MUTED, sw=2, head=8)

    # Retask loop: COMMAND back to Sensors.
    yloop = cy + ch + 42
    x_cmd = (centers[-1][0] + centers[-1][1]) / 2
    x_sen = (centers[0][0] + centers[0][1]) / 2
    red = FAMILY["COMMAND_EVENT"]
    s.line(x_cmd, cy + ch, x_cmd, yloop, stroke=red, sw=2)
    s.line(x_cmd, yloop, x_sen, yloop, stroke=red, sw=2)
    s.arrow(x_sen, yloop, x_sen, cy + ch + 2, color=red, sw=2, head=8)
    s.text((x_cmd + x_sen) / 2, yloop - 8,
           "retask loop: COMMAND_EVENT -> deconfliction -> new collection", size=11, fill=red, anchor="middle")

    sy = yloop + 30
    s.rect(26, sy, 948, 26, fill="#eef2f6", stroke=PANEL_STROKE, sw=1, rx=8)
    s.text(36, sy + 17, "SYSTEM_EVENT - timing, link, validation, and TASK_ACK status run across every stage",
           size=11.5, fill=MUTED)
    fy = sy + 50
    s.text(26, fy, "Profiles:  H high-fidelity  |  M moderate  |  L constrained tactical", size=11.5, fill=INK)
    s.text(26, fy + 18, "Encodings:  JSON  |  CBOR  |  compact CBOR  |  protobuf   (all decode to canonical JSON)",
           size=11.5, fill=INK)
    s.save(IMG_DIR / "c1-zmeta-at-a-glance.svg")
    print("  wrote c1-zmeta-at-a-glance.svg")


# --------------------------------------------------------------------------- #
# Data helpers for the D-series (ontology reference) figures
# --------------------------------------------------------------------------- #
def _count_after_marker(path: Path, marker: str, pattern: str) -> Dict[str, int]:
    """Count regex group(1) values inside the block opened by the marker line.

    The scan stops at the next top-level key so a sibling block added after the
    marker cannot inflate the counts, and the result is cross-checked against
    the number of list records in the same block so an indentation reformat
    fails loudly instead of rendering zeros.
    """
    counts: Dict[str, int] = {}
    records = 0
    active = False
    rx = re.compile(pattern)
    for line in path.read_text(encoding="utf-8").splitlines():
        if not active:
            if line.strip() == marker:
                active = True
            continue
        if line and not line[0].isspace():
            break
        if re.match(r"^  - ", line):
            records += 1
        m = rx.match(line)
        if m:
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    if sum(counts.values()) != records:
        raise ValueError(
            f"{path.name}: {records} records under '{marker}' but "
            f"{sum(counts.values())} status lines matched; layout drifted"
        )
    return counts


def _schema_stage_rules() -> Dict[str, Dict[str, str]]:
    """Read confidence/lineage posture per event_type from the v1.0 schema's allOf arms."""
    schema = json.loads((ROOT / "schema" / "zmeta-event-1.0.schema.json").read_text(encoding="utf-8"))
    rules: Dict[str, Dict[str, str]] = {}
    for arm in schema.get("allOf", []):
        if not isinstance(arm, dict) or "if" not in arm or "then" not in arm:
            continue
        try:
            etype = arm["if"]["properties"]["event"]["properties"]["event_type"]["const"]
        except (KeyError, TypeError):
            continue
        then = arm["then"]
        required = then.get("required", [])
        props = then.get("properties", {})
        confidence = "required" if "confidence" in required else (
            "prohibited" if props.get("confidence") is False else "optional")
        lineage = "required" if "lineage" in required else "optional"
        rules[etype] = {"confidence": confidence, "lineage": lineage}
    return rules


def _lineage_parent_map() -> Dict[str, List[str]]:
    """Parse allowed_parent_event_types from policy/lineage.yaml without a YAML dependency."""
    text = (ROOT / "policy" / "lineage.yaml").read_text(encoding="utf-8")
    parents: Dict[str, List[str]] = {}
    current: Optional[str] = None
    active = False
    for line in text.splitlines():
        if line.strip() == "allowed_parent_event_types:":
            active = True
            continue
        if not active:
            continue
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^    ([A-Z_]+):\s*$", line)
        if m:
            current = m.group(1)
            parents[current] = []
            continue
        m = re.match(r"^      - ([A-Z_]+)\s*$", line)
        if m and current:
            parents[current].append(m.group(1))
            continue
        if len(line) - len(line.lstrip()) <= 2:
            break
    return parents


def _external_promotion_mode() -> str:
    """Read the global external_state_promotion.mode from policy/producer-authority.yaml.

    Only the top-level block (2-space indent) is read; the scan stops when the
    block ends so a per-producer promotion block cannot supply the value.
    """
    active = False
    for line in (ROOT / "policy" / "producer-authority.yaml").read_text(encoding="utf-8").splitlines():
        if line == "  external_state_promotion:":
            active = True
            continue
        if active:
            m = re.match(r"^\s+mode:\s*(\w+)\s*$", line)
            if m:
                return m.group(1)
            if line.strip() and not line.lstrip().startswith("#") and len(line) - len(line.lstrip()) <= 2:
                break
    return "unknown"


def _short_family(fam: str) -> str:
    return fam.replace("_EVENT", "")


# --------------------------------------------------------------------------- #
# D1 - Authority stack
# --------------------------------------------------------------------------- #
def figure_authority_stack() -> None:
    # The six tiers mirror docs/zmeta_change_governance.md "Authority Stack".
    tiers = [
        ("1", "Semantic contract", "spec/semantics-contract.md", "normative meaning; v1.0 locked", FAMILY["COMMAND_EVENT"]),
        ("2", "Canonical schemas", "schema/*.schema.json", "structural enforcement", FAMILY["OBSERVATION_EVENT"]),
        ("3", "Policy YAML", "policy/*.yaml", "runtime enforcement, tunable", FAMILY["FUSION_EVENT"]),
        ("4", "Governance artifacts", "extension registry, conformance manifest, catalogs, release manifest", "governance records", FAMILY["INFERENCE_EVENT"]),
        ("5", "Validators and tests", "tools/*, gateway/tests/*", "the checking machinery", FAMILY["STATE_EVENT"]),
        ("6", "README, examples, adapters, docs", "reference and advisory surfaces", "explain, never redefine", MUTED),
    ]
    row_h = 64
    top = 96
    s = Svg(1000, top + row_h * len(tiers) + 66, "ZMeta authority stack")
    s.text(26, 34, "The authority stack", size=21, weight="700")
    s.text(26, 56, "Conflict resolution order (docs/zmeta_change_governance.md). Lower tiers must preserve higher ones.",
           size=13, fill=MUTED)

    w = 700
    for i, (num, name, paths, role, color) in enumerate(tiers):
        y = top + i * row_h
        inset = i * 18
        s.rect(26 + inset, y, w - inset, row_h - 10, fill=PANEL, stroke=color, sw=2, rx=10)
        s.circle(52 + inset, y + (row_h - 10) / 2, 13, fill=color)
        s.text(52 + inset, y + (row_h - 10) / 2 + 5, num, size=14, weight="700", fill="#ffffff", anchor="middle")
        s.text(76 + inset, y + 22, name, size=14.5, weight="700")
        s.text(76 + inset, y + 40, paths, size=11.5, family=MONO, fill=MUTED)
        s.text(745, y + 31, role, size=11.5, fill=INK)

    ay = top + 6
    by = top + row_h * len(tiers) - 16
    s.line(992, ay, 992, by, stroke=MUTED, sw=1.6)
    s.arrow(992, ay + 12, 992, ay, color=MUTED, sw=1.6, head=7)
    s.text(986, (ay + by) / 2, "authority", size=10.5, fill=MUTED, anchor="end")

    s.text(26, top + row_h * len(tiers) + 26,
           "A rule can be normative and unenforced, or enforced from an advisory origin; the tiers say who wins,",
           size=12, fill=MUTED)
    s.text(26, top + row_h * len(tiers) + 44,
           "not who checks. Enforcement lives in tier 5 and in the schema arms of tier 2.", size=12, fill=MUTED)
    s.save(IMG_DIR / "d1-authority-stack.svg")
    print("  wrote d1-authority-stack.svg")


# --------------------------------------------------------------------------- #
# D2 - Promotion chain with per-stage requirements
# --------------------------------------------------------------------------- #
def figure_promotion_chain() -> None:
    stage_rules = _schema_stage_rules()
    parent_map = _lineage_parent_map()
    promo_mode = _external_promotion_mode()

    chain = ["OBSERVATION_EVENT", "INFERENCE_EVENT", "FUSION_EVENT", "STATE_EVENT"]
    glosses = {
        "OBSERVATION_EVENT": "measured fact",
        "INFERENCE_EVENT": "analytic claim",
        "FUSION_EVENT": "track identity",
        "STATE_EVENT": "operator belief",
    }
    s = Svg(1000, 470, "ZMeta promotion chain with per-stage requirements")
    s.text(26, 34, "Promotion is earned, stage by stage", size=21, weight="700")
    s.text(26, 56, "Requirement chips are read from the v1.0 schema arms and the policy pack at generation time.",
           size=13, fill=MUTED)

    box_w, box_h = 216, 196
    gap = (1000 - 52 - box_w * 4) / 3
    y = 96
    for i, fam in enumerate(chain):
        x = 26 + i * (box_w + gap)
        color = FAMILY[fam]
        s.rect(x, y, box_w, box_h, fill=PANEL, stroke=color, sw=2, rx=10)
        s.rect(x, y, box_w, 8, fill=color, rx=4)
        s.rect(x, y + 4, box_w, 5, fill=color)
        s.text(x + 12, y + 30, _short_family(fam), size=15, weight="700", fill=color)
        s.text(x + 12, y + 48, glosses[fam], size=11.5, fill=MUTED)
        rules = stage_rules.get(fam, {})
        chips = [
            ("confidence " + rules.get("confidence", "?"),
             FAMILY["COMMAND_EVENT"] if rules.get("confidence") == "prohibited" else FAMILY["FUSION_EVENT"]),
            ("lineage " + rules.get("lineage", "?"),
             FAMILY["FUSION_EVENT"] if rules.get("lineage") == "required" else MUTED),
        ]
        allowed_parents = parent_map.get(fam)
        if allowed_parents:
            chips.append(("parents: " + ", ".join(_short_family(p) for p in allowed_parents), MUTED))
        elif fam == "OBSERVATION_EVENT":
            chips.append(("root: no parents needed", MUTED))
        cy = y + 66
        for label, color2 in chips:
            lines = [label]
            if len(label) > 28:
                words = label.split()
                lines = []
                cur = ""
                for wd in words:
                    if cur and len(cur) + len(wd) + 1 > 28:
                        lines.append(cur)
                        cur = wd
                    else:
                        cur = f"{cur} {wd}".strip()
                if cur:
                    lines.append(cur)
            chip_h = 14 + 14 * len(lines)
            s.rect(x + 12, cy, box_w - 24, chip_h, fill="#ffffff", stroke=color2, sw=1.4, rx=7)
            ty = cy + 18
            for ln in lines:
                s.text(x + 22, ty, ln, size=11, family=MONO, fill=INK)
                ty += 14
            cy += chip_h + 8
        if i < 3:
            s.arrow(x + box_w + 6, y + box_h / 2, x + box_w + gap - 6, y + box_h / 2, color=MUTED, sw=2.2, head=9)
            s.text(x + box_w + gap / 2, y + box_h / 2 - 10, "derive", size=10.5, fill=MUTED, anchor="middle")

    ext_y = y + box_h + 46
    ext_x = 26
    s.rect(ext_x, ext_y, 380, 58, fill=PANEL, stroke=FAMILY["COMMAND_EVENT"], sw=2, rx=10, dash="6 4")
    s.text(ext_x + 12, ext_y + 24, "External track (CoT / JREAP / MAVLink / SAPIENT)", size=12, weight="700")
    s.text(ext_x + 12, ext_y + 43, f"external_state_promotion: mode {promo_mode}; evidence required",
           size=11, family=MONO, fill=FAMILY["COMMAND_EVENT"])
    state_x = 26 + 3 * (box_w + gap)
    s.arrow(ext_x + 380, ext_y + 29, state_x + box_w / 2, y + box_h + 6, color=FAMILY["COMMAND_EVENT"], sw=2, head=9, dash="6 4")
    s.text(ext_x + 400, ext_y + 52,
           "promotion gate: new event_id, policy evidence, loop check", size=10.5,
           fill=FAMILY["COMMAND_EVENT"], anchor="start")

    s.text(26, ext_y + 92, "COMMAND_EVENT and SYSTEM_EVENT sit beside this chain: commands cite it as evidence and are",
           size=12, fill=MUTED)
    s.text(26, ext_y + 110, "deconflicted out of band; system events carry the health and diagnostics of every stage.",
           size=12, fill=MUTED)
    s.save(IMG_DIR / "d2-promotion-chain.svg")
    print("  wrote d2-promotion-chain.svg  stages=" + str(len(chain)) + " schema_arms=" + str(len(stage_rules)))


# --------------------------------------------------------------------------- #
# D3 - What is true today (counts read from the manifests)
# --------------------------------------------------------------------------- #
def figure_true_today() -> None:
    dispatcher = json.loads((ROOT / "schema" / "zmeta-event.schema.json").read_text(encoding="utf-8"))
    branches = []
    for arm in dispatcher.get("oneOf", []):
        ref = arm.get("$ref", "")
        m = re.search(r"zmeta-event-([0-9.]+)\.schema\.json", ref)
        if m:
            branches.append(m.group(1))

    class_counts = _count_after_marker(
        ROOT / "conformance" / "conformance_classes.yaml", "class_records:", r"^    status: (\w+)\s*$")
    registry_counts = _count_after_marker(
        ROOT / "spec" / "extension-registry.yaml", "entries:", r"^    status: (\w+)\s*$")

    codes_text = (ROOT / "policy" / "violation-codes.yaml").read_text(encoding="utf-8")
    code_total = len(re.findall(r"^\s*- code: ", codes_text, re.M))
    warn_total = len(re.findall(r"^\s*severity: warn\s*$", codes_text, re.M))

    ingress = sorted(
        p.name for p in (ROOT / "adapters" / "ingress").iterdir()
        if p.is_dir() and p.name not in ("__pycache__", "template"))
    egress = sorted(p.name for p in (ROOT / "adapters" / "egress").iterdir()
                    if p.is_dir() and p.name != "__pycache__")
    projector = sorted(p.name for p in (ROOT / "adapters" / "projector").iterdir()
                       if p.is_dir() and p.name != "__pycache__")

    roadmap_text = (ROOT / "spec" / "future-branch-roadmap.yaml").read_text(encoding="utf-8")
    candidates_block = roadmap_text.split("\ncandidates:\n", 1)[1].split("\nrejected_or_deferred:\n", 1)[0]
    decisions_block = roadmap_text.split("\nrejected_or_deferred:\n", 1)[1]
    roadmap_candidates = len(re.findall(r"^  - id: ", candidates_block, re.M))
    roadmap_decisions = len(re.findall(r"^  - id: ", decisions_block, re.M))

    release = "unknown"
    for line in (ROOT / "release" / "zmeta-release-manifest.yaml").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^release_id:\s*\"?([\w.\-]+)\"?", line)
        if m:
            release = m.group(1)
            break

    def fmt_counts(counts: Dict[str, int], order: List[str]) -> str:
        parts = [f"{counts[k]} {k}" for k in order if k in counts]
        parts += [f"{v} {k}" for k, v in sorted(counts.items()) if k not in order]
        return ", ".join(parts)

    rows = [
        ("Release", release, "release/zmeta-release-manifest.yaml"),
        ("Version branches", " and ".join(branches) + "  (1.0 locked, 1.1.0 experimental)", "schema/zmeta-event.schema.json"),
        ("Conformance classes", f"{sum(class_counts.values())} defined: " + fmt_counts(class_counts, ["implemented", "future", "planned", "reserved"]), "conformance/conformance_classes.yaml"),
        ("Registry entries", f"{sum(registry_counts.values())} recorded: " + fmt_counts(registry_counts, ["reserved", "experimental", "proposed", "adopted", "rejected"]), "spec/extension-registry.yaml"),
        ("Violation codes", f"{code_total} governed ({warn_total} warn, {code_total - warn_total} fail)", "policy/violation-codes.yaml"),
        ("Ingress adapters", f"{len(ingress)} shipped (plus the authoring template)", "adapters/ingress/"),
        ("Egress adapters", f"{len(egress)} shipped; projectors: {len(projector)}", "adapters/egress/, adapters/projector/"),
        ("Roadmap candidates", f"{roadmap_candidates} candidates, {roadmap_decisions} durable exclusions; none valid vocabulary today", "spec/future-branch-roadmap.yaml"),
    ]

    row_h = 46
    top = 96
    s = Svg(1000, top + row_h * len(rows) + 60, "What exists today, counted from the manifests")
    s.text(26, 34, "What is true today", size=21, weight="700")
    s.text(26, 56, "Every count on this card is read from the named machine-readable source at generation time.",
           size=13, fill=MUTED)
    for i, (label, value, src) in enumerate(rows):
        ry = top + i * row_h
        if i % 2 == 0:
            s.rect(26, ry - 14, 948, row_h - 6, fill=PANEL, rx=8)
        s.text(40, ry + 8, label, size=13, weight="700")
        s.text(240, ry + 8, value, size=12.5, family=MONO, fill=INK)
        s.text(966, ry + 24, src, size=9, family=MONO, fill=MUTED, anchor="end")
    s.text(26, top + row_h * len(rows) + 26,
           "Regenerate with python docs/diagrams/generate_figures.py after any release; stale counts are a defect.",
           size=12, fill=MUTED)
    s.save(IMG_DIR / "d3-true-today.svg")
    print(
        "  wrote d3-true-today.svg  classes=" + str(sum(class_counts.values()))
        + " registry=" + str(sum(registry_counts.values()))
        + " codes=" + str(code_total)
    )


# --------------------------------------------------------------------------- #
# E-series: the case for ZMeta, measured from the repo
# --------------------------------------------------------------------------- #
INGRESS_DISPLAY = {
    "adsb": "ADS-B", "ais": "AIS", "bladerf": "bladeRF EW", "cot": "CoT",
    "eo-cv": "EO-CV", "example-vendor": "Example-vendor", "jreap": "JREAP",
    "klv": "KLV", "kraken": "KrakenSDR", "mavlink": "MAVLink", "moth": "Moth",
    "sapient": "SAPIENT", "signalhunter": "SignalHunter",
}
# Directory -> projection label, pinned so a renamed or added egress directory
# fails loudly instead of shipping a stale label.
EGRESS_DISPLAY = {
    "cot": "CoT", "mavlink": "MissionIntent", "jreap": "JREAP",
    "klv": "KLV", "sapient": "SAPIENT", "asterix": "ASTERIX CAT062",
    "tak_protocol": "TAK Protocol",
}
EGRESS_ORDER = ["cot", "tak_protocol", "mavlink", "jreap", "klv", "sapient", "asterix"]


def _adapter_dirs(kind: str) -> List[str]:
    return sorted(
        p.name for p in (ROOT / "adapters" / kind).iterdir()
        if p.is_dir() and p.name not in ("__pycache__", "template"))


def _ingress_names() -> List[str]:
    dirs = _adapter_dirs("ingress")
    unknown = [d for d in dirs if d not in INGRESS_DISPLAY]
    if unknown:
        raise ValueError(f"ingress dirs missing a display label: {unknown}")
    return [INGRESS_DISPLAY[d] for d in dirs]


def figure_adapt_once() -> None:
    sources = _ingress_names()
    egress_dirs = _adapter_dirs("egress")
    if set(egress_dirs) != set(EGRESS_DISPLAY):
        raise ValueError(f"egress dirs {egress_dirs} != pinned labels {sorted(EGRESS_DISPLAY)}")
    outputs = [EGRESS_DISPLAY[d] for d in EGRESS_ORDER]
    n, m = len(sources), len(egress_dirs)

    s = Svg(1000, 600, "Point-to-point bridges versus adapt-once through ZMeta")
    s.text(26, 34, "Adapt once, interoperate with everything ZMeta maps", size=21, weight="700")
    s.text(26, 56, f"This repository ships {n} ingress adapters and {m} egress projections; the counts below are those.",
           size=13, fill=MUTED)

    panel_y, panel_h = 84, 430
    src_top, src_gap = panel_y + 46, (panel_h - 80) / (n - 1)
    out_gap = (panel_h - 80) / (len(outputs) - 1)

    def draw_panel(px: float, hub: bool) -> None:
        s.rect(px, panel_y, 460, panel_h, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
        title = "Through ZMeta: adapt once" if hub else "Without a shared model"
        s.text(px + 16, panel_y + 26, title, size=14.5, weight="700")
        sx, ox = px + 118, px + 350
        src_pts = [(sx, src_top + i * src_gap) for i in range(n)]
        out_pts = [(ox, src_top + j * out_gap) for j in range(len(outputs))]
        if hub:
            hx, hy = px + 234, panel_y + 46 + (panel_h - 80) / 2
            for (x, y) in src_pts:
                s.line(x + 6, y, hx - 30, hy, stroke=FAMILY["OBSERVATION_EVENT"], sw=1.1)
            for (x, y) in out_pts:
                s.line(hx + 30, hy, x - 6, y, stroke=FAMILY["STATE_EVENT"], sw=1.1)
            s.circle(hx, hy, 30, fill=FAMILY["FUSION_EVENT"])
            s.text(hx, hy - 2, "ZMeta", size=12, weight="700", fill="#ffffff", anchor="middle")
            s.text(hx, hy + 12, "canonical", size=8.5, fill="#ffffff", anchor="middle")
        else:
            for (x1, y1) in src_pts:
                for (x2, y2) in out_pts:
                    s.line(x1 + 6, y1, x2 - 6, y2, stroke="#c47f2a", sw=0.55)
        for i, (x, y) in enumerate(src_pts):
            s.circle(x, y, 4, fill=FAMILY["OBSERVATION_EVENT"])
            s.text(x - 10, y + 3, sources[i], size=9.5, family=MONO, fill=INK, anchor="end")
        for j, (x, y) in enumerate(out_pts):
            s.circle(x, y, 4, fill=FAMILY["STATE_EVENT"])
            s.text(x + 10, y + 3, outputs[j], size=9.5, family=MONO, fill=INK)
        count = f"{n} x {m} = {n * m} bespoke bridges" if not hub else f"{n} + {m} = {n + m} adapters, one semantic model"
        color = FAMILY["COMMAND_EVENT"] if not hub else FAMILY["FUSION_EVENT"]
        s.text(px + 16, panel_y + panel_h - 14, count, size=13.5, weight="700", fill=color)

    draw_panel(26, hub=False)
    draw_panel(514, hub=True)
    s.text(26, panel_y + panel_h + 32,
           "Each bridge re-decides meaning: units, timestamps, identity, confidence. The canonical model decides once,",
           size=12, fill=MUTED)
    s.text(26, panel_y + panel_h + 50,
           "and a new source costs one adapter instead of one bridge per consumer.", size=12, fill=MUTED)
    s.save(IMG_DIR / "e1-adapt-once.svg")
    print(f"  wrote e1-adapt-once.svg  sources={n} outputs={m}")


def figure_translation_pipeline() -> None:
    events = load_jsonl("zmeta-profile-H-examples.jsonl")
    obs = next(e for e in events if event_type(e) == "OBSERVATION_EVENT")
    obs_sizes = encoding_sizes(obs)

    s = Svg(1000, 470, "Normalization and translation pipeline")
    s.text(26, 34, "Normalize once at the boundary, project everywhere", size=21, weight="700")
    s.text(26, 56, "Structure is authoritative and projections are lossy by declaration, never silently.",
           size=13, fill=MUTED)

    col_y, col_h = 92, 270
    # Column 1: native inputs
    x1, w1 = 26, 208
    s.rect(x1, col_y, w1, col_h, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    s.text(x1 + 12, col_y + 24, "Native inputs", size=13.5, weight="700")
    native = ["MAVLink v2 telemetry", "KrakenSDR DOA CSV", "dump1090 aircraft.json",
              "AIS position reports", "SAPIENT protobuf-JSON", "CoT XML tracks"]
    ny = col_y + 46
    for label in native:
        s.rect(x1 + 12, ny, w1 - 24, 26, fill="#ffffff", stroke=PANEL_STROKE, sw=1, rx=6)
        s.text(x1 + 20, ny + 17, label, size=10, family=MONO, fill=INK)
        ny += 33
    s.text(x1 + 12, col_y + col_h - 12, "each speaks its own dialect", size=10.5, fill=MUTED)

    # Column 2: the boundary obligations
    x2, w2 = 286, 220
    s.rect(x2, col_y, w2, col_h, fill=PANEL, stroke=FAMILY["FUSION_EVENT"], sw=2, rx=10)
    s.text(x2 + 12, col_y + 24, "Adapter boundary", size=13.5, weight="700", fill=FAMILY["FUSION_EVENT"])
    duties = ["UTC-Z timestamps", "explicit units", "UUIDv7 identity", "lineage transform",
              "timing-quality fallback", "promotion evidence", "family separation"]
    dy = col_y + 46
    for d in duties:
        s.circle(x2 + 20, dy - 4, 3, fill=FAMILY["FUSION_EVENT"])
        s.text(x2 + 32, dy, d, size=11.5, fill=INK)
        dy += 26
    s.text(x2 + 12, col_y + col_h - 12, "obligations checked by the harness", size=10.5, fill=MUTED)

    # Column 3: canonical event (from the real H example)
    x3, w3 = 556, 190
    s.rect(x3, col_y, w3, col_h, fill=PANEL, stroke=FAMILY["OBSERVATION_EVENT"], sw=2, rx=10)
    s.text(x3 + 12, col_y + 24, "Canonical event", size=13.5, weight="700", fill=FAMILY["OBSERVATION_EVENT"])
    keys = ["zmeta_version", "event", "source", "payload", "confidence*", "lineage", "profile"]
    key_colors = ["#3a7ca5", FAMILY["INFERENCE_EVENT"], "#2e8b6f", "#c47f2a", "#b5483d", "#7a5ea8", "#6b7785"]
    ky = col_y + 46
    for k, c in zip(keys, key_colors):
        s.rect(x3 + 12, ky - 12, 10, 10, fill=c, rx=2)
        s.text(x3 + 30, ky - 3, k, size=11.5, family=MONO, fill=INK)
        ky += 26
    s.text(x3 + 12, col_y + col_h - 30, "* required or prohibited", size=9.5, fill=MUTED)
    s.text(x3 + 12, col_y + col_h - 16, "  per event family", size=9.5, fill=MUTED)

    # Column 4: projections
    x4, w4 = 796, 178
    s.rect(x4, col_y, w4, col_h, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    s.text(x4 + 12, col_y + 24, "Projections out", size=13.5, weight="700")
    proj = [("CoT to TAK", "display"), ("JREAP track JSON", "loss register"),
            ("KLV tag dict", "sensor metadata"), ("MissionIntent", "deconfliction"),
            ("SAPIENT", "counter-UAS")]
    py = col_y + 46
    for name, note in proj:
        s.text(x4 + 12, py, name, size=11, family=MONO, fill=INK)
        s.text(x4 + 12, py + 12, note, size=9, fill=MUTED)
        py += 32
    s.text(x4 + 12, py + 4, "wire encodings differ:", size=9.5, fill=MUTED)
    s.text(x4 + 12, py + 17, "they decode value-identically", size=9.5, fill=MUTED)
    s.text(x4 + 12, col_y + col_h - 12, "lossy by declaration", size=10.5, fill=MUTED)

    ac = col_y + col_h / 2
    s.arrow(x1 + w1 + 4, ac, x2 - 4, ac, color=MUTED, sw=2.2, head=9)
    s.text((x1 + w1 + x2) / 2, col_y - 8, "adapt once", size=10, fill=MUTED, anchor="middle")
    s.arrow(x2 + w2 + 4, ac, x3 - 4, ac, color=MUTED, sw=2.2, head=9)
    s.arrow(x3 + w3 + 4, ac, x4 - 4, ac, color=MUTED, sw=2.2, head=9)
    s.text((x3 + w3 + x4) / 2, col_y - 8, "project many", size=10, fill=MUTED, anchor="middle")

    sizes_line = "  |  ".join(f"{k} {v} B" for k, v in obs_sizes.items() if v is not None)
    s.text(26, col_y + col_h + 40,
           "The canonical event stays the source of truth, linked to raw artifacts through lineage; a re-imported",
           size=12, fill=MUTED)
    s.text(26, col_y + col_h + 58,
           "projection is never equal to the original. The same H-profile RF observation measured on the wire:",
           size=12, fill=MUTED)
    s.text(26, col_y + col_h + 80, sizes_line, size=12.5, family=MONO, fill=INK)
    s.save(IMG_DIR / "e2-translation-pipeline.svg")
    print("  wrote e2-translation-pipeline.svg  " + sizes_line)


def figure_wire_matrix() -> None:
    specs = [
        {"key": "h_obs", "file": "zmeta-profile-H-examples.jsonl", "etype": "OBSERVATION_EVENT",
         "head": "Profile H", "sub": "RF observation"},
        {"key": "h_state", "file": "zmeta-profile-H-examples.jsonl", "etype": "STATE_EVENT",
         "head": "Profile H", "sub": "track state"},
        {"key": "l_state", "file": "zmeta-profile-L-examples.jsonl", "etype": "STATE_EVENT",
         "head": "Profile L", "sub": "track state"},
    ]
    rows: Dict[str, Dict[str, Optional[int]]] = {}
    for spec in specs:
        ev = next(e for e in load_jsonl(spec["file"]) if event_type(e) == spec["etype"])
        rows[spec["key"]] = encoding_sizes(ev)

    order = ["JSON", "CBOR", "Compact", "Protobuf"]
    colors = {"JSON": "#3a7ca5", "CBOR": "#2e8b6f", "Compact": "#c47f2a", "Protobuf": "#7a5ea8"}
    max_v = max(v for sizes in rows.values() for v in sizes.values() if v is not None)

    row_h, bar_h, top = 86, 14, 118
    s = Svg(1000, top + row_h * len(specs) + 114, "Measured wire size across encodings and profiles")
    s.text(26, 34, "What honesty costs on the wire, measured", size=21, weight="700")
    s.text(26, 56, "Shipped example events from this repo, encoded with the repo encoders at generation time.",
           size=13, fill=MUTED)
    lx = 26
    for name in order:
        s.rect(lx, 74, 12, 12, fill=colors[name], rx=3)
        s.text(lx + 18, 84, name, size=11.5, fill=INK)
        lx += 30 + 8.2 * len(name)

    chart_x, chart_w = 300, 620
    for i, spec in enumerate(specs):
        sizes = rows[spec["key"]]
        ry = top + i * row_h
        s.text(26, ry + 8, spec["head"], size=13.5, weight="700")
        s.text(26, ry + 26, spec["sub"], size=11.5, fill=MUTED)
        by = ry - 6
        for name in order:
            v = sizes.get(name)
            if v is None:
                s.text(chart_x, by + bar_h - 3, "refused (fail closed)", size=10.5, family=MONO, fill=FAMILY["COMMAND_EVENT"])
            else:
                bw = (v / max_v) * chart_w
                s.rect(chart_x, by, bw, bar_h, fill=colors[name], rx=3)
                s.text(chart_x + bw + 8, by + bar_h - 3, f"{v} B", size=10.5, family=MONO, fill=INK)
            by += bar_h + 4
        if i < len(specs) - 1:
            s.line(26, ry + row_h - 16, 974, ry + row_h - 16, stroke=GRID, sw=1)

    h_json = rows["h_state"].get("JSON")
    l_compact = rows["l_state"].get("Compact")
    cy = top + row_h * len(specs) + 6
    if h_json and l_compact:
        pct = round((1 - l_compact / h_json) * 100)
        s.text(26, cy,
               f"The Profile H track-state example costs {h_json} B as JSON; the Profile L track-state example",
               size=12.5, fill=INK)
        s.text(26, cy + 18,
               f"costs {l_compact} B as a compact packet, {pct}% less wire. The two are different example tracks:",
               size=12.5, fill=INK)
        s.text(26, cy + 36,
               "the Profile L example omits per-event timing quality and relies on periodic TIME_STATUS packets",
               size=12.5, fill=INK)
        s.text(26, cy + 54,
               "not shown here. Every packet still decodes to a canonical event that passes the same validation.",
               size=12.5, fill=INK)
    s.save(IMG_DIR / "e3-wire-matrix.svg")
    print(f"  wrote e3-wire-matrix.svg  H_json={h_json} L_compact={l_compact}")


def figure_proof_surface() -> None:
    def nlines(rel: str) -> int:
        return sum(1 for ln in (ROOT / rel).read_text(encoding="utf-8").splitlines()
                   if ln.strip() and not ln.strip().startswith("#"))

    fail_suites = [
        ("schema/policy must-fail", "conformance/must-fail.jsonl"),
        ("bad-event corpus", "conformance/bad-events/must-fail.jsonl"),
        ("compact decode negatives", "conformance/encoding-negative/compact-must-fail.jsonl"),
        ("protobuf decode negatives", "conformance/encoding-negative/protobuf-must-fail.jsonl"),
        ("gateway CLI negatives", "conformance/encoding-negative/gateway-must-fail.jsonl"),
        ("projection must-fail", "conformance/profile-projection/must-fail.jsonl"),
        ("precision must-fail", "conformance/profile-precision/must-fail.jsonl"),
    ]
    pass_suites = [
        ("schema/policy must-pass", "conformance/must-pass.jsonl"),
        ("projection must-pass", "conformance/profile-projection/must-pass.jsonl"),
        ("precision must-pass", "conformance/profile-precision/must-pass.jsonl"),
        ("adapter harness", "conformance/adapter-harness/must-pass.jsonl"),
    ]
    fails = [(name, nlines(rel)) for name, rel in fail_suites]
    passes = [(name, nlines(rel)) for name, rel in pass_suites]
    fail_total = sum(v for _, v in fails)
    pass_total = sum(v for _, v in passes)

    manifest_path = ROOT / "conformance" / "conformance_classes.yaml"
    class_counts = _count_after_marker(manifest_path, "class_records:", r"^    status: (\w+)\s*$")
    classes_total = sum(class_counts.values())
    implemented = class_counts.get("implemented", 0)
    non_claimable_statuses = _count_after_marker(
        manifest_path, "non_claimable_statuses:", r"^  - (\w+)\s*$")
    if not non_claimable_statuses:
        raise ValueError("non_claimable_statuses not found in the conformance manifest")
    non_claimable = sum(class_counts.get(status, 0) for status in non_claimable_statuses)

    gate_text = (ROOT / "tools" / "validate_conformance.py").read_text(encoding="utf-8")
    m = re.search(r"KERNEL_GATE_CHECKS = \((.*?)\n\)", gate_text, re.S)
    if not m:
        raise ValueError("KERNEL_GATE_CHECKS tuple not found in tools/validate_conformance.py")
    gate_checks = len(re.findall(r'^\s*"\w+",\s*$', m.group(1), re.M))
    if gate_checks == 0:
        raise ValueError("KERNEL_GATE_CHECKS parsed to zero entries")

    s = Svg(1000, 560, "The conformance proof surface, counted from the fixture suites")
    s.text(26, 34, "Conformance you can run yourself", size=21, weight="700")
    s.text(26, 56, "Every count below is read from the fixture files and the gate definition at generation time.",
           size=13, fill=MUTED)

    tiles = [
        (str(fail_total), "vectors that must be caught", "schema, policy, encoding, projection", FAMILY["COMMAND_EVENT"]),
        (str(pass_total), "fixtures that MUST PASS", "including the shared adapter harness", FAMILY["FUSION_EVENT"]),
        (f"{classes_total}", "conformance classes", f"{implemented} implemented, {non_claimable} non-claimable", FAMILY["OBSERVATION_EVENT"]),
        (str(gate_checks), "checks in the kernel gate", "one flag, run on every CI push", FAMILY["INFERENCE_EVENT"]),
    ]
    tx, tw = 26, 232
    for i, (big, label, sub, color) in enumerate(tiles):
        x = tx + i * (tw + 6)
        s.rect(x, 80, tw, 108, fill=PANEL, stroke=color, sw=2, rx=10)
        s.text(x + 16, 134, big, size=38, weight="700", fill=color)
        s.text(x + 16, 156, label, size=12, weight="700", fill=INK)
        s.text(x + 16, 174, sub, size=10.5, fill=MUTED)

    s.text(26, 226, "Where the must-fail vectors live", size=14, weight="700")
    bx, bw_max, by = 300, 560, 244
    fmax = max(v for _, v in fails)
    for name, v in fails:
        s.text(288, by + 11, name, size=11.5, fill=INK, anchor="end")
        bw = (v / fmax) * bw_max
        s.rect(bx, by, bw, 15, fill=FAMILY["COMMAND_EVENT"], rx=3)
        s.text(bx + bw + 8, by + 12, str(v), size=11, family=MONO, fill=INK)
        by += 25

    by += 14
    s.text(26, by, "What a claim is", size=14, weight="700")
    claim_lines = [
        "A conformance claim is an attestation: required fields, the full dependency closure,",
        "and a recorded pass for every required command of every claimed class. The validator",
        "refuses claims against non-claimable classes, unknown classes, and missing closure.",
        "It does not execute the tests; anyone can independently rerun the commands a claim names.",
    ]
    ly = by + 22
    for ln in claim_lines:
        s.text(26, ly, ln, size=12.5, fill=INK)
        ly += 19
    s.save(IMG_DIR / "e4-proof-surface.svg")
    print(f"  wrote e4-proof-surface.svg  must_fail={fail_total} must_pass={pass_total} classes={classes_total} gate={gate_checks}")


# --------------------------------------------------------------------------- #
# F-series: seeing the layer
# --------------------------------------------------------------------------- #
def _event_family_count() -> int:
    schema = json.loads((ROOT / "schema" / "zmeta-event-1.0.schema.json").read_text(encoding="utf-8"))
    enum = schema["$defs"]["event"]["properties"]["event_type"]["enum"]
    return len(enum)


def figure_thin_waist() -> None:
    sources = _ingress_names()
    egress_dirs = _adapter_dirs("egress")
    if set(egress_dirs) != set(EGRESS_DISPLAY):
        raise ValueError(f"egress dirs {egress_dirs} != pinned labels {sorted(EGRESS_DISPLAY)}")
    if set(EGRESS_ORDER) != set(EGRESS_DISPLAY):
        raise ValueError("EGRESS_ORDER and EGRESS_DISPLAY disagree")
    projections = [EGRESS_DISPLAY[d] for d in EGRESS_ORDER]
    families = _event_family_count()
    consumers = ["COP / map client", "TAK / ATAK", "fusion service", "GCS workflow",
                 "analytics", "AAR / replay store"]

    s = Svg(1000, 660, "The thin waist: replaceable products above and below one locked contract")
    s.text(26, 34, "One agreement, many replaceable parts", size=21, weight="700")
    s.text(26, 56, "Products above and below the waist are replaceable. The waist is the agreement that persists.",
           size=13, fill=MUTED)

    # Top band: producers.
    top_y, band_h = 84, 150
    s.rect(26, top_y, 948, band_h, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    s.text(40, top_y + 24, "Producers and their products", size=14, weight="700")
    s.text(974 - 8, top_y + 24, "replaceable", size=11, family=MONO,
           fill=FAMILY["STATE_EVENT"], anchor="end")
    cx, cy = 40, top_y + 44
    for name in sources + ["...any sensor with an adapter"]:
        w = 18 + 6.4 * len(name)
        if cx + w > 960:
            cx = 40
            cy += 32
        if cy + 24 > top_y + band_h - 8:
            raise ValueError("f1 top band overflow: too many producer chips for the panel")
        s.rect(cx, cy, w, 24, fill="#ffffff", stroke=PANEL_STROKE, sw=1, rx=12)
        s.text(cx + 9, cy + 16, name, size=10, family=MONO, fill=INK)
        cx += w + 8

    # Funnel into the waist.
    waist_y, waist_h, waist_w = 292, 96, 380
    wx = (1000 - waist_w) / 2
    s.poly([(150, top_y + band_h), (850, top_y + band_h), (wx + waist_w, waist_y), (wx, waist_y)],
           fill=PANEL, stroke="none")
    s.poly([(wx, waist_y + waist_h), (wx + waist_w, waist_y + waist_h), (850, 446), (150, 446)],
           fill=PANEL, stroke="none")

    s.rect(wx, waist_y, waist_w, waist_h, fill=FAMILY["FUSION_EVENT"], rx=10)
    s.text(500, waist_y + 28, "THE CONTRACT", size=15, weight="700", fill="#ffffff", anchor="middle")
    s.text(500, waist_y + 50, f"{families} event families | one envelope | v1.0 locked",
           size=12, family=MONO, fill="#ffffff", anchor="middle")
    s.text(500, waist_y + 70, "honest labels travel with the data", size=11, fill="#ffffff", anchor="middle")
    s.text(wx - 12, waist_y + 44, "the only thing every", size=10.5, fill=MUTED, anchor="end")
    s.text(wx - 12, waist_y + 58, "party must agree on", size=10.5, fill=MUTED, anchor="end")
    s.text(wx + waist_w + 12, waist_y + 44, "small enough to lock,", size=10.5, fill=MUTED)
    s.text(wx + waist_w + 12, waist_y + 58, "complete enough to build on", size=10.5, fill=MUTED)

    # Bottom band: consumers.
    bot_y = 446
    s.rect(26, bot_y, 948, 130, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    s.text(40, bot_y + 24, "Consumers and their products", size=14, weight="700")
    s.text(974 - 8, bot_y + 24, "replaceable", size=11, family=MONO,
           fill=FAMILY["STATE_EVENT"], anchor="end")
    cx, cy = 40, bot_y + 42
    for name in consumers + [f"{p} projection" for p in projections]:
        w = 18 + 6.4 * len(name)
        if cx + w > 960:
            cx = 40
            cy += 32
        if cy + 24 > bot_y + 130 - 8:
            raise ValueError("f1 bottom band overflow: too many consumer chips for the panel")
        s.rect(cx, cy, w, 24, fill="#ffffff", stroke=PANEL_STROKE, sw=1, rx=12)
        s.text(cx + 9, cy + 16, name, size=10, family=MONO, fill=INK)
        cx += w + 8

    s.text(26, 606, "Swap any product above or below and the rest still interoperate, because they never agreed with",
           size=12, fill=MUTED)
    s.text(26, 624, "each other; each agreed with the waist. Delete the waist and every pair needs its own bridge again.",
           size=12, fill=MUTED)
    s.save(IMG_DIR / "f1-thin-waist.svg")
    print(f"  wrote f1-thin-waist.svg  sources={len(sources)} families={families} projections={len(projections)}")


def figure_behind_the_icon() -> None:
    events = load_jsonl("zmeta-eo-chain-examples.jsonl")
    by_type = {event_type(e): e for e in events}
    if len(by_type) != len(events):
        raise ValueError("eo-chain fixture carries a duplicated event family; the figure assumes one per type")
    obs, inf = by_type["OBSERVATION_EVENT"], by_type["INFERENCE_EVENT"]
    fus, st = by_type["FUSION_EVENT"], by_type["STATE_EVENT"]
    obs_conf = _schema_stage_rules()["OBSERVATION_EVENT"]["confidence"]
    if obs_conf != "prohibited":
        raise ValueError(f"schema no longer prohibits observation confidence ({obs_conf}); update the figure text")

    track = st["payload"]["track_id"]
    stale_s = st["payload"]["valid_for_ms"] / 1000.0
    tq = st["payload"]["timing_quality"]

    s = Svg(1000, 700, "One display icon decomposed into the real event chain that carried it")
    s.text(26, 34, "Behind the icon", size=21, weight="700")
    s.text(26, 56, "Built from the shipped EO example events, genuine lineage ids included.",
           size=13, fill=MUTED)

    # Left: what the operator sees.
    mx, my, mw, mh = 26, 96, 300, 240
    s.rect(mx, my, mw, mh, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    s.text(mx + 12, my + 24, "What the operator sees", size=13.5, weight="700")
    for gx in range(1, 6):
        s.line(mx + gx * mw / 6, my + 36, mx + gx * mw / 6, my + mh - 46, stroke=GRID, sw=1)
    for gy in range(1, 4):
        s.line(mx + 10, my + 36 + gy * (mh - 82) / 4, mx + mw - 10, my + 36 + gy * (mh - 82) / 4, stroke=GRID, sw=1)
    ix, iy = mx + mw * 0.58, my + 110
    s.poly([(ix, iy - 12), (ix + 12, iy), (ix, iy + 12), (ix - 12, iy)], fill=FAMILY["STATE_EVENT"])
    s.text(ix - 18, iy - 4, track, size=10.5, family=MONO, fill=INK, anchor="end")
    s.text(ix - 18, iy + 10, f"conf {st['confidence']}  stale in {stale_s:.0f} s", size=9.5, family=MONO,
           fill=MUTED, anchor="end")
    s.text(mx + 12, my + mh - 24, "one icon on a map, in whichever", size=10.5, fill=MUTED)
    s.text(mx + 12, my + mh - 10, "COP a mission happens to run", size=10.5, fill=MUTED)

    s.text(mx, my + mh + 36, "The display is a projection.", size=12.5, weight="700", fill=INK)
    swap_lines = [
        "Replace the COP and nothing in the",
        "chain changes. The state event",
        "carries its immediate parent's id;",
        "a consumer holding the retained",
        "events can walk back to the source",
        "clip. Profile allowlists govern",
        "which families travel (contract 4.8).",
    ]
    ly = my + mh + 56
    for ln in swap_lines:
        s.text(mx, ly, ln, size=12, fill=INK)
        ly += 18

    # Right: the chain, state at top, observation at bottom.
    cards = [
        (st, "STATE_EVENT / TRACK_STATE", [
            f"track_id {track}   confidence {st['confidence']}",
            f"valid_for_ms {st['payload']['valid_for_ms']}   geo {st['payload']['geo']['lat']}, {st['payload']['geo']['lon']}",
            f"timing {tq['time_source']} {tq['sync_state']} est_error {tq['est_error_ms']} ms",
        ]),
        (fus, "FUSION_EVENT / TRACK_FUSION", [
            f"mints {fus['payload']['track_id']}   confidence {fus['confidence']}",
            f"members {len(fus['payload']['members'])}   stability {fus['payload']['stability']}",
            "the only stage allowed to create track identity",
        ]),
        (inf, "INFERENCE_EVENT / CLASSIFICATION", [
            f"claim \"{inf['payload']['claim']['label']}\"   confidence {inf['confidence']}",
            f"model {inf['payload']['model']['name']} {inf['payload']['model']['version']}",
            "a claim, never a track: it cannot mint identity",
        ]),
        (obs, "OBSERVATION_EVENT / EO", [
            f"frame {obs['payload']['features']['frame_id']}   stream {obs['payload']['features']['stream_id']}",
            f"confidence {obs_conf}: measurements are facts",
            f"data_ref {obs['payload']['data_ref']['ref_id']}",
        ]),
    ]
    rx, rw, card_h, gap = 380, 594, 108, 28
    ry = 96
    for i, (ev, header, lines) in enumerate(cards):
        color = FAMILY[event_type(ev)]
        y = ry + i * (card_h + gap)
        s.rect(rx, y, rw, card_h, fill=PANEL, stroke=color, sw=2, rx=10)
        s.rect(rx, y, rw, 8, fill=color, rx=4)
        s.rect(rx, y + 4, rw, 5, fill=color)
        s.text(rx + 14, y + 28, header, size=12.5, weight="700", fill=color)
        s.text(rx + rw - 12, y + 28, "..." + ev["event"]["event_id"][-12:], size=10, family=MONO,
               fill=MUTED, anchor="end")
        ty = y + 50
        for ln in lines:
            s.text(rx + 14, ty, ln, size=11, family=MONO, fill=INK)
            ty += 19
        if i < len(cards) - 1:
            ax = rx + rw / 2
            s.arrow(ax, y + card_h + gap - 4, ax, y + card_h + 4, color=MUTED, sw=2, head=8)
            parent_id = cards[i + 1][0]["event"]["event_id"]
            child_parents = ev.get("lineage", {}).get("based_on", [])
            if parent_id not in child_parents:
                raise ValueError(
                    f"{header} lineage {child_parents} does not cite the drawn parent {parent_id}")
            s.text(ax + 12, y + card_h + gap / 2 + 4, f"based_on ...{parent_id[-12:]}", size=9.5, family=MONO, fill=MUTED)

    s.arrow(rx - 6, ry + 40, ix + 26, iy, color=FAMILY["STATE_EVENT"], sw=2, head=9, dash="6 4")
    s.text(rx - 16, ry + 26, "projected to the display", size=10, fill=FAMILY["STATE_EVENT"], anchor="end")

    s.save(IMG_DIR / "f2-behind-the-icon.svg")
    print(f"  wrote f2-behind-the-icon.svg  track={track} chain={len(cards)}")


# --------------------------------------------------------------------------- #
# G-series: what ZMeta carries and costs at the edge, measured from the repo
#
# These figures run the reference adapters on the made-up inputs in
# raw_inputs.json and schema-check every event before measuring it, so they
# need the runtime requirements (requirements.txt), not the standard library
# alone. The footprint figure reads edge_footprint.json, which records runs of
# tools/sim/footprint.py with the conditions each was measured under.
# --------------------------------------------------------------------------- #
DIAGRAMS = Path(__file__).resolve().parent
RAW_INPUTS = DIAGRAMS / "raw_inputs.json"
FOOTPRINT = DIAGRAMS / "edge_footprint.json"
ENC_COLORS = {"JSON": "#3a7ca5", "CBOR": "#2e8b6f", "Compact": "#c47f2a", "Protobuf": "#7a5ea8"}
SOURCE_GREY = "#8a97a6"
DROPPED = "#a9b4bf"
FAMILY_ORDER = ["OBSERVATION_EVENT", "INFERENCE_EVENT", "FUSION_EVENT", "STATE_EVENT",
                "COMMAND_EVENT", "SYSTEM_EVENT"]
_VALIDATORS: Dict[str, Any] = {}
_ADAPTER_RUNS: Optional[List[Dict[str, Any]]] = None


def _raw_inputs() -> Dict[str, Any]:
    return json.loads(RAW_INPUTS.read_text(encoding="utf-8"))


def _schema_checked(event: Dict[str, Any]) -> Dict[str, Any]:
    """Refuse to draw an event that fails the schema its zmeta_version names."""
    from jsonschema import Draft202012Validator  # gateway runtime dependency

    version = event["zmeta_version"]
    if version not in _VALIDATORS:
        name = {"1.0": "zmeta-event-1.0.schema.json", "1.1.0": "zmeta-event-1.1.0.schema.json"}[version]
        _VALIDATORS[version] = Draft202012Validator(
            json.loads((ROOT / "schema" / name).read_text(encoding="utf-8")))
    errors = list(_VALIDATORS[version].iter_errors(event))
    if errors:
        raise ValueError(f"{event_type(event)} fails the {version} schema: {errors[0].message}")
    return event


def _compact_json(obj: Any) -> str:
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)


def _signalhunter_capture(spec: Dict[str, Any], sh: Any) -> bytes:
    """Build a .bin capture the way adapters/ingress/signalhunter's tests build one."""
    import struct

    header = bytearray(sh.FILE_HEADER_SIZE)
    struct.pack_into("<f", header, 0, spec["sweep_mhz"][0])
    struct.pack_into("<f", header, 4, spec["sweep_mhz"][1])
    struct.pack_into("<I", header, 8, len(spec["frames"]))
    struct.pack_into("<I", header, 12, sh.BINS_PER_FRAME)
    struct.pack_into("<f", header, 32, spec["start"]["lat"])
    struct.pack_into("<f", header, 36, spec["start"]["lon"])
    header[40:44] = b"demo"
    frames = []
    for frame in spec["frames"]:
        if "gps" in frame:
            values = list(frame["gps"]) * (sh.BINS_PER_FRAME // 2)
        else:
            values = [-100.0] * sh.BINS_PER_FRAME
            values[400] = frame["psd_peak_dbm"]
        frames.append(struct.pack(f"<{sh.BINS_PER_FRAME}f", *values))
    return bytes(header) + b"".join(frames)


def adapter_runs() -> List[Dict[str, Any]]:
    """Run each reference adapter on its made-up input and measure both sides."""
    global _ADAPTER_RUNS
    if _ADAPTER_RUNS is not None:
        return _ADAPTER_RUNS
    import importlib

    spec = _raw_inputs()
    runs: List[Dict[str, Any]] = []

    def add(key: str, source: str, raw: Any, ev: Optional[Dict[str, Any]], direction: str = "in") -> None:
        if ev is None:
            raise ValueError(f"the {key} adapter refused its made-up input")
        size = len(raw) if isinstance(raw, bytes) else len(raw.encode("utf-8"))
        runs.append({"key": key, "source": source, "raw": raw, "raw_bytes": size,
                     "event": _schema_checked(ev), "sizes": encoding_sizes(ev), "direction": direction})

    kraken = importlib.import_module("adapters.ingress.kraken.kraken_to_zmeta")
    k = spec["kraken_csv"]
    add("kraken", "KrakenSDR DOA CSV row", k["row"],
        kraken.translate_csv_row(k["row"].split(","), **k["args"]))

    ais = importlib.import_module("adapters.ingress.ais.ais_to_zmeta")
    a = spec["ais_catcher"]
    ais_event = ais.translate_stream([a["message"]], **a["args"])[0]
    add("ais", "AIS-catcher JSON message", _compact_json(a["message"]), ais_event)

    projector = importlib.import_module("adapters.projector.track.track_projector")
    proj = projector.TrackProjector(platform_id=a["args"]["platform_id"], confidence=0.9)
    for ev in proj.observe(ais_event):
        add("projector_" + event_type(ev).split("_")[0].lower(),
            "track projector, from the AIS observation", "", ev, direction="derived")

    adsb = importlib.import_module("adapters.ingress.adsb.adsb_to_zmeta")
    d = spec["adsb_aircraft"]
    add("adsb", "dump1090 aircraft.json entry", _compact_json(d["aircraft"]),
        adsb.translate_aircraft(d["aircraft"], **d["args"]))

    klv = importlib.import_module("adapters.ingress.klv.klv_to_zmeta_template")
    kv = spec["klv_decoded"]
    klv_event = klv.klv_decoded_to_zmeta_observation(kv["decoded"], **kv["args"])
    add("klv", "decoded KLV tag set", _compact_json(kv["decoded"]), klv_event)

    eocv = importlib.import_module("adapters.ingress.eo-cv.eo_cv_to_zmeta")
    c = spec["cv_detection"]
    detection = dict(c["detection"], source_event_id=klv_event["event"]["event_id"])
    add("cv", "CV detector JSON", _compact_json(detection), eocv.translate(detection, **c["args"]))

    mav = importlib.import_module("adapters.ingress.mavlink.mavlink_to_zmeta_template")
    link = spec["mavlink_link_status"]["args"]
    add("link", "decoded MAVLink link figures", _compact_json(link), mav.translate_link_status(**link))
    tstat = spec["mavlink_time_status"]["args"]
    add("time", "decoded MAVLink time figures", _compact_json(tstat), mav.translate_time_status(**tstat))

    sh = importlib.import_module("adapters.ingress.signalhunter.signalhunter_to_zmeta")
    cap = spec["signalhunter_capture"]
    capture = _signalhunter_capture(cap, sh)
    sh_events = sh.translate_bin_file(capture, **cap["args"])
    if len(sh_events) != 1:
        raise ValueError(f"the SignalHunter capture should yield one line of bearing, got {len(sh_events)}")
    add("signalhunter", "SignalHunter PSD capture", capture, sh_events[0])

    egress = importlib.import_module("adapters.egress.mavlink.zmeta_command_to_mission_intent")
    command = next(e for e in load_jsonl("zmeta-profile-H-examples.jsonl") if event_type(e) == "COMMAND_EVENT")
    intent = egress.zmeta_command_to_mission_intent(command)
    if intent is None:
        raise ValueError("the Profile H command example no longer projects to a MissionIntent")
    add("command", "MissionIntent JSON (egress)", _compact_json(intent), command, direction="out")

    _ADAPTER_RUNS = runs
    return runs


def _legend(s: Svg, x: float, y: float, items: List[Tuple[str, str]]) -> None:
    for name, color in items:
        s.rect(x, y - 10, 12, 12, fill=color, rx=3)
        s.text(x + 18, y, name, size=11.5, fill=INK)
        x += 34 + 6.6 * len(name)


def _cut_marks(s: Svg, x: float, y: float, h: float) -> None:
    for dx in (0, 9):
        s.line(x + dx, y - 3, x + dx + 7, y + h + 3, stroke=BG, sw=3.5)


def figure_raw_vs_zmeta() -> None:
    runs = {r["key"]: r for r in adapter_runs()}
    rows = [
        ("kraken", "OBSERVATION_EVENT / RF"),
        ("ais", "OBSERVATION_EVENT / NETWORK"),
        ("adsb", "OBSERVATION_EVENT / NETWORK"),
        ("cv", "INFERENCE_EVENT / CLASSIFICATION"),
        ("signalhunter", "OBSERVATION_EVENT / RF"),
    ]
    top, row_h, bar_h = 132, 88, 15
    chart_x, chart_w = 360, 470
    scale_max = max(max(runs[k]["sizes"]["JSON"], runs[k]["raw_bytes"])
                    for k, _ in rows if runs[k]["raw_bytes"] < 5000)
    scale_max = int(math.ceil(scale_max / 100.0) * 100)

    s = Svg(1000, top + row_h * len(rows) + 78, "One source record in, one ZMeta event out")
    s.text(26, 34, "One source record in, one ZMeta event out", size=21, weight="700")
    s.text(26, 56, "Made-up inputs (docs/diagrams/raw_inputs.json) run through each reference adapter; "
                   "every event schema-checked, bytes measured at generation time.", size=12.5, fill=MUTED)
    _legend(s, 26, 90, [("source record", SOURCE_GREY), ("ZMeta JSON", ENC_COLORS["JSON"]),
                        ("ZMeta compact CBOR", ENC_COLORS["Compact"]), ("ZMeta CBOR", ENC_COLORS["CBOR"])])

    for i, (key, family_label) in enumerate(rows):
        run = runs[key]
        ev, sizes = run["event"], run["sizes"]
        ry = top + i * row_h
        family = event_type(ev)
        s.rect(26, ry - 12, 5, 56, fill=FAMILY[family], rx=2)
        s.text(40, ry + 2, run["source"], size=13, weight="700")
        s.text(40, ry + 20, family_label, size=10.5, family=MONO, fill=FAMILY[family])
        note = f"zmeta_version {ev['zmeta_version']}"
        if sizes["Compact"] is None:
            note += ": compact covers v1.0 only"
        s.text(40, ry + 37, note, size=10.5, family=MONO, fill=MUTED)

        bars = [("source", run["raw_bytes"], SOURCE_GREY), ("JSON", sizes["JSON"], ENC_COLORS["JSON"])]
        if sizes["Compact"] is not None:
            bars.append(("compact", sizes["Compact"], ENC_COLORS["Compact"]))
        else:
            bars.append(("CBOR", sizes["CBOR"], ENC_COLORS["CBOR"]))
        by = ry - 12
        for name, value, color in bars:
            cut = value > scale_max
            width = chart_w if cut else max(value / scale_max * chart_w, 2)
            s.rect(chart_x, by, width, bar_h, fill=color, rx=3)
            label = f"{value:,} B {name}"
            if cut:
                _cut_marks(s, chart_x + chart_w - 70, by, bar_h)
                s.text(chart_x + chart_w + 8, by + bar_h - 3, label, size=10.5, family=MONO, fill=INK)
                s.text(chart_x + chart_w - 82, by + bar_h - 3.5, "bar cut", size=9.5, fill="#ffffff",
                       anchor="end", weight="700")
            else:
                s.text(chart_x + width + 8, by + bar_h - 3, label, size=10.5, family=MONO, fill=INK)
            by += bar_h + 4
        if i < len(rows) - 1:
            s.line(26, ry + row_h - 22, 974, ry + row_h - 22, stroke=GRID, sw=1)

    sh = runs["signalhunter"]
    frames = len(_raw_inputs()["signalhunter_capture"]["frames"])
    fy = top + row_h * len(rows) - 6
    s.text(26, fy, "A ZMeta event is larger than a terse record because it states what the record leaves implicit: "
                   "UTC time and its quality,", size=12, fill=INK)
    s.text(26, fy + 18, "units, datum and frame, identity, and uncertainty. Raw signal runs the other way: "
                        f"{frames} capture frames ({sh['raw_bytes']:,} B) become", size=12, fill=INK)
    s.text(26, fy + 36, f"one {sh['sizes']['JSON']:,}-byte line-of-bearing observation, and the capture stays "
                        "on the node that recorded it.", size=12, fill=INK)
    s.save(IMG_DIR / "g1-raw-vs-zmeta.svg")
    print("  wrote g1-raw-vs-zmeta.svg  " + "  ".join(
        f"{k}={runs[k]['raw_bytes']}->{runs[k]['sizes']['JSON']}" for k, _ in rows))


LADDER_FIELDS = [
    ("event_id", "event.event_id"), ("ts", "event.ts"), ("platform_id", "source.platform_id"),
    ("node_role", "source.node_role"), ("producer", "source.producer"), ("sensor_id", "source.sensor_id"),
    ("sw_version", "source.sw_version"), ("track_id", "payload.track_id"), ("geo.lat", "payload.geo.lat"),
    ("geo.lon", "payload.geo.lon"), ("geo.alt_m", "payload.geo.alt_m"), ("class", "payload.class"),
    ("source_summary", "payload.source_summary"), ("heading_deg", "payload.heading_deg"),
    ("speed_mps", "payload.speed_mps"), ("valid_for_ms", "payload.valid_for_ms"),
    ("timing_quality", "payload.timing_quality"), ("confidence", "confidence"),
    ("lineage.based_on", "lineage.based_on"),
]
PROFILE_BLURB = {
    "H": "full fidelity (contract 10.3)",
    "M": "constrained IP, intermittent backhaul (10.2)",
    "L": "severe constraint, denied links (10.1)",
}


def _dig(obj: Dict[str, Any], dotted: str) -> Any:
    cur: Any = obj
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _ladder_value(path: str, value: Any) -> str:
    if value is None:
        return "dropped"
    if path == "event.event_id":
        return "..." + value[-8:]
    if path == "lineage.based_on":
        return "[..." + value[0][-8:] + "]"
    if path == "payload.timing_quality":
        return f"{value['sync_state']}, +/-{value['est_error_ms']} ms"
    if path == "event.ts":
        return value.replace("2026-01-01T", "")
    if isinstance(value, list):
        return ", ".join(str(v) for v in value)
    return str(value)


def _check_ladder(ladder: Dict[str, Dict[str, Any]]) -> None:
    """Hold the ladder to both projection validators, every time it is drawn."""
    import subprocess
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        proj_path, prec_path = Path(tmp) / "projection.jsonl", Path(tmp) / "precision.jsonl"
        proj_lines, prec_lines = [], []
        for a, b in (("H", "M"), ("M", "L"), ("H", "L")):
            case = {"name": f"overview-ladder-{a.lower()}-to-{b.lower()}",
                    "description": "Profile ladder drawn in docs/img/g2-profile-ladder.svg",
                    "source_profile": a, "target_profile": b, "expect": "pass",
                    "source": ladder[a], "projected": ladder[b]}
            proj_lines.append(json.dumps(case))
            prec_lines.append(json.dumps(dict(case, policy={"id": "reference_conformance_default"})))
        proj_path.write_text("\n".join(proj_lines) + "\n", encoding="utf-8")
        prec_path.write_text("\n".join(prec_lines) + "\n", encoding="utf-8")
        for cmd in (
            [sys.executable, str(ROOT / "tools" / "validate_projection.py"),
             "--catalog", str(ROOT / "conformance" / "profile_projection_field_catalog.yaml"),
             "--must-pass", str(proj_path), "--quiet"],
            [sys.executable, str(ROOT / "tools" / "validate_precision_policy.py"),
             "--policy", str(ROOT / "policy" / "profile-precision.yaml"),
             "--must-pass", str(prec_path), "--quiet"],
        ):
            done = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
            if done.returncode != 0:
                raise ValueError(f"profile ladder refused by {Path(cmd[1]).name}: {done.stdout[-500:]}")


def figure_profile_ladder() -> None:
    ladder = {p: _schema_checked(_raw_inputs()["state_ladder"][p]) for p in ("H", "M", "L")}
    _check_ladder(ladder)
    sizes = {p: encoding_sizes(ladder[p]) for p in ladder}

    card_w, gap, top = 300, 24, 96
    row_h, head_h = 19, 58
    card_h = head_h + row_h * len(LADDER_FIELDS) + 118
    s = Svg(1000, top + card_h + 74, "One track state at Profiles H, M and L")
    s.text(26, 34, "One track state, three profiles", size=21, weight="700")
    s.text(26, 56, "The same STATE_EVENT exported at Profile H, M and L. Orange: a value the profile coarsened. "
                   "Grey: a field the profile dropped.", size=12.5, fill=MUTED)
    max_bytes = max(v for p in sizes for v in sizes[p].values() if v is not None)

    previous: Optional[Dict[str, Any]] = None
    for i, p in enumerate(("H", "M", "L")):
        ev = ladder[p]
        x = 26 + i * (card_w + gap)
        s.rect(x, top, card_w, card_h, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
        s.rect(x, top, card_w, 8, fill=FAMILY["STATE_EVENT"], rx=4)
        s.text(x + 14, top + 30, f"Profile {p}", size=15, weight="700")
        s.text(x + 14, top + 47, PROFILE_BLURB[p], size=10.5, fill=MUTED)
        y = top + head_h + 12
        for label, path in LADDER_FIELDS:
            value = _dig(ev, path)
            before = _dig(previous, path) if previous is not None else value
            text = _ladder_value(path, value)
            if value is None:
                s.text(x + 14, y, label, size=10, family=MONO, fill=DROPPED)
                s.text(x + card_w - 14, y, text, size=10, family=MONO, fill=DROPPED, anchor="end")
                if before is not None:
                    s.line(x + 12, y - 3.5, x + card_w - 12, y - 3.5, stroke=DROPPED, sw=1)
            elif value != before:
                s.text(x + 14, y, label, size=10, family=MONO, fill=FAMILY["STATE_EVENT"], weight="700")
                s.text(x + card_w - 14, y, text, size=10, family=MONO, fill=FAMILY["STATE_EVENT"],
                       anchor="end", weight="700")
            else:
                s.text(x + 14, y, label, size=10, family=MONO, fill=MUTED)
                s.text(x + card_w - 14, y, text, size=10, family=MONO, fill=INK, anchor="end")
            y += row_h
        by = y + 8
        s.line(x + 12, by - 10, x + card_w - 12, by - 10, stroke=PANEL_STROKE, sw=1)
        s.text(x + 14, by + 6, "bytes on the wire", size=11, weight="700")
        by += 18
        for name in ("JSON", "CBOR", "Compact", "Protobuf"):
            value = sizes[p][name]
            s.text(x + 14, by + 9, name, size=10, family=MONO, fill=MUTED)
            width = value / max_bytes * (card_w - 150)
            s.rect(x + 82, by, width, 11, fill=ENC_COLORS[name], rx=2)
            s.text(x + 88 + width, by + 9.5, f"{value} B", size=10, family=MONO)
            by += 18
        previous = ev

    fy = top + card_h + 26
    s.text(26, fy, "Identity, time, source, track_id, TTL, timing quality and lineage are carried unchanged at every "
                   "rung; profiles drop cataloged optional", size=12, fill=INK)
    s.text(26, fy + 18, "fields and coarsen precision under policy/profile-precision.yaml. Each pair passes "
                        "tools/validate_projection.py and", size=12, fill=INK)
    s.text(26, fy + 36, "tools/validate_precision_policy.py when this figure is generated.", size=12, fill=INK)
    s.save(IMG_DIR / "g2-profile-ladder.svg")
    print("  wrote g2-profile-ladder.svg  " + "  ".join(
        f"{p}: json={sizes[p]['JSON']} compact={sizes[p]['Compact']}" for p in ("H", "M", "L")))


def figure_profile_bytes() -> None:
    profiles = parse_profiles()
    cells: Dict[Tuple[str, str], Optional[Dict[str, Any]]] = {}
    for p in ("H", "M", "L"):
        events = load_jsonl(f"zmeta-profile-{p}-examples.jsonl")
        for fam in FAMILY_ORDER:
            ev = next((e for e in events if event_type(e) == fam), None)
            allowed = fam in profiles.get(p, [])
            if ev is not None and not allowed:
                raise ValueError(f"Profile {p} example carries {fam}, which policy/profiles.yaml does not export")
            if ev is None and allowed:
                raise ValueError(f"no Profile {p} example for {fam}")
            cells[(fam, p)] = None if ev is None else {
                "sub": ev["event"]["event_subtype"], "sizes": encoding_sizes(_schema_checked(ev))}
    max_json = max(c["sizes"]["JSON"] for c in cells.values() if c)

    top, row_h, col_w, label_w = 112, 70, 262, 186
    s = Svg(1000, top + row_h * len(FAMILY_ORDER) + 70, "Bytes per event family at each profile")
    s.text(26, 34, "What each event family costs on the wire, by profile", size=21, weight="700")
    s.text(26, 56, "The shipped example for every legal family and profile "
                   "(examples/zmeta-profile-{H,M,L}-examples.jsonl), encoded with the repo encoders.",
           size=12.5, fill=MUTED)
    _legend(s, 26, 86, [("JSON", ENC_COLORS["JSON"]), ("compact CBOR", ENC_COLORS["Compact"])])
    for j, p in enumerate(("H", "M", "L")):
        cx = 26 + label_w + j * col_w
        s.text(cx + col_w / 2, top - 6, f"Profile {p}", size=14, weight="700", anchor="middle")
    for i, fam in enumerate(FAMILY_ORDER):
        ry = top + 6 + i * row_h
        s.rect(26, ry + 8, 5, row_h - 22, fill=FAMILY[fam], rx=2)
        s.text(40, ry + 30, fam, size=11.5, family=MONO, weight="700", fill=FAMILY[fam])
        for j, p in enumerate(("H", "M", "L")):
            cx = 26 + label_w + j * col_w
            cell = cells[(fam, p)]
            if cell is None:
                s.rect(cx + 6, ry + 4, col_w - 12, row_h - 12, fill="#ffffff", stroke=PANEL_STROKE, sw=1,
                       rx=8, dash="4 4")
                s.text(cx + col_w / 2, ry + row_h / 2 + 2, f"not exported at Profile {p}", size=10.5,
                       fill=DROPPED, anchor="middle")
                continue
            s.rect(cx + 6, ry + 4, col_w - 12, row_h - 12, fill=PANEL, stroke=PANEL_STROKE, sw=1, rx=8)
            s.text(cx + 16, ry + 21, cell["sub"], size=10, family=MONO, fill=MUTED)
            by = ry + 28
            for name, key in (("JSON", "JSON"), ("compact", "Compact")):
                value = cell["sizes"][key]
                width = value / max_json * (col_w - 92)
                s.rect(cx + 16, by, width, 10, fill=ENC_COLORS[key], rx=2)
                s.text(cx + 22 + width, by + 9, f"{value} B", size=10, family=MONO)
                by += 14
    fy = top + row_h * len(FAMILY_ORDER) + 22
    s.text(26, fy, "Profile L exports only STATE, SYSTEM and COMMAND; Profile M adds OBSERVATION and FUSION; "
                   "INFERENCE travels at Profile H only", size=12, fill=INK)
    s.text(26, fy + 18, "(policy/profiles.yaml). Each example is a different event; the ladder figure shows one "
                        "event at all three profiles.", size=12, fill=INK)
    s.save(IMG_DIR / "g3-profile-bytes.svg")
    print("  wrote g3-profile-bytes.svg  " + " ".join(
        f"{fam.split('_')[0][:3]}/{p}={c['sizes']['Compact']}" for (fam, p), c in cells.items() if c))


LINK_RATES_BPS = [(1200, "1.2 kbit/s"), (9600, "9.6 kbit/s"), (64000, "64 kbit/s"), (1000000, "1 Mbit/s")]
PACKET_BUDGET_BYTES = 236  # the Makefile measure-packets reference budget


def figure_link_budget() -> None:
    cases = [
        ("Profile H, RF observation, JSON", "H", "OBSERVATION_EVENT", "JSON"),
        ("Profile H, track state, JSON", "H", "STATE_EVENT", "JSON"),
        ("Profile M, track state, compact", "M", "STATE_EVENT", "Compact"),
        ("Profile L, track state, compact", "L", "STATE_EVENT", "Compact"),
        ("Profile L, TIME_STATUS, compact", "L", "SYSTEM_EVENT", "Compact"),
    ]
    rows = []
    for label, profile, fam, enc in cases:
        ev = next(e for e in load_jsonl(f"zmeta-profile-{profile}-examples.jsonl") if event_type(e) == fam)
        size = encoding_sizes(_schema_checked(ev))[enc]
        rows.append((label, fam, enc, size))

    top, row_h, label_w, col_w = 128, 52, 300, 132
    s = Svg(1000, top + row_h * len(rows) + 70, "Events per second a link's payload rate carries")
    s.text(26, 34, "How many events per second a link can carry", size=21, weight="700")
    s.text(26, 56, "Arithmetic on the measured example sizes: payload bits only, before link framing, IP and UDP "
                   "headers, or retransmission.", size=12.5, fill=MUTED)
    s.text(26 + label_w - 12, top - 22, "event size", size=11.5, weight="700", anchor="end")
    for j, (_, rate_label) in enumerate(LINK_RATES_BPS):
        s.text(26 + label_w + j * col_w + col_w / 2, top - 22, rate_label, size=12.5, weight="700", anchor="middle")
    s.text(26 + label_w + len(LINK_RATES_BPS) * col_w + 50, top - 22, f"one {PACKET_BUDGET_BYTES} B packet",
           size=11.5, weight="700", anchor="middle")
    max_rate = max(r for r, _ in LINK_RATES_BPS) / (8.0 * min(r[3] for r in rows))
    for i, (label, fam, enc, size) in enumerate(rows):
        ry = top + i * row_h
        s.rect(26, ry - 8, 5, row_h - 14, fill=FAMILY[fam], rx=2)
        s.text(40, ry + 10, label, size=12.5, weight="700")
        s.text(26 + label_w - 12, ry + 10, f"{size} B", size=12, family=MONO, anchor="end")
        s.rect(40, ry + 18, size / 600.0 * 160, 6, fill=ENC_COLORS[enc], rx=2)
        for j, (rate, _) in enumerate(LINK_RATES_BPS):
            per_s = rate / (8.0 * size)
            shade = 0.15 + 0.85 * (math.log10(per_s) - math.log10(0.1)) / (math.log10(max_rate) - math.log10(0.1))
            cx = 26 + label_w + j * col_w
            s.rect(cx + 6, ry - 8, col_w - 12, row_h - 14, fill=FAMILY["FUSION_EVENT"], rx=6,
                   opacity=round(min(max(shade, 0.12), 1.0), 2))
            text = f"{per_s:.1f}" if per_s < 10 else f"{per_s:,.0f}"
            s.text(cx + col_w / 2, ry + 14, f"{text} /s", size=13, weight="700", family=MONO, anchor="middle",
                   fill="#ffffff" if shade > 0.55 else INK)
        fits = size <= PACKET_BUDGET_BYTES
        bx = 26 + label_w + len(LINK_RATES_BPS) * col_w + 50
        s.text(bx, ry + 14, "fits" if fits else "too big", size=12.5, weight="700", anchor="middle",
               fill=FAMILY["FUSION_EVENT"] if fits else FAMILY["COMMAND_EVENT"])
    fy = top + row_h * len(rows) + 12
    s.text(26, fy, f"The right-hand column checks each event against the {PACKET_BUDGET_BYTES}-byte reference packet "
                   "budget that the Makefile measure-packets target enforces", size=12, fill=INK)
    s.text(26, fy + 18, "for the Profile L examples. Of these five events, only the two Profile L compact packets fit "
                        "one packet that size.", size=12, fill=INK)
    s.save(IMG_DIR / "g4-link-budget.svg")
    print("  wrote g4-link-budget.svg  " + " ".join(f"{r[3]}B" for r in rows))


def _footprint_runs() -> Dict[str, Dict[str, Any]]:
    data = json.loads(FOOTPRINT.read_text(encoding="utf-8"))
    return {r["run"]: r for r in data["runs"]}


def _steady_delivery(run: Dict[str, Any], after: float = 330.0) -> Tuple[float, float]:
    """Offered and delivered events per second over the run's steady-state samples."""
    samples = [s for s in run.get("samples", []) if s["t"] >= after]
    if len(samples) < 2:
        raise ValueError(f"footprint run {run['run']} has no steady-state window")
    span = samples[-1]["t"] - samples[0]["t"]
    delivered = (samples[-1]["delivered"] - samples[0]["delivered"]) / span
    return run["offered_rate"], delivered


def figure_edge_footprint() -> None:
    runs = _footprint_runs()
    short, steady = runs["c1_150"], runs["c1_150_long"]
    quarter = [runs["q_60_long"], runs["q_90_long"]]
    for run in (short, steady, runs["q_60_long"]):
        if run["delivered"] != run["offered"]:
            raise ValueError(f"footprint run {run['run']} lost events below saturation; re-measure before drawing")

    s = Svg(1000, 600, "What the reference gateway costs a node, measured")
    s.text(26, 34, "What the reference gateway costs a node, measured", size=21, weight="700")
    s.text(26, 56, "tools/sim/footprint.py: Profile H RF observations in as JSON, compact out; Linux container on a "
                   "desktop x86-64 CPU, Python 3.12.", size=12.5, fill=MUTED)

    # Panel A: CPU per event by stage, one core.
    s.rect(26, 80, 470, 430, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    s.text(42, 106, "CPU per event on one core", size=14.5, weight="700")
    s.text(42, 124, "docker run --cpus=1 --memory=256m", size=10.5, family=MONO, fill=MUTED)
    stages = {st["stage"]: st["cpu_us_per_event"] for st in short["stages"]}
    bars = [
        ("adapter: KrakenSDR CSV row to event", stages["adapter: KrakenSDR CSV row to event"],
         FAMILY["OBSERVATION_EVENT"]),
        ("compact encode", stages["compact encode"], ENC_COLORS["Compact"]),
        ("schema validation, v1.0", stages["schema validation, v1.0"], FAMILY["SYSTEM_EVENT"]),
        (f"full gateway path, first {short['offered']:,} events", short["cpu_us_per_event"], FAMILY["FUSION_EVENT"]),
        (f"full gateway path, steady state at {steady['offered_rate']:.0f}/s", steady["steady_cpu_us_per_event"],
         FAMILY["STATE_EVENT"]),
    ]
    max_us = max(b[1] for b in bars)
    y = 152
    for label, us, color in bars:
        s.text(42, y, label, size=11.5, fill=INK)
        width = max(us / max_us * 290, 2)
        s.rect(42, y + 7, width, 15, fill=color, rx=3)
        s.text(42 + width + 8, y + 19, f"{us:,.0f} us", size=11, family=MONO)
        s.text(42 + width + 8, y + 33, f"{1e6 / us:,.0f} per s", size=10, family=MONO, fill=MUTED)
        y += 66
    rise = (steady["steady_cpu_us_per_event"] / short["cpu_us_per_event"] - 1) * 100
    s.text(42, 478, "Validation is most of the cost. The 300 s dedupe table and the lineage", size=11.5,
           fill=MUTED)
    s.text(42, 494, f"index add {rise:.0f}% by steady state at {steady['offered_rate']:.0f}/s, more at higher rates.",
           size=11.5, fill=MUTED)

    # Panel B: gateway memory over the long run.
    t_max = steady["offered"] / steady["offered_rate"]
    s.rect(514, 80, 460, 230, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    s.text(530, 106, f"Gateway memory over {t_max:.0f} s at {steady['offered_rate']:.0f}/s", size=14.5,
           weight="700")
    s.text(530, 124, "resident memory of the gateway process in MiB, sampled every 30 s", size=10.5, fill=MUTED)
    gx, gy, gw, gh = 566, 140, 380, 130
    for mib in (0, 16, 32, 48, 64):
        yy = gy + gh - mib / 64.0 * gh
        s.line(gx, yy, gx + gw, yy, stroke=GRID, sw=1)
        s.text(gx - 8, yy + 4, f"{mib}", size=10, family=MONO, fill=MUTED, anchor="end")
    pts = [(0.0, steady["gateway_idle_rss"])] + [(smp["t"], smp["rss"]) for smp in steady["samples"]]
    coords = [(gx + t / t_max * gw, gy + gh - (rss / 1048576) / 64.0 * gh) for t, rss in pts]
    for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
        s.line(x1, y1, x2, y2, stroke=FAMILY["STATE_EVENT"], sw=2.2)
    for x, yy in coords:
        s.circle(x, yy, 2.6, fill=FAMILY["STATE_EVENT"])
    floor_y = gy + gh - (steady["python_floor_rss"] / 1048576) / 64.0 * gh
    s.line(gx, floor_y, gx + gw, floor_y, stroke=SOURCE_GREY, sw=1.2, dash="4 4")
    s.text(gx + 4, floor_y - 4, "bare interpreter", size=9.5, fill=MUTED)
    marks = [(300.0, "dedupe window full", gy + 12)]
    index_t = next((smp["t"] for smp in steady["samples"] if smp["delivered"] >= 65536), None)
    if index_t is not None:
        marks.append((index_t, "index full", gy + 52))
    for mt, label, ly in marks:
        mx = gx + mt / t_max * gw
        s.line(mx, gy, mx, gy + gh, stroke=MUTED, sw=1, dash="3 3")
        s.text(mx - 4, ly, label, size=9.5, fill=MUTED, anchor="end")
    last_x, last_y = coords[-1]
    s.text(last_x - 6, last_y - 8, f"{pts[-1][1] / 1048576:.1f} MiB", size=10.5, family=MONO, anchor="end",
           weight="700")
    for frac in (0.0, 0.5, 1.0):
        s.text(gx + frac * gw, gy + gh + 16, f"{frac * t_max:.0f} s", size=10, family=MONO, fill=MUTED,
               anchor="middle")

    # Panel C: a quarter of one core, steady state.
    s.rect(514, 320, 460, 190, fill=PANEL, stroke=PANEL_STROKE, sw=1.2, rx=10)
    s.text(530, 346, "A quarter of one core, steady state", size=14.5, weight="700")
    s.text(530, 364, "--cpus=0.25 --memory=128m: events per second offered, and delivered after 330 s",
           size=10.5, fill=MUTED)
    y = 386
    max_rate = max(r["offered_rate"] for r in quarter)
    for r in quarter:
        offered, delivered = _steady_delivery(r)
        delivered = min(delivered, offered)
        s.text(530, y + 12, f"{offered:.0f}/s offered", size=11.5)
        s.rect(650, y, offered / max_rate * 220, 14, fill="#ffffff", stroke=SOURCE_GREY, sw=1.2, rx=3)
        s.rect(650, y, delivered / max_rate * 220, 14, fill=FAMILY["FUSION_EVENT"], rx=3)
        s.text(650 + offered / max_rate * 220 + 8, y + 12, f"{delivered:.0f}/s ({100 * delivered / offered:.0f}%)",
               size=11, family=MONO)
        y += 40
    peaks = " and ".join(f"{r['gateway_peak_rss'] / 1048576:.1f}" for r in quarter)
    s.text(530, 478, f"Gateway peak memory {peaks} MiB in the 128 MiB limit.", size=11.5, fill=MUTED)
    s.text(530, 494, f"One full core at {steady['offered_rate']:.0f}/s was {steady['core_busy_pct']:.0f}% busy "
                     "over the whole run.", size=11.5, fill=MUTED)

    s.text(26, 540, f"Start-up took {short['startup_s']} s on one core. Throughput is CPU-bound and the dedupe cost "
                    "grows with the rate, so run a long tools/sim/footprint.py", size=12, fill=INK)
    s.text(26, 558, "on the target before sizing a deployment. Real-board throughput is still an open item in "
                    "docs/zmeta_live_test_checklist.md.", size=12, fill=INK)
    s.save(IMG_DIR / "g5-edge-footprint.svg")
    print(f"  wrote g5-edge-footprint.svg  steady={steady['steady_cpu_us_per_event']}us "
          f"rss={steady['samples'][-1]['rss']}")


# --------------------------------------------------------------------------- #
# G6: the adapter authoring path, checked against adapters/AUTHORING.md
# --------------------------------------------------------------------------- #
AUTHORING = ROOT / "adapters" / "AUTHORING.md"
# The guide headings the figure's boxes summarize. The figure is not drawn if
# one has been renamed or removed, so it cannot drift from the guide unseen.
AUTHORING_HEADINGS = [
    "## 0. Orient",
    "## 1. Know ZMeta's Input Floor",
    "## 2. Choose The Layer",
    "## 3. The Non-Negotiables",
    "## Start From A Mapping Pack, Not A Blank File",
    "## 4. Build",
    "## 5. Validate: The Ladder",
    "## 7. Producer Authority Is Deployment Policy",
    "## 8. Definition Of Done",
]
# (the rung's name in the figure, the guide's line for it, the command as shown, shortened)
LADDER_RUNGS = [
    ("unit tests", "# 1. Your colocated unit tests", "pytest adapters/ingress/<yours>"),
    ("schema and policy", "# 2. Schema + policy validation of emitted events",
     "validate.py --profile H --strict"),
    ("compatibility pre-check", "# 3. Migration / semantic-honesty pre-check",
     "check_compat.py --target <tag>"),
    ("harness fixtures", "# 4. Harness fixtures that call your adapter and pin its outputs",
     "validate_adapter_conformance.py"),
    ("kernel gate", "# 5. Full kernel gate (prove nothing else regressed)",
     "validate_conformance.py --kernel-gate"),
]
# Statements of the guide the figure repeats, matched with whitespace collapsed.
AUTHORING_CLAIMS = [
    "runs the tool-based steps 2-4",
    "ladder steps 2-4 fail with `PRODUCER_NOT_ALLOWED`",
    "renaming your producer is the supported move",
    "The validation ladder is green, including the full kernel gate.",
]
LADDER_TOOLS = ["tools/validate.py", "tools/check_compat.py", "tools/validate_adapter_conformance.py",
                "tools/validate_conformance.py", "tools/check_adapter.py"]


def _check_authoring(guide: Path = AUTHORING) -> None:
    """Refuse to draw g6 unless the guide still has each heading, rung, claim and tool the figure shows."""
    text = guide.read_text(encoding="utf-8")
    lines = [ln.rstrip() for ln in text.splitlines()]
    flat = " ".join(text.split())
    problems = [f"heading {h!r}" for h in AUTHORING_HEADINGS if h not in lines]
    rungs = [ln for ln in lines if re.match(r"# [1-9]\. ", ln)]
    if rungs != [r[1] for r in LADDER_RUNGS]:
        problems.append(f"ladder {rungs!r}")
    problems += [f"claim {c!r}" for c in AUTHORING_CLAIMS if c not in flat]
    problems += [f"tool {t}" for t in LADDER_TOOLS if not (ROOT / t).is_file() or t not in flat]
    if problems:
        raise RuntimeError("g6 not drawn; adapters/AUTHORING.md no longer matches it: " + "; ".join(problems))


def figure_adapter_path() -> None:
    _check_authoring()
    good, bad = FAMILY["FUSION_EVENT"], FAMILY["COMMAND_EVENT"]
    s = Svg(1000, 532, "Building an adapter: four preparation steps, the build, then a five-rung validation "
                       "ladder climbed from rung 1 until every rung is green")
    s.text(26, 34, "Building an adapter, in the order of the authoring guide", size=21, weight="700")
    s.text(26, 56, "Steps from adapters/AUTHORING.md, its section numbers in grey. Prepare from the top, build, "
                   "then climb the ladder from rung 1.", size=12.5, fill=MUTED)

    # Prepare: four steps down the left. The last step, the build and rung 1 share one line.
    prep = [
        ("Orient", "§0", "pin a release tag, read the rules"),
        ("Know the input floor", "§1", "decoded output, not raw signal"),
        ("Choose the layer", "§2", "emit what the input is"),
        ("Start from a mapping pack", "", "or the nearest reference adapter"),
    ]
    px, pw, ph, pitch, py0 = 26, 240, 58, 94, 113
    s.text(px, py0 - 10, "PREPARE", size=11.5, weight="700", fill=MUTED)
    for i, (title, sec, detail) in enumerate(prep):
        y = py0 + i * pitch
        s.rect(px, y, pw, ph, fill=PANEL, stroke=PANEL_STROKE, rx=8)
        s.text(px + 14, y + 23, title, size=13.5, weight="700")
        if sec:
            s.text(px + pw - 12, y + 23, sec, size=11.5, fill=MUTED, anchor="end")
        s.text(px + 14, y + 43, detail, size=12)
        if i < len(prep) - 1:
            s.arrow(px + pw / 2, y + ph + 2, px + pw / 2, y + pitch - 2, color=MUTED, sw=1.8, head=7)
    flow_y = py0 + 3 * pitch + ph / 2

    # Build.
    bx, bw, by = 296, 200, py0 + 2 * pitch
    bh = py0 + 3 * pitch + ph - by
    s.rect(bx, by, bw, bh, fill=PANEL, stroke=PANEL_STROKE, rx=8)
    s.text(bx + 14, by + 23, "Build", size=13.5, weight="700")
    s.text(bx + bw - 12, by + 23, "§3, §4", size=11.5, fill=MUTED, anchor="end")
    s.text(bx + 14, by + 48, "translate_<subject>()", size=11.5, family=MONO)
    for j, line in enumerate(["returns events, or refuses", "with [] or None", "UTC Z time, units, lineage",
                              "never invents a measurement"]):
        s.text(bx + 14, by + 68 + j * 19, line, size=12)
    s.arrow(px + pw + 2, flow_y, bx - 2, flow_y, color=INK, sw=1.8, head=7)

    # The ladder, climbed from rung 1 at the bottom.
    xl, xr, rung_pitch, rh = 536, 806, 52, 40
    centers = [flow_y - k * rung_pitch for k in range(len(LADDER_RUNGS))]
    top, bottom = centers[-1] - rh / 2 - 10, centers[0] + rh / 2 + 12
    s.line(xl, top, xl, bottom, stroke=SOURCE_GREY, sw=4)
    s.line(xr, top, xr, bottom, stroke=SOURCE_GREY, sw=4)
    for k, ((name, _, cmd), yc) in enumerate(zip(LADDER_RUNGS, centers)):
        s.rect(xl + 12, yc - rh / 2, xr - xl - 20, rh, fill=PANEL, stroke=PANEL_STROKE, rx=6)
        s.circle(xl, yc, 10.5, fill=INK)
        s.text(xl, yc + 4.5, str(k + 1), size=12, fill="#ffffff", anchor="middle", weight="700")
        s.text(xl + 24, yc - 3, name, size=12.5, weight="700")
        s.text(xl + 24, yc + 13, cmd, size=10.5, family=MONO, fill=MUTED)
    s.arrow(bx + bw + 2, flow_y, xl - 12, flow_y, color=INK, sw=1.8, head=7)
    s.text(xl - 16, centers[-1] - 4, "VALIDATION LADDER  §5", size=11.5, weight="700", fill=MUTED, anchor="end")
    s.text(xl - 16, centers[-1] + 12, "climb from rung 1", size=11.5, fill=MUTED, anchor="end")

    # Done, above the top rung.
    dy, dh = 94, 82
    s.rect(xl, dy, xr - xl, dh, fill="#eaf5f0", stroke=good, sw=1.5, rx=8)
    s.text(xl + 14, dy + 22, "Done", size=15, weight="700", fill=good)
    s.text(xr - 12, dy + 22, "§8", size=11.5, fill=MUTED, anchor="end")
    for j, line in enumerate(["every rung green, the kernel gate too;", "fixtures pin the semantics that matter;",
                              "claims cite the tag and contract hashes"]):
        s.text(xl + 14, dy + 42 + j * 15.5, line, size=11.5)
    s.arrow((xl + xr) / 2, centers[-1] - rh / 2 - 2, (xl + xr) / 2, dy + dh + 2, color=good, sw=2, head=7)

    # check_adapter.py and PRODUCER_NOT_ALLOWED both concern rungs 2 to 4.
    b_top, b_bot = centers[3] - rh / 2, centers[1] + rh / 2
    s.line(xr + 8, b_top, xr + 14, b_top, stroke=MUTED, sw=1.5)
    s.line(xr + 14, b_top, xr + 14, b_bot, stroke=MUTED, sw=1.5)
    s.line(xr + 8, b_bot, xr + 14, b_bot, stroke=MUTED, sw=1.5)
    nx = xr + 24
    s.text(nx, b_top + 14, "check_adapter.py", size=11.5, weight="700", family=MONO)
    s.text(nx, b_top + 30, "runs rungs 2 to 4", size=11.5)
    s.text(nx, b_top + 45, "in one command", size=11.5)
    s.text(nx, b_top + 74, "PRODUCER_NOT_ALLOWED", size=11, weight="700", family=MONO, fill=bad)
    for j, line in enumerate(["on rungs 2 to 4 means", "renaming the producer", "to an allowed pattern"]):
        s.text(nx, b_top + 90 + j * 15, line, size=11.5)
    s.text(nx, b_top + 135, "guide §7", size=11.5, fill=MUTED)

    # A failed rung goes back to the build.
    lx, ly, back_x = (xl + xr) / 2, bottom + 32, bx + bw / 2
    s.line(lx, bottom + 2, lx, ly, stroke=bad, sw=1.8, dash="5 4")
    s.line(lx, ly, back_x, ly, stroke=bad, sw=1.8, dash="5 4")
    s.arrow(back_x, ly, back_x, by + bh + 2, color=bad, sw=1.8, head=7, dash="5 4")
    s.text((lx + back_x) / 2, ly - 7, "a rung fails: fix the build and climb again", size=12, fill=bad,
           anchor="middle")

    s.text(26, 518, "Commands shortened; AUTHORING.md section 5 gives them in full. The worked example, "
                    "adapters/ingress/example-vendor/, passes rungs 1 to 4.", size=12, fill=INK)
    s.save(IMG_DIR / "g6-adapter-path.svg")
    print("  wrote g6-adapter-path.svg  checked against adapters/AUTHORING.md")


def main() -> None:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Writing figures to {IMG_DIR}")
    for fn in (
        figure_at_a_glance,
        figure_event_anatomy,
        figure_lineage_chain,
        figure_encoding_sizes,
        figure_profile_matrix,
        figure_triangulation,
        figure_authority_stack,
        figure_promotion_chain,
        figure_true_today,
        figure_adapt_once,
        figure_translation_pipeline,
        figure_wire_matrix,
        figure_proof_surface,
        figure_thin_waist,
        figure_behind_the_icon,
        figure_raw_vs_zmeta,
        figure_profile_ladder,
        figure_profile_bytes,
        figure_link_budget,
        figure_edge_footprint,
        figure_adapter_path,
    ):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 - keep generating remaining figures
            print(f"  ERROR in {fn.__name__}: {exc}")
    print("Done.")


if __name__ == "__main__":
    main()

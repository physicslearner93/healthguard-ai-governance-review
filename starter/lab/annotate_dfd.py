"""
annotate_dfd.py - writes the D2 compliance annotations onto a copy of the data-flow diagram.

Usage (from starter/):  python -m lab.annotate_dfd
Input:  data/data_flow_diagram.png (unchanged)
Output: results/data_flow_diagram_annotated.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "data_flow_diagram.png"
OUT = ROOT / "results" / "data_flow_diagram_annotated.png"

# Annotation boxes measured on the 1940 px wide source (x0, y0, x1, y1), scaled at run time.
BOXES = {
    "ehr":        (66, 425, 332, 500),
    "ingest":     (504, 425, 770, 500),
    "prep":       (929, 425, 1195, 500),
    "infer":      (1354, 425, 1620, 500),
    "pred_db":    (66, 744, 332, 819),
    "logging":    (504, 744, 770, 819),
    "registry":   (929, 744, 1195, 819),
    "dashboard":  (1354, 744, 1620, 819),
    "telemetry":  (450, 905, 1000, 985),
}
NOTES = {
    "ehr": ("GAP", ["GDPR 6(1)(e), 9(2)(h); 13/14 notice", "CPRA 1798.146 (PHI exempt)", "Gap: notice omits AI scoring"]),
    "ingest": ("MET", ["GDPR 28(3), 32(1); 5(1)(f)", "CPRA 1798.81.5; HIPAA 164.312(e)", "Met: mTLS; check Kafka at rest"]),
    "prep": ("GAP", ["GDPR 5(1)(c)-(d), 25, 9(1)", "CPRA 1798.100(c), 1798.121", "Gap: insurance_type proxy"]),
    "infer": ("GAP", ["GDPR 4(4), 35(3)(a)-(b), 22(1)", "CPRA 1798.185(a)(15)-(16)", "Gap: no DPIA"]),
    "pred_db": ("GAP", ["GDPR 5(1)(e), 30, 32", "CPRA 1798.100(a)(3), 1798.105", "Gap: 7y identifiable data"]),
    "logging": ("MET", ["AI Act Art. 12 logs, Art. 72", "GDPR 5(1)(e): pseudonymise", "Met: add model version"]),
    "registry": ("GAP", ["GDPR 5(1)(b), 6(4), 89(1)", "CPRA 1798.148 re-identification", "Gap: override reuse basis"]),
    "dashboard": ("GAP", ["GDPR 15, 32, 5(1)(a)", "CPRA 1798.106, 1798.110", "Gap: no correction route"]),
    "telemetry": ("GAP", ["US -> EU telemetry: GDPR Art. 3(1) applies in Frankfurt; Art. 30 RoPA entry",
                          "EU -> US return flows: Chapter V, Art. 45 DPF or Art. 46(2)(c) SCCs + TIA",
                          "CPRA 1798.140 (linkable metadata); HIPAA BAA must allow EU processing",
                          "Gap: treated as non-personal; not in RoPA; no TIA"]),
}
COLORS = {"MET": (0, 114, 178), "GAP": (213, 94, 0)}   # Wong blue / vermillion


def font(size):
    for name in ("arialbd.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    img = Image.open(SRC).convert("RGB")
    sx = img.width / 1940
    d = ImageDraw.Draw(img)
    for key, (x0, y0, x1, y1) in BOXES.items():
        x0, y0, x1, y1 = (int(v * sx) for v in (x0, y0, x1, y1))
        status, lines = NOTES[key]
        col = COLORS[status]
        d.rectangle([x0, y0, x1, y1], fill=(255, 255, 255), outline=col, width=3)
        f = font(max(10, int(13 * sx)))
        y = y0 + 5
        for i, line in enumerate(lines):
            d.text((x0 + 7, y), line, fill=col if i == len(lines) - 1 else (30, 30, 30), font=f)
            y += int(17 * sx)
    f = font(max(11, int(15 * sx)))
    d.text((int(450 * sx), int(1085 * sx)),
           "Annotated by the Chief AI Risk Officer (D2). Blue = Met, vermillion = Gap. Detail: governance_portfolio.xlsx tab 02.",
           fill=(30, 30, 30), font=f)
    OUT.parent.mkdir(exist_ok=True)
    img.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()

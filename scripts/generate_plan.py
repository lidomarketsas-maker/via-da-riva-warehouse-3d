#!/usr/bin/env python3
"""Generate 54-unit mixed-size 2500mm max-capacity CAD floor plan SVG."""

import os

OUT_DIR = "/Users/leohu/.gemini/antigravity/brain/bb844e6d-7467-4dca-95ab-49038d3a4681"
SVG_PATH = os.path.join(OUT_DIR, "warehouse_floorplan_pro.svg")

OX = 245
OY = 175
SHEET_W = 2480
SHEET_H = 1985


def dim_h(x1, x2, y, label, ext_y1=None, ext_y2=None, color="#334155", tick_size=12, font_size=26, label_dy=-14):
    parts = []
    if ext_y1 is not None:
        s = 1 if y > ext_y1 else -1
        parts.append(f'<line x1="{x1}" y1="{ext_y1}" x2="{x1}" y2="{y + s*18}" stroke="{color}" stroke-width="1.2" opacity="0.55"/>')
    if ext_y2 is not None:
        s = 1 if y > ext_y2 else -1
        parts.append(f'<line x1="{x2}" y1="{ext_y2}" x2="{x2}" y2="{y + s*18}" stroke="{color}" stroke-width="1.2" opacity="0.55"/>')
    parts.append(f'<line x1="{x1 - 15}" y1="{y}" x2="{x2 + 15}" y2="{y}" stroke="{color}" stroke-width="1.6"/>')
    for x in (x1, x2):
        parts.append(f'<line x1="{x - tick_size*0.6}" y1="{y + tick_size*0.6}" x2="{x + tick_size*0.6}" y2="{y - tick_size*0.6}" stroke="{color}" stroke-width="2.8"/>')
    mx = (x1 + x2) / 2
    pw = len(label) * (font_size * 0.65) + 18
    ph = font_size + 8
    parts.append(f'<rect x="{mx - pw/2}" y="{y + label_dy - font_size + 4}" width="{pw}" height="{ph}" rx="4" fill="#ffffff" fill-opacity="0.92"/>')
    parts.append(f'<text x="{mx}" y="{y + label_dy}" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="{font_size}" font-weight="700" fill="{color}" letter-spacing="0.5">{label}</text>')
    return "\n    ".join(parts)


def dim_v(y1, y2, x, label, ext_x1=None, ext_x2=None, color="#334155", tick_size=12, font_size=26, label_dx=-16):
    parts = []
    if ext_x1 is not None:
        s = 1 if x > ext_x1 else -1
        parts.append(f'<line x1="{ext_x1}" y1="{y1}" x2="{x + s*18}" y2="{y1}" stroke="{color}" stroke-width="1.2" opacity="0.55"/>')
    if ext_x2 is not None:
        s = 1 if x > ext_x2 else -1
        parts.append(f'<line x1="{ext_x2}" y1="{y2}" x2="{x + s*18}" y2="{y2}" stroke="{color}" stroke-width="1.2" opacity="0.55"/>')
    parts.append(f'<line x1="{x}" y1="{y1 - 15}" x2="{x}" y2="{y2 + 15}" stroke="{color}" stroke-width="1.6"/>')
    for y in (y1, y2):
        parts.append(f'<line x1="{x - tick_size*0.6}" y1="{y + tick_size*0.6}" x2="{x + tick_size*0.6}" y2="{y - tick_size*0.6}" stroke="{color}" stroke-width="2.8"/>')
    my = (y1 + y2) / 2
    pw = len(label) * (font_size * 0.65) + 18
    ph = font_size + 8
    parts.append(
        f'<g transform="translate({x + label_dx}, {my}) rotate(-90)">'
        f'<rect x="{-pw/2}" y="{-font_size + 2}" width="{pw}" height="{ph}" rx="4" fill="#ffffff" fill-opacity="0.92"/>'
        f'<text x="0" y="0" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="{font_size}" font-weight="700" fill="{color}" letter-spacing="0.5">{label}</text>'
        f'</g>'
    )
    return "\n    ".join(parts)


def height_badge(x, y, main_h):
    return (
        f'<g transform="translate({x}, {y})">'
        f'<rect x="-66" y="-17" width="132" height="34" rx="17" fill="#0f172a" fill-opacity="0.9" stroke="#38bdf8" stroke-width="1.8"/>'
        f'<text x="0" y="6" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="700" fill="#f8fafc">{main_h}</text>'
        f'</g>'
    )


def rack_unit(code, length_cm, x, y, w, h, face):
    is_std = (length_cm == 200)
    fill = "#dbeafe" if is_std else "#ccfbf1"
    accent = "#1d4ed8" if is_std else "#0f766e"
    stroke = "#1e3a8a" if is_std else "#115e59"
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" fill-opacity="0.93" stroke="{stroke}" stroke-width="2"/>',
        f'<line x1="{x+4}" y1="{y+4}" x2="{x+w-4}" y2="{y+h-4}" stroke="{accent}" stroke-width="0.7" opacity="0.35"/>',
        f'<line x1="{x+w-4}" y1="{y+4}" x2="{x+4}" y2="{y+h-4}" stroke="{accent}" stroke-width="0.7" opacity="0.35"/>',
    ]
    if face == "N":
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="6" fill="{accent}"/>')
    elif face == "S":
        parts.append(f'<rect x="{x}" y="{y+h-6}" width="{w}" height="6" fill="{accent}"/>')
    elif face == "W":
        parts.append(f'<rect x="{x}" y="{y}" width="6" height="{h}" fill="{accent}"/>')
    elif face == "E":
        parts.append(f'<rect x="{x+w-6}" y="{y}" width="6" height="{h}" fill="{accent}"/>')

    for px, py in ((x, y), (x + w - 5, y), (x, y + h - 5), (x + w - 5, y + h - 5)):
        parts.append(f'<rect x="{px}" y="{py}" width="5" height="5" fill="#0f172a"/>')

    cx, cy = x + w / 2, y + h / 2
    lbl = f"{code}" if is_std else f"{code}·{length_cm}"
    if h > w:
        parts.append(f'<g transform="translate({cx}, {cy}) rotate(-90)"><text x="0" y="5" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="13" font-weight="700" fill="{stroke}">{lbl}</text></g>')
    else:
        parts.append(f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="13" font-weight="700" fill="{stroke}">{lbl}</text>')
    return "\n      ".join(parts)


def aisle_tag(x, y, text, vertical=False):
    if vertical:
        return (
            f'<g transform="translate({x}, {y}) rotate(-90)">'
            f'<rect x="-34" y="-12" width="68" height="22" rx="11" fill="#ffffff" fill-opacity="0.92" stroke="#0284c7" stroke-width="1.2"/>'
            f'<text x="0" y="4" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="13" font-weight="700" fill="#0369a1">{text}</text>'
            f'</g>'
        )
    return (
        f'<g transform="translate({x}, {y})">'
        f'<rect x="-34" y="-12" width="68" height="22" rx="11" fill="#ffffff" fill-opacity="0.92" stroke="#0284c7" stroke-width="1.2"/>'
        f'<text x="0" y="4" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="13" font-weight="700" fill="#0369a1">{text}</text>'
        f'</g>'
    )


def build_all_racks():
    racks = []
    idx = 1

    def add_seq(x0, y0, lengths, face, vertical=False):
        nonlocal idx
        cx, cy = x0, y0
        for L in lengths:
            w, h = (60, L) if vertical else (L, 60)
            racks.append(rack_unit(f"#{idx:02d}", L, cx, cy, w, h, face))
            idx += 1
            if vertical:
                cy += L
            else:
                cx += L

    # 355cm MAIN-ENTRY STAGING OPTIMUM (172.40m / 114 bays, 1cm Interval-BFS verified):
    # Main entrance moved to West 355cm gate (2.00m x 3.84m = 7.68m2 staging apron x=0..200, y=384..768)
    # South 435 zone reclaimed into 3 full N-S columns V1-V3 while keeping 90cm+80cm secondary passage
    for y, face in [(0, "S"), (132, "N"), (192, "S"), (324, "N")]:
        add_seq(0, y, [200, 200, 120, 120, 120], face)
    for y, face in [(384, "S"), (516, "N"), (576, "S"), (708, "N")]:
        add_seq(200, y, [200, 120, 120, 120], face)  # pulls back to x=200 -> 2.00m x 3.84m Main Entry Staging!
    for y, face in [(768, "S"), (900, "N"), (960, "S"), (1092, "N"), (1152, "S")]:
        add_seq(0, y, [200, 200, 120, 120, 120], face)
    add_seq(0, 1284, [200, 200, 120], "N")       # stops at x=520 -> 120cm clear WC corridor (x=520..640)
    add_seq(640, 1284, [120], "N")               # bridges left of 72cm main spine
    add_seq(640, 1455, [120], "N")               # flush on 640..775 south brick wall

    # East Block - TETTOIA & North-East E1-E9 (39 units, 59.10m)
    for y, face in [(85, "S"), (217, "N"), (277, "S"), (409, "N")]:
        add_seq(832, y, [200, 150, 150, 150], face)
    for y, face in [(469, "S"), (601, "N")]:
        add_seq(832, y, [200, 150, 150, 120], face)  # stops at x=1452 -> 78cm clear inside East 100cm door
    for y, face in [(661, "S"), (793, "N"), (853, "S")]:
        add_seq(832, y, [150, 150, 150, 120, 120], face)

    # Reclaimed South 435 Zone - Vertical Columns V1-V3 (9 units, 14.90m; keeps 90cm corridor to 435 exit)
    add_seq(832, 985, [200, 200, 120], "W", vertical=True)
    add_seq(892, 985, [150, 150, 150], "E", vertical=True)   # stops at y=1435 -> 80cm clear at South door
    add_seq(1042, 985, [200, 200, 120], "W", vertical=True)  # 90cm corridor (x=952..1042) to South door

    return "\n      ".join(racks)


def build_svg():
    gx = [0, 640, 875, 1105, 1530]
    gx_labels = ["A", "B", "C", "D", "E"]
    gy = [0, 650, 990, 1365, 1515]
    gy_labels = ["1", "2", "3", "4", "5"]

    grid_svg = []
    for x, lbl in zip(gx, gx_labels):
        grid_svg.append(f'<line x1="{x}" y1="-95" x2="{x}" y2="1620" stroke="#94a3b8" stroke-width="1" stroke-dasharray="14,8,3,8" opacity="0.5"/>')
        grid_svg.append(f'<circle cx="{x}" cy="-120" r="22" fill="#ffffff" stroke="#475569" stroke-width="2"/>')
        grid_svg.append(f'<text x="{x}" y="-112" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="700" fill="#1e293b">{lbl}</text>')
    for y, lbl in zip(gy, gy_labels):
        grid_svg.append(f'<line x1="-115" y1="{y}" x2="1615" y2="{y}" stroke="#94a3b8" stroke-width="1" stroke-dasharray="14,8,3,8" opacity="0.5"/>')
        grid_svg.append(f'<circle cx="-140" cy="{y}" r="22" fill="#ffffff" stroke="#475569" stroke-width="2"/>')
        grid_svg.append(f'<text x="-140" y="{y+8}" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="700" fill="#1e293b">{lbl}</text>')

    lockers = []
    for i in range(6):
        x = 252 + i * 45
        lockers.append(f'<rect x="{x}" y="1455" width="45" height="60" fill="#e2e8f0" stroke="#334155" stroke-width="1.8"/>')
        lockers.append(f'<line x1="{x}" y1="1515" x2="{x+45}" y2="1455" stroke="#475569" stroke-width="1.2"/>')

    dims = [
        dim_h(0, 875, -55, "875", ext_y1=0, ext_y2=0, color="#0f172a"),
        dim_h(905, 1490, -55, "585", ext_y1=45, ext_y2=85, color="#0f172a"),
        dim_h(0, 640, 1588, "640", ext_y1=1515, ext_y2=1515, color="#1e40af"),
        dim_h(0, 240, 1628, "240", ext_y1=1515, ext_y2=1515, color="#0f766e", font_size=21, label_dy=-10),
        dim_h(252, 522, 1628, "270", ext_y1=1515, ext_y2=1515, color="#0f766e", font_size=21, label_dy=-10),
        dim_h(532, 640, 1628, "110", ext_y1=1515, ext_y2=1515, color="#0f766e", font_size=21, label_dy=-10),
        dim_h(670, 1105, 1588, "435", ext_y1=1515, ext_y2=1515, color="#1e40af"),
        dim_h(1105, 1530, 1055, "425", ext_y1=990, ext_y2=990, color="#0f172a"),
        dim_v(0, 1365, -96, "1370", ext_x1=0, ext_x2=0, color="#0f172a"),
        dim_v(0, 650, -58, "650", ext_x1=0, ext_x2=0, color="#1e40af", font_size=22, label_dx=-12),
        dim_v(390, 745, -24, "355", ext_x1=0, ext_x2=0, color="#0369a1", font_size=21, label_dx=-11),
        dim_v(1366, 1515, 590, "150", color="#0f766e", font_size=21, label_dx=-12),
        dim_v(675, 1515, 801, "840", ext_x1=670, ext_x2=670, color="#1e40af"),
        dim_v(85, 990, 1605, "905", ext_x1=1490, ext_x2=1530, color="#0f172a"),
        dim_v(595, 990, 1560, "395", ext_x1=1530, ext_x2=1530, color="#0369a1", font_size=22, label_dx=-12),
        dim_v(990, 1515, 1155, "525", ext_x1=1105, ext_x2=1105, color="#0f172a"),
        dim_h(1490, 1550, 470, "60", ext_y1=505, ext_y2=505, color="#0369a1", font_size=20, label_dy=-10),
    ]

    aisle_tags = [
        aisle_tag(100, 565, "主入口备货2×3.84m"),
        aisle_tag(796, 220, "72cm", vertical=True),
        aisle_tag(796, 680, "72cm", vertical=True),
        aisle_tag(796, 1180, "72cm", vertical=True),
        aisle_tag(580, 1315, "120cm", vertical=True),
        aisle_tag(360, 96, "72cm"),
        aisle_tag(620, 288, "72cm"),
        aisle_tag(480, 480, "72cm"),
        aisle_tag(280, 672, "72cm"),
        aisle_tag(360, 864, "72cm"),
        aisle_tag(360, 1056, "72cm"),
        aisle_tag(360, 1248, "72cm"),
        aisle_tag(1040, 181, "72cm"),
        aisle_tag(1380, 373, "72cm"),
        aisle_tag(1150, 565, "72cm"),
        aisle_tag(1490, 555, "东门通畅"),
        aisle_tag(1260, 757, "72cm"),
        aisle_tag(1150, 949, "72cm"),
        aisle_tag(997, 1210, "90cm", vertical=True),
        aisle_tag(960, 1475, "80cm次出入口"),
    ]

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SHEET_W} {SHEET_H}" width="{SHEET_W}" height="{SHEET_H}">
  <defs>
    <pattern id="concreteGrid" width="100" height="100" patternUnits="userSpaceOnUse">
      <path d="M 100 0 L 0 0 0 100" fill="none" stroke="#cbd5e1" stroke-width="0.9" opacity="0.5"/>
    </pattern>
    <pattern id="canopyHatch" width="28" height="28" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="28" stroke="#d97706" stroke-width="1.2" opacity="0.18"/>
    </pattern>
    <pattern id="tileGrid" width="30" height="30" patternUnits="userSpaceOnUse">
      <path d="M 30 0 L 0 0 0 30" fill="none" stroke="#99f6e4" stroke-width="0.9" opacity="0.7"/>
    </pattern>
    <pattern id="wallHatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="14" height="14" fill="#1e293b"/>
      <line x1="0" y1="0" x2="0" y2="14" stroke="#334155" stroke-width="2"/>
    </pattern>
    <filter id="softShadow" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="6" dy="8" stdDeviation="10" flood-color="#0f172a" flood-opacity="0.10"/>
    </filter>
    <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0284c7"/>
    </marker>
  </defs>

  <rect width="{SHEET_W}" height="{SHEET_H}" fill="#f8fafc"/>
  <rect x="28" y="28" width="{SHEET_W - 56}" height="{SHEET_H - 56}" fill="#ffffff" stroke="#0f172a" stroke-width="3.5"/>
  <rect x="38" y="38" width="{SHEET_W - 76}" height="{SHEET_H - 76}" fill="none" stroke="#64748b" stroke-width="1"/>

  <g transform="translate({OX}, {OY})">
    {"".join(grid_svg)}

    <g filter="url(#softShadow)">
      <path d="M 0 0 L 875 0 L 905 45 L 1490 85 L 1490 505 L 1530 505 L 1530 990 L 1105 990 L 1105 1515 L 640 1515 L 640 1350 L 0 1350 Z" fill="#f1f5f9"/>
      <path d="M 0 0 L 875 0 L 905 45 L 1490 85 L 1490 505 L 1530 505 L 1530 990 L 1105 990 L 1105 1515 L 640 1515 L 640 1350 L 0 1350 Z" fill="url(#concreteGrid)"/>
      <path d="M 0 384 L 200 384 L 200 768 L 0 768 Z M -38 390 L 0 390 L 0 745 L -38 745 Z" fill="#dbeafe" fill-opacity="0.72" stroke="#3b82f6" stroke-width="2.2" stroke-dasharray="10,6"/>
      <polygon points="905,45 1490,85 1490,505 1530,505 1530,990 1105,990 1105,650 905,650" fill="#fefce8" fill-opacity="0.7"/>
      <polygon points="905,45 1490,85 1490,505 1530,505 1530,990 1105,990 1105,650 905,650" fill="url(#canopyHatch)"/>
      <path d="M 0 1365 L 640 1365 L 640 1515 L 115 1515 Q 0 1515 0 1400 Z" fill="#f0fdfa"/>
      <path d="M 0 1365 L 640 1365 L 640 1515 L 115 1515 Q 0 1515 0 1400 Z" fill="url(#tileGrid)"/>
    </g>

    <path d="M -60 576 L 100 576 M 100 480 L 100 672 M 796 1550 L 796 96 L 38 96 M 796 288 L 38 288 M 796 480 L 100 480 M 796 672 L 100 672 M 796 864 L 38 864 M 796 1056 L 38 1056 M 796 1248 L 38 1248 M 580 1248 L 580 1405 L 796 1405 M 796 181 L 1465 181 M 796 373 L 1465 373 M 796 565 L 1575 565 M 796 757 L 1500 757 M 796 949 L 1500 949 M 997 949 L 997 1540 M 892 1475 L 1042 1475" fill="none" stroke="#0ea5e9" stroke-width="2.2" stroke-dasharray="10,8" opacity="0.5"/>

    <g id="racking-layout">
      {build_all_racks()}
    </g>
    <g id="aisle-badges">
      {"".join(aisle_tags)}
    </g>

    <!-- Open-Space Zone Reference Boundaries (No Interior Walls Anywhere) -->
    <line x1="905" y1="45" x2="905" y2="650" stroke="#d97706" stroke-width="1.6" stroke-dasharray="8,8" opacity="0.7"/>
    <line x1="905" y1="650" x2="1105" y2="650" stroke="#b45309" stroke-width="1.6" stroke-dasharray="8,8" opacity="0.7"/>
    <line x1="655" y1="650" x2="655" y2="1350" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="8,8" opacity="0.6"/>

    <g id="mep-fixtures">
      <path d="M 0 1365 L 105 1365 A 105 105 0 0 1 0 1470 Z" fill="#ffffff" stroke="#0f766e" stroke-width="2.2"/>
      <circle cx="38" cy="1403" r="7" fill="none" stroke="#0f766e" stroke-width="1.6"/>
      <line x1="20" y1="1385" x2="56" y2="1421" stroke="#0f766e" stroke-width="1.1"/><line x1="56" y1="1385" x2="20" y2="1421" stroke="#0f766e" stroke-width="1.1"/>
      <circle cx="72" cy="1478" r="10" fill="#ffffff" stroke="#0f766e" stroke-width="2"/><circle cx="72" cy="1478" r="3.5" fill="#0f766e"/>
      <polyline points="72,1488 72,1590 -25,1590" fill="none" stroke="#0f766e" stroke-width="1.6"/>
      <text x="-35" y="1584" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="700" fill="#0f766e">VENTILAZIONE</text>
      <text x="-35" y="1607" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="700" fill="#0f766e">FORZATA</text>
      <rect x="108" y="1488" width="44" height="22" rx="4" fill="#ffffff" stroke="#334155" stroke-width="1.8"/>
      <ellipse cx="130" cy="1465" rx="18" ry="24" fill="#ffffff" stroke="#334155" stroke-width="1.8"/><ellipse cx="130" cy="1463" rx="11" ry="15" fill="none" stroke="#64748b" stroke-width="1.2"/>
      <rect x="172" y="1470" width="54" height="40" rx="10" fill="#ffffff" stroke="#334155" stroke-width="1.8"/><rect x="180" y="1476" width="38" height="24" rx="6" fill="none" stroke="#64748b" stroke-width="1.2"/><circle cx="199" cy="1503" r="3" fill="#0f766e"/>
      <rect x="165" y="1376" width="128" height="80" fill="#ccfbf1" fill-opacity="0.35" stroke="#0f766e" stroke-width="2" stroke-dasharray="8,5"/>
      <text x="205" y="1410" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="700" fill="#0f766e">FOSSA</text><text x="205" y="1429" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="700" fill="#0f766e">SETTICA</text>
      <line x1="258" y1="1456" x2="258" y2="1626" stroke="#0f766e" stroke-width="2.4" stroke-dasharray="10,5" marker-end="url(#arrowBlue)"/>
      <text x="258" y="1654" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="700" fill="#0f766e">AL COLLETTORE</text>
      {"".join(lockers)}
    </g>

    <g id="walls">
      <path d="M -38 -36 L 0 -36 L 0 0 L -30 0 L -30 -8 L -38 -8 Z" fill="url(#wallHatch)" stroke="#0f172a" stroke-width="2.5"/>
      <rect x="0" y="-30" width="465" height="30" fill="url(#wallHatch)" stroke="#0f172a" stroke-width="2.5"/>
      <rect x="465" y="-26" width="360" height="22" fill="#e0f2fe" stroke="#0f172a" stroke-width="2"/><line x1="465" y1="-15" x2="825" y2="-15" stroke="#0284c7" stroke-width="2.5"/>
      <path d="M 825 -30 L 905 -30 L 905 45 L 875 45 L 875 0 L 825 0 Z" fill="url(#wallHatch)" stroke="#0f172a" stroke-width="2.5"/>
      <!-- Yellow-to-White separating black wall & East window completely removed for full open-space! -->
      <rect x="-30" y="0" width="30" height="390" fill="url(#wallHatch)" stroke="#0f172a" stroke-width="2.5"/>
      <line x1="-15" y1="390" x2="-15" y2="745" stroke="#0284c7" stroke-width="2" stroke-dasharray="12,6"/><line x1="-30" y1="390" x2="0" y2="390" stroke="#0f172a" stroke-width="3"/><line x1="-30" y1="745" x2="0" y2="745" stroke="#0f172a" stroke-width="3"/>
      <path d="M -38 745 L 0 745 L 0 1400 Q 0 1515 115 1515 L 775 1515 L 775 1550 L 675 1550 L 675 1560 L 642 1560 L 642 1550 L 115 1550 Q -35 1550 -35 1400 L -35 1295 L -42 1295 L -42 1255 L -35 1255 L -35 1015 L -42 1015 L -42 975 L -35 975 L -35 775 L -38 775 Z" fill="url(#wallHatch)" stroke="#0f172a" stroke-width="2.5"/>
      <!-- Open Space: Central black columns, L-pier, and glazed partition removed -->
      <rect x="0" y="1350" width="532" height="16" fill="#475569" stroke="#0f172a" stroke-width="2"/>
      <rect x="240" y="1366" width="12" height="149" fill="#475569" stroke="#0f172a" stroke-width="1.8"/>
      <rect x="522" y="1445" width="10" height="70" fill="#475569" stroke="#0f172a" stroke-width="1.8"/>
      <line x1="775" y1="1532" x2="1105" y2="1532" stroke="#0284c7" stroke-width="2.5" stroke-dasharray="16,8"/>
      <path d="M 1090 1515 L 1105 1515 L 1105 990 L 1530 990 L 1530 605 L 1545 605" fill="none" stroke="#0f172a" stroke-width="4.5"/>
      <line x1="1090" y1="1550" x2="1340" y2="1550" stroke="#64748b" stroke-width="1.8"/>
      <rect x="1090" y="1515" width="22" height="35" fill="url(#wallHatch)" stroke="#0f172a" stroke-width="2.2"/>
      <polyline points="905,45 1490,85 1490,505 1550,505" fill="none" stroke="#0f172a" stroke-width="4.5"/>
      <line x1="1542" y1="505" x2="1542" y2="605" stroke="#0284c7" stroke-width="2.5" stroke-dasharray="8,6"/>
    </g>

    <g id="room-labels">
      <rect x="200" y="269" width="320" height="38" rx="7" fill="#ffffff" fill-opacity="0.96" stroke="#0f172a" stroke-width="1.6"/>
      <text x="360" y="286" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="800" fill="#0f172a" letter-spacing="0.6">DEPOSITO + TETTOIA 贯通大库</text>
      <text x="360" y="301" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="12" font-weight="700" fill="#1d4ed8">114 组最优 · 172.40 m (355主入口)</text>

      {height_badge(170, 96, "H 3.20 m")}
      {height_badge(680, 96, "H 3.50 m")}
      {height_badge(1320, 181, "H 3.20 m")}
      {height_badge(420, 672, "H 3.10 m")}
      {height_badge(640, 672, "H 3.50 m")}
      {height_badge(1020, 757, "H 2.80 m")}

      <rect x="960" y="354" width="315" height="38" rx="7" fill="#fffbeb" fill-opacity="0.96" stroke="#b45309" stroke-width="1.5" stroke-dasharray="6,4"/>
      <text x="1117" y="370" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="800" fill="#92400e">原 TETTOIA 棚屋区已打通满铺</text>
      <text x="1117" y="385" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="11" font-weight="700" fill="#b45309">隔墙已拆 · 净地 192.97 m² 全联通</text>

      <rect x="312" y="1392" width="150" height="28" rx="4" fill="#ffffff" fill-opacity="0.92"/>
      <text x="387" y="1412" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="17" font-weight="700" fill="#0f766e" letter-spacing="0.8">SPOGLIATOIO</text>
    </g>

    <g id="dimensions">
      {"".join(dims)}
    </g>

    <g transform="translate(650, 1690)">
      <line x1="-450" y1="-24" x2="650" y2="-24" stroke="#cbd5e1" stroke-width="2" stroke-dasharray="18,10"/>
      <text x="100" y="10" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="30" font-weight="800" fill="#334155" letter-spacing="6">VIA J. DA RIVA</text>
      <text x="100" y="38" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="17" font-weight="600" fill="#64748b" letter-spacing="2">VIA J. DA RIVA · SECONDARY ACCESS (435 cm) ｜ MAIN ENTRY AT WEST (355 cm)</text>
    </g>
  </g>

  <!-- RIGHT SIDEBAR: GLOBAL MIXED-SIZE OPTIMUM BOM -->
  <g transform="translate(1930, 58)">
    <rect x="0" y="0" width="492" height="{SHEET_H - 116}" fill="#ffffff" stroke="#0f172a" stroke-width="2.5"/>

    <rect x="0" y="0" width="492" height="150" fill="#0f172a"/>
    <text x="26" y="44" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="700" fill="#38bdf8" letter-spacing="3">OPEN SPACE OPTIMUM · 5-TIER 2500mm</text>
    <text x="26" y="88" font-family="Inter, Arial, sans-serif" font-size="30" font-weight="800" fill="#ffffff" letter-spacing="1">NUOVA SISTEMAZIONE</text>
    <text x="26" y="124" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="600" fill="#cbd5e1" letter-spacing="2">无中柱全开敞 · 库容最大化布局</text>

    <!-- Mixed SKU Procurement Table -->
    <g transform="translate(24, 172)">
      <rect x="0" y="0" width="444" height="128" rx="8" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
      <text x="16" y="28" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="800" fill="#1e40af" letter-spacing="1.2">200KG OPEN-SPACE BOM / 货架采购清单</text>
      <text x="16" y="58" font-family="Inter, Arial, sans-serif" font-size="17" font-weight="700" fill="#0f172a">• 2000 × 600 × 2500 mm（5层主架）</text>
      <text x="428" y="58" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="800" fill="#1d4ed8">34 组</text>
      <text x="16" y="86" font-family="Inter, Arial, sans-serif" font-size="17" font-weight="700" fill="#0f766e">• 1500 × 600 × 2500 mm（5层补齐）</text>
      <text x="428" y="86" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="800" fill="#0f766e">28 组</text>
      <text x="16" y="114" font-family="Inter, Arial, sans-serif" font-size="17" font-weight="700" fill="#0f766e">• 1200 × 600 × 2500 mm（5层补齐）</text>
      <text x="428" y="114" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="800" fill="#0f766e">52 组</text>
    </g>

    <!-- Zone Capacity Summary -->
    <g transform="translate(24, 322)">
      <rect x="0" y="0" width="444" height="36" fill="#f1f5f9" stroke="#cbd5e1"/>
      <text x="14" y="24" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="800" fill="#0f172a" letter-spacing="1">CAPACITY SCHEDULE / 分区延米与库容</text>

      <text x="12" y="64" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="700" fill="#0f172a">西区含 355 备货区 W1–W15（66组）</text>
      <text x="432" y="64" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="800" fill="#1d4ed8">98.40 延米</text>
      <text x="12" y="86" font-family="Inter, Arial, sans-serif" font-size="14" fill="#64748b">355主门口留 2.0×3.84m (7.68m²) 宽大装卸备货</text>
      <line x1="0" y1="100" x2="444" y2="100" stroke="#e2e8f0"/>

      <text x="12" y="128" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="700" fill="#0f172a">东侧斜顶+棚屋 E1–E9（39组）</text>
      <text x="432" y="128" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="800" fill="#0369a1">59.10 延米</text>
      <text x="12" y="150" font-family="Inter, Arial, sans-serif" font-size="14" fill="#64748b">按y=85起排消NE夹角，E5–E6内缩留78cm东门</text>
      <line x1="0" y1="164" x2="444" y2="164" stroke="#e2e8f0"/>

      <text x="12" y="192" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="700" fill="#92400e">南向435收回改纵列 V1–V3（9组）</text>
      <text x="432" y="192" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="18" font-weight="800" fill="#b45309">14.90 延米</text>
      <text x="12" y="214" font-family="Inter, Arial, sans-serif" font-size="14" fill="#64748b">改3组竖列净增+1.4m，留90cm×80cm南门通道</text>
      <line x1="0" y1="230" x2="444" y2="230" stroke="#0f172a" stroke-width="2"/>

      <text x="12" y="264" font-family="Inter, Arial, sans-serif" font-size="20" font-weight="800" fill="#0f172a">TOTAL / 总计 114 组</text>
      <text x="432" y="264" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="24" font-weight="800" fill="#1d4ed8">172.40 m</text>

      <!-- Capacity KPI cards -->
      <g transform="translate(0, 286)">
        <rect x="0" y="0" width="140" height="74" rx="6" fill="#0f172a"/>
        <text x="70" y="32" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="#38bdf8">+144.9%</text>
        <text x="70" y="54" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="13" fill="#cbd5e1">较初始44组提升</text>

        <rect x="152" y="0" width="140" height="74" rx="6" fill="#1e293b"/>
        <text x="222" y="32" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="#fbbf24">517.2 m²</text>
        <text x="222" y="54" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="13" fill="#cbd5e1">层板总面积(5层)</text>

        <rect x="304" y="0" width="140" height="74" rx="6" fill="#1e3a8a"/>
        <text x="374" y="32" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="#93c5fd">258.6 m³</text>
        <text x="374" y="54" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="13" fill="#dbeafe">货架包络体积</text>
      </g>
    </g>

    <!-- Symbols & Legend -->
    <g transform="translate(24, 725)">
      <rect x="0" y="0" width="444" height="36" fill="#f1f5f9" stroke="#cbd5e1"/>
      <text x="14" y="24" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="800" fill="#0f172a" letter-spacing="1">SYMBOLS &amp; LEGEND / 图例说明</text>

      <rect x="14" y="54" width="42" height="16" fill="#dbeafe" stroke="#1e3a8a" stroke-width="1.8"/><rect x="14" y="65" width="42" height="5" fill="#1d4ed8"/>
      <text x="72" y="68" font-family="Inter, Arial, sans-serif" font-size="17" fill="#334155">2000×600×2500 Standard Bay (主规格 2m)</text>

      <rect x="14" y="92" width="42" height="16" fill="#ccfbf1" stroke="#115e59" stroke-width="1.8"/><rect x="14" y="103" width="42" height="5" fill="#0f766e"/>
      <text x="72" y="106" font-family="Inter, Arial, sans-serif" font-size="17" fill="#334155">1500 / 1200×600×2500 (补齐规格)</text>

      <rect x="14" y="130" width="42" height="16" fill="#fefce8" stroke="#b45309" stroke-width="1.5" stroke-dasharray="4,3"/>
      <text x="72" y="144" font-family="Inter, Arial, sans-serif" font-size="17" fill="#334155">Former TETTOIA Merged Area (已打通原棚屋)</text>

      <rect x="14" y="168" width="42" height="18" rx="9" fill="#ffffff" stroke="#0284c7" stroke-width="1.4"/>
      <text x="35" y="182" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="11" font-weight="700" fill="#0369a1">90cm</text>
      <text x="72" y="182" font-family="Inter, Arial, sans-serif" font-size="17" fill="#334155">Clear Picking Aisle Width (通道净宽标注)</text>

      <line x1="14" y1="214" x2="56" y2="214" stroke="#0ea5e9" stroke-width="2.2" stroke-dasharray="8,6"/>
      <text x="72" y="220" font-family="Inter, Arial, sans-serif" font-size="17" fill="#334155">Primary Picking Corridor (主要拣货动线)</text>
    </g>

    <!-- Engineering Notes -->
    <g transform="translate(24, 995)">
      <rect x="0" y="0" width="444" height="36" fill="#f1f5f9" stroke="#cbd5e1"/>
      <text x="14" y="24" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="800" fill="#0f172a" letter-spacing="1">OPTIMIZATION HIGHLIGHTS / 核心增容逻辑</text>

      <text x="12" y="66" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="700" fill="#0f172a">1. 空间置换：435 空间移入 355 主入口 (+7.7m²)</text>
      <text x="12" y="90" font-family="Inter, Arial, sans-serif" font-size="15" fill="#475569">W5–W8 统一内缩至 x=200，在西侧 355 主门内</text>
      <text x="12" y="112" font-family="Inter, Arial, sans-serif" font-size="15" fill="#475569">形成 2.00×3.84m (7.68m²) 整块装卸备货坪。</text>

      <text x="12" y="150" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="700" fill="#0f172a">2. 收回435区改3组南向纵列反补容量 (+1.4m)</text>
      <text x="12" y="174" font-family="Inter, Arial, sans-serif" font-size="15" fill="#475569">原南区改用 V1–V3 纵列深入至 y=1505，反超原</text>
      <text x="12" y="196" font-family="Inter, Arial, sans-serif" font-size="15" fill="#475569">横排 1.4m，并留 90cm 通道保障南门次要进出。</text>

      <text x="12" y="234" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="700" fill="#0f172a">3. 全向≥72cm通道 + 四门与WC全通 (1cm BFS)</text>
      <text x="12" y="258" font-family="Inter, Arial, sans-serif" font-size="15" fill="#475569">355主入口直连所有西排与72cm脊柱主道；东门</text>
      <text x="12" y="280" font-family="Inter, Arial, sans-serif" font-size="15" fill="#475569">留78cm、WC入口留120cm、南门留90×80cm。</text>

      <text x="12" y="318" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="700" fill="#0f172a">4. 备货扩容同时仍超旧103组 +2.70m (517.2m²)</text>
      <text x="12" y="342" font-family="Inter, Arial, sans-serif" font-size="15" fill="#475569">114组合计172.40延米，库区净地192.97m²投影</text>
      <text x="12" y="364" font-family="Inter, Arial, sans-serif" font-size="15" fill="#475569">占53.6%，比旧103组还多2.70m且带355大备货区。</text>
    </g>

    <!-- Scale Bar & Orientation -->
    <g transform="translate(24, 1435)">
      <text x="0" y="0" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="700" fill="#64748b" letter-spacing="1.5">GRAPHIC SCALE (METERS)</text>
      <g transform="translate(0, 18)">
        <rect x="0" y="0" width="60" height="14" fill="#0f172a" stroke="#0f172a"/><rect x="60" y="0" width="60" height="14" fill="#ffffff" stroke="#0f172a"/><rect x="120" y="0" width="60" height="14" fill="#0f172a" stroke="#0f172a"/><rect x="180" y="0" width="120" height="14" fill="#ffffff" stroke="#0f172a"/>
        <text x="0" y="34" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="600" fill="#334155">0</text><text x="60" y="34" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="600" fill="#334155">1m</text><text x="120" y="34" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="600" fill="#334155">2m</text><text x="180" y="34" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="600" fill="#334155">3m</text><text x="300" y="34" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="600" fill="#334155">5m</text>
      </g>
      <g transform="translate(392, 22)">
        <circle cx="0" cy="0" r="34" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/><polygon points="0,-26 8,4 0,-2 -8,4" fill="#0f172a"/><polygon points="0,26 8,4 0,-2 -8,4" fill="#cbd5e1"/><text x="0" y="-38" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="800" fill="#0f172a">REAR</text><text x="0" y="52" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="13" font-weight="700" fill="#64748b">STREET</text>
      </g>
    </g>

    <g transform="translate(24, 1735)">
      <line x1="0" y1="0" x2="444" y2="0" stroke="#0f172a" stroke-width="2"/>
      <text x="0" y="34" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="700" fill="#64748b">DRAWING NO.</text>
      <text x="0" y="62" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="#0f172a">A-202 · 355 MAIN</text>
      <text x="235" y="34" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="700" fill="#64748b">CAPACITY</text>
      <text x="235" y="62" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="#1d4ed8">114 组 · 517.2 m²</text>
    </g>
  </g>
</svg>'''

    with open(SVG_PATH, "w", encoding="utf-8") as f:
        f.write(svg)
    print("Wrote:", SVG_PATH)


if __name__ == "__main__":
    build_svg()

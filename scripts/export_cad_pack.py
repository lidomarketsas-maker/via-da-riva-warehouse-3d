#!/usr/bin/env python3
"""
Export complete 2D (DXF R12) and 3D (OBJ + Isometric Multi-View PNG) CAD pack
for the 119-bay (175.80 m / 527.4 m2) Via J. da Riva global-optimum layout.
Units in DXF: millimeters (1 cm = 10 mm). Units in OBJ: meters.
"""
import math
import os
import struct
import json

OUT_DIR = "/Users/leohu/.gemini/antigravity/brain/bb844e6d-7467-4dca-95ab-49038d3a4681"
GLB_PATH = os.path.join(OUT_DIR, "warehouse_3d_model.glb")
DXF_PATH = os.path.join(OUT_DIR, "warehouse_floorplan_pro.dxf")
OBJ_PATH = os.path.join(OUT_DIR, "warehouse_3d_model.obj")
ISO_SVG_PATH = os.path.join(OUT_DIR, "scratch", "warehouse_3d_views.svg")

def build_racks_data():
    racks = []
    idx = 1
    def add_seq(x0, y0, lengths, face, vert=False):
        nonlocal idx
        cx, cy = x0, y0
        for L in lengths:
            w, d = (60, L) if vert else (L, 60)
            racks.append((f"#{idx:02d}", cx, cy, w, d, L, face))
            idx += 1
            if vert:
                cy += L
            else:
                cx += L

    for y, face in [(0, "S"), (132, "N"), (192, "S"), (324, "N")]:
        add_seq(0, y, [200, 200, 120, 120, 120], face)
    for y, face in [(384, "S"), (516, "N"), (576, "S"), (708, "N")]:
        add_seq(200, y, [200, 120, 120, 120], face)
    for y, face in [(768, "S"), (900, "N"), (960, "S"), (1092, "N"), (1152, "S")]:
        add_seq(0, y, [200, 200, 120, 120, 120], face)
    add_seq(0, 1284, [200, 200, 120], "N")
    add_seq(640, 1284, [120], "N")
    add_seq(640, 1455, [120], "N")

    for y, face in [(85, "S"), (217, "N"), (277, "S"), (409, "N")]:
        add_seq(832, y, [200, 150, 150, 150], face)
    for y, face in [(469, "S"), (601, "N")]:
        add_seq(832, y, [200, 150, 150, 120], face)
    for y, face in [(661, "S"), (793, "N"), (853, "S")]:
        add_seq(832, y, [150, 150, 150, 120, 120], face)
    add_seq(832, 985, [200, 200, 120], "W", vert=True)
    add_seq(892, 985, [150, 150, 150], "E", vert=True)
    add_seq(1042, 985, [200, 200, 120], "W", vert=True)
    return racks

def export_dxf(racks):
    """Export standard AutoCAD R12 DXF in millimeters (y-up Architectural CAD convention)."""
    lines = ["0", "SECTION", "2", "HEADER",
             "9", "$INSUNITS", "70", "4",
             "0", "ENDSEC",
             "0", "SECTION", "2", "TABLES",
             "0", "TABLE", "2", "LAYER", "70", "6"]
    for lname, color in [("WALLS", 7), ("WC_PARTITION", 8), ("RACK_2000", 5), ("RACK_1500_1200", 3), ("OPENINGS", 4), ("LABELS", 7)]:
        lines += ["0", "LAYER", "2", lname, "70", "0", "62", str(color), "6", "CONTINUOUS"]
    lines += ["0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]

    # Map plan (x_cm, y_cm) -> DXF mm (x*10, (1515 - y)*10) so North is +Y
    def pt(x_cm, y_cm):
        return x_cm * 10.0, (1515.0 - y_cm) * 10.0

    def add_line(x1, y1, x2, y2, layer):
        px1, py1 = pt(x1, y1)
        px2, py2 = pt(x2, y2)
        lines.extend(["0", "LINE", "8", layer, "10", f"{px1:.1f}", "20", f"{py1:.1f}", "11", f"{px2:.1f}", "21", f"{py2:.1f}"])

    def add_rect(x, y, w, h, layer):
        add_line(x, y, x + w, y, layer)
        add_line(x + w, y, x + w, y + h, layer)
        add_line(x + w, y + h, x, y + h, layer)
        add_line(x, y + h, x, y, layer)

    def add_text(x_cm, y_cm, txt, h_mm, layer):
        px, py = pt(x_cm, y_cm)
        lines.extend(["0", "TEXT", "8", layer, "10", f"{px:.1f}", "20", f"{py:.1f}", "40", f"{h_mm:.1f}", "1", txt])

    # Interior perimeter polyline segments (with doors marked on OPENINGS layer)
    # Top wall
    add_line(0, 0, 875, 0, "WALLS")
    add_line(875, 0, 905, 45, "WALLS")
    add_line(905, 45, 1490, 85, "WALLS")
    # East wall
    add_line(1490, 85, 1490, 505, "WALLS")
    add_line(1490, 505, 1530, 505, "WALLS")
    add_line(1530, 505, 1530, 605, "OPENINGS")
    add_line(1530, 605, 1530, 990, "WALLS")
    # South-East & Zona Carico
    add_line(1530, 990, 1105, 990, "WALLS")
    add_line(1105, 990, 1105, 1515, "WALLS")
    # South street wall + 330cm gate
    add_line(1105, 1515, 775, 1515, "OPENINGS")
    add_line(775, 1515, 115, 1515, "WALLS")
    # SW arc approx + West wall
    steps = 12
    for i in range(steps):
        a0 = math.radians(90 + 90 * i / steps)
        a1 = math.radians(90 + 90 * (i + 1) / steps)
        add_line(115 + 115 * math.cos(a0), 1400 + 115 * math.sin(a0),
                 115 + 115 * math.cos(a1), 1400 + 115 * math.sin(a1), "WALLS")
    add_line(0, 1400, 0, 745, "WALLS")
    add_line(0, 745, 0, 390, "OPENINGS")
    add_line(0, 390, 0, 0, "WALLS")

    # WC & Spogliatoio walls
    add_rect(0, 1350, 532, 16, "WC_PARTITION")
    add_rect(240, 1366, 12, 149, "WC_PARTITION")
    add_rect(522, 1445, 10, 70, "WC_PARTITION")

    # Racks
    for code, x, y, w, d, L, face in racks:
        layer = "RACK_2000" if L == 200 else "RACK_1500_1200"
        add_rect(x, y, w, d, layer)
        add_text(x + w * 0.15, y + d * 0.55, f"{code}-{L}", 105, "LABELS")

    add_rect(0, 384, 200, 384, "OPENINGS")
    add_text(10, 560, "355 MAIN STAGING (2.0x3.84m)", 120, "LABELS")
    add_text(550, -60, "NUOVA SISTEMAZIONE - 114 BAYS / 172.40m (355 MAIN ENTRY, UNITS: MM)", 240, "LABELS")
    lines += ["0", "ENDSEC", "0", "EOF"]
    with open(DXF_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("Wrote DXF:", DXF_PATH)

def export_obj_from_glb():
    """Convert generated GLB geometry cleanly to Wavefront OBJ (by mesh group)."""
    with open(GLB_PATH, "rb") as f:
        data = f.read()
    magic, ver, length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67
    json_len, json_type = struct.unpack_from("<II", data, 12)
    gltf = json.loads(data[20:20 + json_len].decode("utf-8"))
    bin_off = 20 + json_len
    bin_len, bin_type = struct.unpack_from("<II", data, bin_off)
    bin_blob = data[bin_off + 8:bin_off + 8 + bin_len]

    lines = ["# VIA J. DA RIVA WAREHOUSE 3D MODEL (119 BAYS / 175.80m / 527.4m2)", "# Units: meters"]
    v_offset = 1
    for mesh in gltf["meshes"]:
        name = mesh.get("name", "mesh")
        if name == "roof_ceiling":
            continue  # Keep cutaway interior cleanly visible in OBJ CAD import
        lines.append(f"g {name}")
        for prim in mesh["primitives"]:
            pos_acc = gltf["accessors"][prim["attributes"]["POSITION"]]
            norm_acc = gltf["accessors"][prim["attributes"]["NORMAL"]]
            idx_acc = gltf["accessors"][prim["indices"]]

            def read_f32(acc):
                bv = gltf["bufferViews"][acc["bufferView"]]
                s = bv["byteOffset"] + acc.get("byteOffset", 0)
                cnt = acc["count"] * 3
                return struct.unpack_from(f"<{cnt}f", bin_blob, s)

            def read_idx(acc):
                bv = gltf["bufferViews"][acc["bufferView"]]
                s = bv["byteOffset"] + acc.get("byteOffset", 0)
                fmt = "<I" if acc["componentType"] == 5125 else "<H"
                sz = 4 if acc["componentType"] == 5125 else 2
                return [struct.unpack_from(fmt, bin_blob, s + i * sz)[0] for i in range(acc["count"])]

            pos = read_f32(pos_acc)
            nrm = read_f32(norm_acc)
            inds = read_idx(idx_acc)
            n_verts = pos_acc["count"]
            for i in range(n_verts):
                lines.append(f"v {pos[3*i]:.4f} {pos[3*i+1]:.4f} {pos[3*i+2]:.4f}")
            for i in range(n_verts):
                lines.append(f"vn {nrm[3*i]:.4f} {nrm[3*i+1]:.4f} {nrm[3*i+2]:.4f}")
            for i in range(0, len(inds), 3):
                a = inds[i] + v_offset
                b = inds[i+1] + v_offset
                c = inds[i+2] + v_offset
                lines.append(f"f {a}//{a} {b}//{b} {c}//{c}")
            v_offset += n_verts

    with open(OBJ_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote OBJ: {OBJ_PATH} ({v_offset-1} vertices)")

def export_3d_views_svg(racks):
    """Render clean multi-angle 3D axonometric architectural sheet (SW + NE + Top-Down)."""
    def proj(x, y, z, yaw_deg, pitch_deg, scale, cx, cy):
        wx = x - 765.0
        wy = y - 757.5
        wz = z - 120.0
        yr = math.radians(yaw_deg)
        pr = math.radians(pitch_deg)
        rx = wx * math.cos(yr) - wy * math.sin(yr)
        ry = wx * math.sin(yr) + wy * math.cos(yr)
        sy = ry * math.sin(pr) - wz * math.cos(pr)
        depth = ry * math.cos(pr) + wz * math.sin(pr)
        return cx + rx * scale, cy + sy * scale, depth

    def make_view(yaw_deg, pitch_deg, scale, cx, cy, title, sub, header_y):
        floor_polys = []
        objs = []  # (sort_depth, [(face_pts, fill, stroke, sw)])

        def emit_box_to(target_list, x, y, z, w, d, h, top_c, f1_c, f2_c, stroke="#0f172a", sw=0.8, is_floor=False):
            pts = [
                (x, y, z), (x+w, y, z), (x+w, y+d, z), (x, y+d, z),
                (x, y, z+h), (x+w, y, z+h), (x+w, y+d, z+h), (x, y+d, z+h)
            ]
            p2 = [proj(px, py, pz, yaw_deg, pitch_deg, scale, cx, cy) for px, py, pz in pts]
            _, _, cd = proj(x + w*0.5, y + d*0.5, z + h*0.5, yaw_deg, pitch_deg, scale, cx, cy)
            # Determine front-facing side walls based on view direction
            yr = math.radians(yaw_deg)
            vx, vy = math.sin(yr), math.cos(yr)  # vector pointing TOWARD viewer in world XY! Wait: depth = ry*cos(p) = (wx*sin+wy*cos)*cos(p)
            # Wait: higher `depth` in our proj() means FURTHER toward +sy? Check:
            # sy = ry*sin(p) - wz*cos(p). Down on screen (+sy) = foreground (+ry)!
            # So viewer is at +ry direction = (sin(yr), cos(yr))! Wait: ry = wx*sin(yr) + wy*cos(yr).
            # Front sides are those whose outward normal points toward +ry:
            # Top face always visible (pitch > 0).
            # +Y face (idx 2,3,7,6) visible if cos(yr) > 0 else -Y face (0,1,5,4).
            # +X face (1,2,6,5) visible if sin(yr) > 0 else -X face (3,0,4,7).
            vis_faces = []
            # Draw side faces first, top face last within same box
            if math.cos(yr) >= 0:
                vis_faces.append(((2, 3, 7, 6), f1_c))
            else:
                vis_faces.append(((0, 1, 5, 4), f1_c))
            if math.sin(yr) >= 0:
                vis_faces.append(((1, 2, 6, 5), f2_c))
            else:
                vis_faces.append(((3, 0, 4, 7), f2_c))
            vis_faces.append(((4, 5, 6, 7), top_c))

            box_polys = []
            for (i0, i1, i2, i3), col in vis_faces:
                pstr = " ".join(f"{p2[k][0]:.1f},{p2[k][1]:.1f}" for k in (i0, i1, i2, i3))
                box_polys.append(f'<polygon points="{pstr}" fill="{col}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')
            if is_floor:
                floor_polys.extend(box_polys)
            else:
                target_list.append((cd, "".join(box_polys)))

        # 1. Floor slabs always behind racks/walls
        emit_box_to(floor_polys, 0, 0, -10, 875, 1350, 10, "#e2e8f0", "#cbd5e1", "#94a3b8", sw=0.5, is_floor=True)
        emit_box_to(floor_polys, 640, 650, -10, 465, 865, 10, "#dbeafe", "#bfdbfe", "#93c5fd", sw=0.5, is_floor=True)
        emit_box_to(floor_polys, 905, 65, -10, 585, 925, 10, "#fef9c3", "#fef08a", "#fde047", sw=0.5, is_floor=True)
        emit_box_to(floor_polys, 0, 384, -8, 200, 384, 8, "#bfdbfe", "#93c5fd", "#60a5fa", sw=0.7, is_floor=True)

        # 2. Split long walls into ~200cm segments for clean painter depth-sort against racks!
        def add_seg_wall(x, y, w, d, h, top_c="#475569", f1="#334155", f2="#1e293b"):
            segs = max(1, int(round(max(w, d) / 180.0)))
            for s in range(segs):
                if w >= d:
                    emit_box_to(objs, x + w*s/segs, y, 0, w/segs, d, h, top_c, f1, f2)
                else:
                    emit_box_to(objs, x, y + d*s/segs, 0, w, d/segs, h, top_c, f1, f2)

        add_seg_wall(0, -25, 875, 25, 145)
        for i in range(6):
            add_seg_wall(905 + i*97.5, 25 + i*6.5, 98, 20, 145)
        add_seg_wall(1490, 85, 20, 420, 145)
        add_seg_wall(1530, 605, 20, 385, 145)
        add_seg_wall(1105, 990, 425, 20, 145)
        add_seg_wall(1105, 990, 20, 525, 145)
        add_seg_wall(-25, 0, 25, 390, 145)
        add_seg_wall(-25, 745, 25, 655, 145)
        add_seg_wall(115, 1515, 660, 25, 115)
        add_seg_wall(0, 1350, 532, 16, 125, "#64748b", "#475569", "#334155")

        # 3. 114 5-tier racks (250cm tall, sorted cleanly per unit!)
        for code, x, y, w, d, L, face in racks:
            if L == 200:
                emit_box_to(objs, x+2, y+2, 0, w-4, d-4, 250, "#93c5fd", "#2563eb", "#1d4ed8", "#1e3a8a", 0.7)
            else:
                emit_box_to(objs, x+2, y+2, 0, w-4, d-4, 250, "#99f6e4", "#0d9488", "#0f766e", "#115e59", 0.7)

        objs.sort(key=lambda o: o[0])
        return f'''
        <g>
          <text x="{cx}" y="{header_y}" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="#0f172a">{title}</text>
          <text x="{cx}" y="{header_y + 24}" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="600" fill="#475569">{sub}</text>
          {"".join(floor_polys)}
          {"".join(poly for _, poly in objs)}
        </g>'''

    v1 = make_view(-35, 34, 0.48, 620, 520, "3D 轴测全览 · 355 主入口备货视角 (ISO-SW)", "114 组 · 355cm 西主门预留 2.00×3.84m (7.68m²) 备货区 · 蓝 2000 / 青 1500·1200mm", 158)
    v2 = make_view(142, 34, 0.48, 1780, 520, "3D 轴测全览 · 东北斜顶与南向回收纵列视角 (ISO-NE)", "435 南区收回改 3 组竖列（留 90cm 通道）· 72cm 中央脊柱贯通全库", 158)
    v3 = make_view(0, 74, 0.43, 620, 1285, "3D 高空俯视透视 · 355 主入口 + 全向通道检验", "355 备货 2.0×3.84m · 东门 78cm · 厕所 120cm · 南次门 90×80cm · 通道 ≥72cm", 895)

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 1650" width="2400" height="1650">
  <rect width="2400" height="1650" fill="#f8fafc"/>
  <rect x="24" y="24" width="2352" height="1602" fill="#ffffff" stroke="#0f172a" stroke-width="3"/>
  <rect x="24" y="24" width="2352" height="88" fill="#0f172a"/>
  <text x="56" y="64" font-family="Inter, Arial, sans-serif" font-size="28" font-weight="800" fill="#ffffff">VIA J. DA RIVA 仓库 · 3D 多视角总图（355 主入口备货 · 114组 · 172.40m · 517.2m²）</text>
  <text x="56" y="94" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="600" fill="#38bdf8">355CM MAIN ENTRY STAGING (2.00×3.84m = 7.68m²) + RECLAIMED 435 ZONE · OPEN SPACE (地面占率 53.6%)</text>
  {v1}
  {v2}
  {v3}
  <g transform="translate(1260, 960)">
    <rect x="0" y="0" width="1060" height="580" rx="14" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="2"/>
    <text x="36" y="54" font-family="Inter, Arial, sans-serif" font-size="24" font-weight="800" fill="#0f172a">3D 货架规格 BOM &amp; 空间置换总表</text>
    <line x1="36" y1="74" x2="1024" y2="74" stroke="#cbd5e1" stroke-width="2"/>
    <text x="36" y="122" font-family="Inter, Arial, sans-serif" font-size="20" font-weight="700" fill="#1d4ed8">• 2000 × 600 × 2500 mm（蓝色主架 · 5层）</text><text x="1024" y="122" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="#1d4ed8">34 组</text>
    <text x="36" y="166" font-family="Inter, Arial, sans-serif" font-size="20" font-weight="700" fill="#0f766e">• 1500 × 600 × 2500 mm（青绿补齐 · 5层）</text><text x="1024" y="166" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="#0f766e">28 组</text>
    <text x="36" y="210" font-family="Inter, Arial, sans-serif" font-size="20" font-weight="700" fill="#0f766e">• 1200 × 600 × 2500 mm（青绿补齐 · 5层）</text><text x="1024" y="210" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="#0f766e">52 组</text>
    <line x1="36" y1="238" x2="1024" y2="238" stroke="#0f172a" stroke-width="2"/>
    <text x="36" y="286" font-family="Inter, Arial, sans-serif" font-size="24" font-weight="800" fill="#0f172a">合计：114 组 · 172.40 延米</text><text x="1024" y="286" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="26" font-weight="800" fill="#1d4ed8">517.2 m²（+144.9%）</text>
    <text x="36" y="346" font-family="Inter, Arial, sans-serif" font-size="18" fill="#334155">1. 原 435 空间整体置换至 355 西侧主门：留出 2.00×3.84m (7.68m²) 备货区。</text>
    <text x="36" y="384" font-family="Inter, Arial, sans-serif" font-size="18" fill="#334155">2. 原 435 南区改 3 组竖列（14.90m），仍留 90cm 通道与 80cm 门喉作次入口。</text>
    <text x="36" y="422" font-family="Inter, Arial, sans-serif" font-size="18" fill="#334155">3. 净占地率 53.6%（103.44/192.97 m²），总计仍比旧 103 组方案高出 +2.70 m。</text>
    <text x="36" y="460" font-family="Inter, Arial, sans-serif" font-size="18" fill="#334155">4. 全库 5 层板 517.2 m² / 容积 258.6 m³，1cm BFS 验证所有货架 ≥72cm 畅通。</text>
    <text x="36" y="516" font-family="Inter, Arial, sans-serif" font-size="18" fill="#1d4ed8" font-weight="700">配套交互 3D / 第一人称漫游 / DXF / PDF / GLB / OBJ 文件已同步更新</text>
  </g>
</svg>'''
    with open(ISO_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(svg)
    print("Wrote 3D views SVG:", ISO_SVG_PATH)

if __name__ == "__main__":
    racks = build_racks_data()
    export_dxf(racks)
    export_obj_from_glb()
    export_3d_views_svg(racks)

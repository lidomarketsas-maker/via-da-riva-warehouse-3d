#!/usr/bin/env python3
"""Build a watertight, PBR-colored glTF 2.0 binary (.glb) 3D model of the warehouse and 44 racks."""

import json
import math
import os
import struct
import numpy as np

OUT_DIR = "/Users/leohu/.gemini/antigravity/brain/bb844e6d-7467-4dca-95ab-49038d3a4681"
GLB_PATH = os.path.join(OUT_DIR, "warehouse_3d_model.glb")

# Center origin in cm -> meters (Y-up: X=East, Y=Up, Z=South)
CX, CY = 765.0, 770.0


class MeshBuilder:
    def __init__(self):
        self.positions = []
        self.normals = []
        self.indices = []

    def add_box(self, x0, y0, z0, dx, dy, dz):
        """Add an axis-aligned box in plan cm (x=East, y=South, z=Up) converted to glTF meters (Y-up)."""
        ax0, ax1 = (x0 - CX) / 100.0, (x0 + dx - CX) / 100.0
        ay0, ay1 = z0 / 100.0, (z0 + dy * 0 + dz) / 100.0
        az0, az1 = (y0 - CY) / 100.0, (y0 + dy - CY) / 100.0
        # 6 faces with outward CCW winding in right-handed (X, Y, Z)
        faces = [
            # +Y (top)
            ((ax0, ay1, az1), (ax1, ay1, az1), (ax1, ay1, az0), (ax0, ay1, az0), (0, 1, 0)),
            # -Y (bottom)
            ((ax0, ay0, az0), (ax1, ay0, az0), (ax1, ay0, az1), (ax0, ay0, az1), (0, -1, 0)),
            # +X (east)
            ((ax1, ay0, az1), (ax1, ay0, az0), (ax1, ay1, az0), (ax1, ay1, az1), (1, 0, 0)),
            # -X (west)
            ((ax0, ay0, az0), (ax0, ay0, az1), (ax0, ay1, az1), (ax0, ay1, az0), (-1, 0, 0)),
            # +Z (south)
            ((ax0, ay0, az1), (ax1, ay0, az1), (ax1, ay1, az1), (ax0, ay1, az1), (0, 0, 1)),
            # -Z (north)
            ((ax1, ay0, az0), (ax0, ay0, az0), (ax0, ay1, az0), (ax1, ay1, az0), (0, 0, -1)),
        ]
        for v0, v1, v2, v3, n in faces:
            base = len(self.positions)
            self.positions.extend([v0, v1, v2, v3])
            self.normals.extend([n, n, n, n])
            self.indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    def add_curved_wall_arc(self, cx, cy, r_in, r_out, z0, dz, start_deg, end_deg, steps=16):
        """Approximate the curved SW street corner wall with faceted quad prisms."""
        angles = np.linspace(math.radians(start_deg), math.radians(end_deg), steps + 1)
        y_bot, y_top = z0 / 100.0, (z0 + dz) / 100.0
        for i in range(steps):
            a0, a1 = angles[i], angles[i + 1]
            # points in plan cm -> gltf XZ
            def pt(r, a):
                return ((cx + r * math.cos(a) - CX) / 100.0, (cy + r * math.sin(a) - CY) / 100.0)

            i0x, i0z = pt(r_in, a0)
            i1x, i1z = pt(r_in, a1)
            o0x, o0z = pt(r_out, a0)
            o1x, o1z = pt(r_out, a1)

            am = 0.5 * (a0 + a1)
            nx_out, nz_out = math.cos(am), math.sin(am)
            quads = [
                # Top
                ((i0x, y_top, i0z), (o0x, y_top, o0z), (o1x, y_top, o1z), (i1x, y_top, i1z), (0, 1, 0)),
                # Bottom
                ((i1x, y_bot, i1z), (o1x, y_bot, o1z), (o0x, y_bot, o0z), (i0x, y_bot, i0z), (0, -1, 0)),
                # Outer curve
                ((o0x, y_bot, o0z), (o1x, y_bot, o1z), (o1x, y_top, o1z), (o0x, y_top, o0z), (nx_out, 0, nz_out)),
                # Inner curve
                ((i1x, y_bot, i1z), (i0x, y_bot, i0z), (i0x, y_top, i0z), (i1x, y_top, i1z), (-nx_out, 0, -nz_out)),
            ]
            for v0, v1, v2, v3, n in quads:
                base = len(self.positions)
                self.positions.extend([v0, v1, v2, v3])
                self.normals.extend([n, n, n, n])
                self.indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])


def build_glb():
    groups = {}

    def g(name):
        if name not in groups:
            groups[name] = MeshBuilder()
        return groups[name]

    # 1. Floor Slabs (z = -12..0 cm) — Continuous Open Space + Consolidated Front Staging Bay
    g("floor_deposito").add_box(0, 0, -12, 875, 650, 12)
    g("floor_deposito").add_box(875, 45, -12, 30, 605, 12)
    g("floor_deposito").add_box(0, 650, -12, 1105, 695, 12)
    g("floor_deposito").add_box(0, 1345, -12, 700, 5, 12)
    g("floor_deposito").add_box(640, 1345, -12, 465, 170, 12)
    g("floor_carico").add_box(-35, 384, -11.6, 235, 384, 12)  # 355cm Main Entry 2.00x3.84m staging pad
    g("floor_tettoia").add_box(905, 65, -12, 585, 440, 12)
    g("floor_tettoia").add_box(905, 505, -12, 625, 145, 12)
    g("floor_tettoia").add_box(1105, 650, -12, 425, 340, 12)
    g("floor_wc").add_box(0, 1365, -12, 640, 150, 12)

    colliders = []
    def add_col(x0, y0, dx, dy, tag="wall"):
        colliders.append([
            round((x0 - CX) / 100.0, 3),
            round((y0 - CY) / 100.0, 3),
            round((x0 + dx - CX) / 100.0, 3),
            round((y0 + dy - CY) / 100.0, 3),
            tag,
        ])

    # 2. Structural Masonry Walls (heights match surveyed H 3.50 / 3.20 / 2.80 m)
    w = g("wall_masonry")
    # North wall of DEPOSITO (left solid + high window sill/lintel + NE corner)
    w.add_box(-30, -30, 0, 495, 30, 340); add_col(-30, -30, 495, 30)
    w.add_box(465, -30, 0, 360, 30, 195); add_col(465, -30, 360, 30)       # sill below window
    w.add_box(465, -30, 295, 360, 30, 45)      # lintel above window
    w.add_box(825, -30, 0, 80, 30, 340); add_col(825, -30, 80, 30)
    w.add_box(875, 0, 0, 30, 45, 340); add_col(875, 0, 30, 45)

    # Open Space: Yellow-to-White separating wall & East window (x=875..905, y=45..650) completely removed!

    # West wall (upper + header over 355cm gate + lower straight down to arc start)
    w.add_box(-30, 0, 0, 30, 390, 320); add_col(-30, 0, 30, 390)
    w.add_box(-30, 390, 275, 30, 355, 45)      # lintel over 355cm west gate
    w.add_box(-30, 745, 0, 30, 655, 320); add_col(-30, 745, 30, 655)       # straight down to y=1400
    # Curved SW corner (center=(115, 1400), r_in=115, r_out=145, angles 180->90 deg)
    w.add_curved_wall_arc(115, 1400, 115, 145, 0, 300, 90, 180, steps=18)
    add_col(-30, 1395, 145, 150)

    # South wall along VIA J. DA RIVA (from x=115 to x=775, stopping before 435cm street bay)
    w.add_box(115, 1515, 0, 660, 32, 300); add_col(115, 1515, 660, 32)
    w.add_box(775, 1515, 255, 330, 32, 45)     # header beam over 435cm drive-in gate

    # Open Space: central L-pier, middle columns, and glazed partition removed

    # Glazed window (North clerestory only)
    gl = g("glass_glazing")
    gl.add_box(465, -20, 195, 360, 10, 100)    # North clerestory glass

    # WC & Spogliatoio walls (2.70m ceiling enclosure; doorway x=532..640 unobstructed)
    pt = g("wall_partition")
    pt.add_box(0, 1350, 0, 532, 16, 270); add_col(0, 1350, 532, 16, "wc")
    pt.add_box(240, 1366, 0, 12, 149, 270); add_col(240, 1366, 12, 149, "wc")
    pt.add_box(522, 1445, 0, 10, 70, 270); add_col(522, 1445, 10, 70, "wc")

    # East wall of ZONA CARICO (H 2.80m) & TETTOIA (H 3.20m) — exact interior face coordinates
    w.add_box(1105, 990, 0, 20, 560, 280); add_col(1105, 990, 20, 560)      # 525cm right wall of Zona Carico (interior face x=1105)
    w.add_box(1105, 990, 0, 445, 20, 300); add_col(1105, 990, 445, 20)      # 425cm south wall of Tettoia (interior face y=990)
    w.add_box(1530, 605, 0, 20, 405, 320); add_col(1530, 605, 20, 405)      # 395cm east wall (interior face x=1530)
    w.add_box(1490, 85, 0, 20, 420, 320); add_col(1490, 85, 20, 420)       # upper east wall of Tettoia (interior face x=1490)
    w.add_box(1490, 490, 0, 60, 15, 320); add_col(1490, 490, 60, 15)       # 60cm step-out nib
    w.add_box(1530, 505, 240, 20, 100, 80)     # lintel over east side door
    # North sloped wall of Tettoia (stepped clean masonry segments, south face 45->85cm)
    for i in range(6):
        sx = 905 + i * 97.5
        sy = 25 + i * 6.5
        w.add_box(sx, sy, 0, 98, 20, 320); add_col(sx, sy, 98, 20)

    # Toggleable Ceiling / Roof Deck & LED strips (aligned directly above aisles!)
    rf = g("roof_ceiling")
    rf.add_box(0, 0, 338, 880, 650, 8)
    rf.add_box(0, 650, 310, 1110, 865, 8)
    rf.add_box(880, 65, 316, 610, 440, 8)
    rf.add_box(880, 505, 316, 650, 485, 8)
    led = g("ceiling_led")
    for ly in (96, 288, 480, 672, 864, 1056, 1248):
        led.add_box(220, ly - 5, 298, 510, 10, 5)
    for ly in (181, 373, 565, 757, 949):
        led.add_box(860, ly - 5, 298, 590, 10, 5)
    led.add_box(791, 96, 298, 10, 1250, 5)
    led.add_box(992, 985, 276, 10, 480, 5)
    led.add_box(95, 430, 298, 12, 290, 5)     # Main 355cm staging lighting bar

    # 3. 3D Sanitary & Locker Fixtures in WC / SPOGLIATOIO
    lk = g("locker_slate")
    for i in range(6):
        lx = 254 + i * 45
        lk.add_box(lx, 1458, 0, 42, 54, 185)
    fx = g("fixture_ceramic")
    fx.add_box(5, 1368, 0, 95, 95, 10)        # corner shower tray
    fx.add_box(110, 1460, 0, 40, 50, 42)       # WC
    fx.add_box(174, 1472, 72, 50, 36, 16)      # washbasin

    # 4. 114 Mixed-Size 600mm-deep x 2500mm-tall (5-tier) Shelving Units (172.40m linear, 355 Main Staging)
    rb = g("rack_blue")
    rd = g("rack_deck_white")
    rt = g("rack_teal")

    def add_3d_rack(x, y, w_cm, h_cm, is_std=True):
        p = 5.0
        post_grp = rb if is_std else rt
        for px in (x, x + w_cm - p):
            for py in (y, y + h_cm - p):
                post_grp.add_box(px, py, 0, p, p, 250)
        # 5 shelf decks at z = 12, 71, 130, 189, 245 cm (3.5 cm thick)
        for z in (12, 71, 130, 189, 245):
            rd.add_box(x + 1, y + 1, z, w_cm - 2, h_cm - 2, 3.5)
            if w_cm >= h_cm:
                post_grp.add_box(x, y, z - 2, w_cm, 2.5, 5)
                post_grp.add_box(x, y + h_cm - 2.5, z - 2, w_cm, 2.5, 5)
            else:
                post_grp.add_box(x, y, z - 2, 2.5, h_cm, 5)
                post_grp.add_box(x + w_cm - 2.5, y, z - 2, 2.5, h_cm, 5)

    def add_3d_seq(x0, y0, lengths, vertical=False):
        cx, cy = x0, y0
        for L in lengths:
            w_cm, h_cm = (60, L) if vertical else (L, 60)
            add_3d_rack(cx, cy, w_cm, h_cm, is_std=(L == 200))
            if vertical:
                cy += L
            else:
                cx += L

        if vertical:
            add_col(x0, y0, 60, sum(lengths), "rack")
        else:
            add_col(x0, y0, sum(lengths), 60, "rack")

    # WEST BLOCK W1-W15 (66 units, 98.40m): 355cm West Main Staging (2.00m x 3.84m) at x=0..200, y=384..768
    for y in (0, 132, 192, 324):
        add_3d_seq(0, y, [200, 200, 120, 120, 120])
    for y in (384, 516, 576, 708):
        add_3d_seq(200, y, [200, 120, 120, 120])
    for y in (768, 900, 960, 1092, 1152):
        add_3d_seq(0, y, [200, 200, 120, 120, 120])
    add_3d_seq(0, 1284, [200, 200, 120])
    add_3d_seq(640, 1284, [120])
    add_3d_seq(640, 1455, [120])

    # EAST BLOCK E1-E9 (39 units, 59.10m): TETTOIA + North-East
    for y in (85, 217, 277, 409):
        add_3d_seq(832, y, [200, 150, 150, 150])
    for y in (469, 601):
        add_3d_seq(832, y, [200, 150, 150, 120])
    for y in (661, 793, 853):
        add_3d_seq(832, y, [150, 150, 150, 120, 120])

    # RECLAIMED SOUTH 435 ZONE V1-V3 (9 units, 14.90m): 3 vertical columns + 90cm secondary door corridor
    add_3d_seq(832, 985, [200, 200, 120], vertical=True)
    add_3d_seq(892, 985, [150, 150, 150], vertical=True)
    add_3d_seq(1042, 985, [200, 200, 120], vertical=True)

    def wp(name, x_cm, y_cm, eye_m, yaw, pitch=-0.04):
        return {
            "name": name,
            "x": round((x_cm - CX) / 100.0, 3),
            "y": eye_m,
            "z": round((y_cm - CY) / 100.0, 3),
            "yaw": yaw,
            "pitch": pitch,
        }

    waypoints = [
        wp("🚪 355主入口备货区 (2×3.84m)", -120, 576, 1.65, -1.57, -0.04),
        wp("📦 备货坪正对西区横道", 100, 480, 1.65, -1.57, -0.04),
        wp("📐 中央72cm脊柱纵道", 796, 750, 1.65, 0.0, -0.05),
        wp("🟨 东侧斜顶棚屋区", 1150, 373, 1.65, -1.57, -0.05),
        wp("➡️ 东门 100cm 通道口", 1620, 555, 1.65, 1.57, -0.04),
        wp("📐 原435收回南向纵道 (90cm)", 997, 1300, 1.65, 0.0, -0.05),
        wp("🚿 卫浴/更衣室走廊 (120cm)", 580, 1310, 1.65, 3.14, -0.06),
    ]

    # Material definitions (linear RGBA, roughness, metallic)
    mat_defs = {
        "floor_deposito": ([0.88, 0.90, 0.93, 1.0], 0.85, 0.0),
        "floor_carico": ([0.84, 0.90, 0.98, 1.0], 0.85, 0.0),
        "floor_tettoia": ([0.98, 0.94, 0.78, 1.0], 0.90, 0.0),
        "floor_wc": ([0.80, 0.96, 0.93, 1.0], 0.50, 0.0),
        "wall_masonry": ([0.26, 0.30, 0.36, 1.0], 0.90, 0.0),
        "wall_partition": ([0.42, 0.47, 0.54, 1.0], 0.85, 0.0),
        "glass_glazing": ([0.45, 0.78, 0.96, 0.45], 0.15, 0.1),
        "locker_slate": ([0.52, 0.58, 0.66, 1.0], 0.45, 0.5),
        "fixture_ceramic": ([0.97, 0.98, 0.99, 1.0], 0.25, 0.0),
        "rack_blue": ([0.08, 0.28, 0.76, 1.0], 0.38, 0.65),
        "rack_teal": ([0.05, 0.55, 0.52, 1.0], 0.38, 0.65),
        "rack_deck_white": ([0.90, 0.92, 0.95, 1.0], 0.45, 0.25),
        "roof_ceiling": ([0.78, 0.82, 0.88, 1.0], 0.75, 0.15),
        "ceiling_led": ([1.0, 0.96, 0.86, 1.0], 0.20, 0.0),
    }

    # Pack binary buffer
    bin_chunks = bytearray()
    buffer_views = []
    accessors = []
    materials = []
    meshes = []
    nodes = []

    def append_bytes(data_bytes, target):
        offset = len(bin_chunks)
        bin_chunks.extend(data_bytes)
        while len(bin_chunks) % 4 != 0:
            bin_chunks.append(0)
        bv_idx = len(buffer_views)
        buffer_views.append({
            "buffer": 0,
            "byteOffset": offset,
            "byteLength": len(data_bytes),
            "target": target,
        })
        return bv_idx

    for m_idx, (name, builder) in enumerate(groups.items()):
        pos = np.array(builder.positions, dtype=np.float32)
        nrm = np.array(builder.normals, dtype=np.float32)
        idx = np.array(builder.indices, dtype=np.uint32)

        bv_pos = append_bytes(pos.tobytes(), 34962)
        bv_nrm = append_bytes(nrm.tobytes(), 34962)
        bv_idx = append_bytes(idx.tobytes(), 34963)

        pmin = pos.min(axis=0).tolist()
        pmax = pos.max(axis=0).tolist()

        acc_pos = len(accessors)
        accessors.append({
            "bufferView": bv_pos,
            "componentType": 5126,
            "count": len(pos),
            "type": "VEC3",
            "min": pmin,
            "max": pmax,
        })
        acc_nrm = len(accessors)
        accessors.append({
            "bufferView": bv_nrm,
            "componentType": 5126,
            "count": len(nrm),
            "type": "VEC3",
        })
        acc_idx = len(accessors)
        accessors.append({
            "bufferView": bv_idx,
            "componentType": 5125,
            "count": len(idx),
            "type": "SCALAR",
        })

        col, rough, metal = mat_defs[name]
        mat_def = {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorFactor": col,
                "roughnessFactor": rough,
                "metallicFactor": metal,
            },
        }
        if col[3] < 1.0:
            mat_def["alphaMode"] = "BLEND"
        if name == "ceiling_led":
            mat_def["emissiveFactor"] = [0.95, 0.92, 0.82]
        mat_id = len(materials)
        materials.append(mat_def)

        mesh_id = len(meshes)
        meshes.append({
            "name": name,
            "primitives": [{
                "attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm},
                "indices": acc_idx,
                "material": mat_id,
            }],
        })
        nodes.append({"name": name, "mesh": mesh_id})

    gltf = {
        "asset": {"version": "2.0", "generator": "Antigravity Warehouse 3D CAD"},
        "scene": 0,
        "scenes": [{
            "name": "Warehouse_Piano_Terra",
            "nodes": list(range(len(nodes))),
            "extras": {
                "colliders": colliders,
                "waypoints": waypoints,
            },
        }],
        "nodes": nodes,
        "meshes": meshes,
        "materials": materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_chunks)}],
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_chunks)
    with open(GLB_PATH, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total_len))
        f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
        f.write(json_bytes)
        f.write(struct.pack("<II", len(bin_chunks), 0x004E4942))
        f.write(bin_chunks)

    total_tris = sum(len(b.indices) // 3 for b in groups.values())
    print(f"Wrote GLB: {GLB_PATH} ({os.path.getsize(GLB_PATH):,} bytes, {len(groups)} meshes, {total_tris:,} triangles)")


if __name__ == "__main__":
    build_glb()

#!/usr/bin/env python3
"""
Soul Slayers 3D — Phase 195 Props Generator (Pure Python 3.12)
Generates 6 game-ready, matte PBR .glb props with:
  - Embedded 512x512 Albedo (BaseColor) + 512x512 Roughness PNG textures
  - Strictly matte palette (ZERO emission, ZERO glow, ZERO neon)
  - Clean non-overlapping UVs per face, origin at bottom-center (Y = 0)
  - Y-up glTF 2.0 export ready for Roblox Studio
  - 512x512 studio preview renders (software Z-buffer rasterizer)
  - Accurate manifest.json + SoulSlayers_CloudAssets.zip
"""

import json
import math
import os
import struct
import sys
import zipfile
import zlib
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb_engine import Material, MeshPart, R6Node, v_add, v_cross, v_norm, v_sub

ROOT = Path("/home/antigravity/soul-slayers-3d")
PROPS_DIR = ROOT / "Props"
PREVIEWS_DIR = PROPS_DIR / "previews"
TEX_DIR = PROPS_DIR / "textures"

for d in (PROPS_DIR, PREVIEWS_DIR, TEX_DIR):
    d.mkdir(parents=True, exist_ok=True)


# ============================================================
# 1) PURE PYTHON 512x512 PNG & MATTE PBR TEXTURE GENERATOR
# ============================================================
def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def write_png_rgb(width: int, height: int, pixels: bytearray) -> bytes:
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(pixels[y * stride : (y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    return b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")


def _clamp_u8(v: float) -> int:
    return int(max(0, min(255, round(v))))


def _hash2(x: int, y: int) -> float:
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def build_prop_textures(size: int = 512) -> Dict[str, Dict[str, bytes]]:
    """
    Strict Matte PBR Palette (sRGB):
      - lacquer_red:  #301010 RGB (48, 16, 16),  Roughness 0.55–0.70, Metallic 0.0
      - ebony:        #161314 RGB (22, 19, 20),  Roughness 0.72–0.88, Metallic 0.0
      - antique_gold: #BA9856 RGB (186, 152, 86), Roughness 0.42–0.55, Metallic 0.72
      - ivory:        #E6E0D2 RGB (230, 224, 210), Roughness 0.85–0.95, Metallic 0.0
    Note: glTF 2.0 metallicRoughnessTexture stores Roughness in G, Metallic in B.
    """
    specs = {
        "lacquer_red": ((48, 16, 16), 0.55, 0.70, 0.0, "wood"),
        "ebony": ((22, 19, 20), 0.72, 0.88, 0.0, "wood_stone"),
        "antique_gold": ((186, 152, 86), 0.42, 0.55, 0.72, "metal"),
        "ivory": ((230, 224, 210), 0.85, 0.95, 0.0, "plaster"),
    }
    cache: Dict[str, Dict[str, bytes]] = {}
    for name, (rgb, r_lo, r_hi, met, kind) in specs.items():
        albedo_px = bytearray(size * size * 3)
        rough_px = bytearray(size * size * 3)
        mr_px = bytearray(size * size * 3)  # glTF packed (R=1, G=roughness, B=metallic)
        br, bg, bb = rgb
        m_u8 = _clamp_u8(met * 255.0)
        for y in range(size):
            v = y / (size - 1)
            edge_y = min(v, 1.0 - v)
            for x in range(size):
                u = x / (size - 1)
                edge_x = min(u, 1.0 - u)
                edge = min(edge_x, edge_y)
                edge_hl = max(0.0, 1.0 - edge / 0.04) * 0.09
                n = (_hash2(x // 4, y // 4) - 0.5) * 0.08

                if kind == "wood":
                    grain = 0.06 * math.sin(v * math.pi * 22 + 0.6 * math.sin(u * math.pi * 6))
                    t = max(0.0, min(1.0, 0.5 + grain * 4.0 + n * 2.5))
                    shade = 0.94 + grain + n * 0.5 + edge_hl
                elif kind == "wood_stone":
                    grain = 0.05 * math.sin(v * math.pi * 16 + 0.5 * math.sin(u * math.pi * 8))
                    speck = (_hash2(x // 2, y // 2) - 0.5) * 0.06
                    t = max(0.0, min(1.0, 0.5 + (grain + speck) * 3.5))
                    shade = 0.95 + grain + speck + edge_hl * 1.15
                elif kind == "metal":
                    brush = 0.05 * math.sin(u * math.pi * 40 + _hash2(0, y // 2) * 2.0)
                    t = max(0.0, min(1.0, 0.5 + brush * 5.0 + n * 2.0))
                    shade = 0.96 + brush + n * 0.4 + edge_hl * 1.1
                else:  # plaster / paper
                    weave = 0.03 * math.sin(u * math.pi * 18) * math.sin(v * math.pi * 18)
                    t = max(0.0, min(1.0, 0.5 + weave * 4.0 + n * 3.0))
                    shade = 0.97 + weave + n * 0.4 + edge_hl * 0.35

                r_val = r_lo + (r_hi - r_lo) * t
                r_u8 = _clamp_u8(r_val * 255.0)
                idx = (y * size + x) * 3
                albedo_px[idx] = _clamp_u8(br * shade)
                albedo_px[idx + 1] = _clamp_u8(bg * shade)
                albedo_px[idx + 2] = _clamp_u8(bb * shade)

                rough_px[idx] = r_u8
                rough_px[idx + 1] = r_u8
                rough_px[idx + 2] = r_u8

                mr_px[idx] = 255
                mr_px[idx + 1] = r_u8
                mr_px[idx + 2] = m_u8

        albedo_bytes = write_png_rgb(size, size, albedo_px)
        rough_bytes = write_png_rgb(size, size, rough_px)
        mr_bytes = write_png_rgb(size, size, mr_px)

        (TEX_DIR / f"{name}_Albedo.png").write_bytes(albedo_bytes)
        (TEX_DIR / f"{name}_Roughness.png").write_bytes(rough_bytes)
        cache[name] = {"albedo": albedo_bytes, "rough": rough_bytes, "mr": mr_bytes}
    return cache


def make_prop_materials() -> Dict[str, Material]:
    return {
        "lacquer_red": Material("lacquer_red", "#301010", roughness=0.62, metallic=0.0, tex_key="lacquer_red"),
        "ebony": Material("ebony", "#161314", roughness=0.80, metallic=0.0, tex_key="ebony"),
        "antique_gold": Material("antique_gold", "#BA9856", roughness=0.48, metallic=0.72, tex_key="antique_gold"),
        "ivory": Material("ivory", "#E6E0D2", roughness=0.90, metallic=0.0, tex_key="ivory"),
    }


# ============================================================
# 2) LOW-POLY GLB EXPORTER (NO NORMALS MAP, PACKED ALBEDO + ROUGHNESS)
# ============================================================
def export_prop_glb(
    filepath: Path,
    nodes: List[R6Node],
    materials: Dict[str, Material],
    tex_cache: Dict[str, Dict[str, bytes]],
) -> dict:
    bin_data = bytearray()
    buffer_views = []
    accessors = []
    meshes_gltf = []
    nodes_gltf = []
    images_gltf = []
    textures_gltf = []
    samplers_gltf = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
    tex_idx_map: Dict[Tuple[str, str], int] = {}
    used_mats = []
    mat_map: Dict[str, int] = {}

    def pad4():
        while len(bin_data) % 4 != 0:
            bin_data.append(0)

    def add_bv(data: bytes, target: Optional[int] = None) -> int:
        pad4()
        off = len(bin_data)
        bin_data.extend(data)
        bv = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target is not None:
            bv["target"] = target
        idx = len(buffer_views)
        buffer_views.append(bv)
        return idx

    def embed_tex(tk: str, slot: str) -> int:
        ck = (tk, slot)
        if ck in tex_idx_map:
            return tex_idx_map[ck]
        bv = add_bv(tex_cache[tk][slot], target=None)
        img_i = len(images_gltf)
        images_gltf.append({"bufferView": bv, "mimeType": "image/png"})
        t_i = len(textures_gltf)
        textures_gltf.append({"sampler": 0, "source": img_i})
        tex_idx_map[ck] = t_i
        return t_i

    total_tris = 0
    gmin = [1e9, 1e9, 1e9]
    gmax = [-1e9, -1e9, -1e9]

    for node in nodes:
        if not node.parts:
            continue
        prims = []
        for mat_name, part in node.parts.items():
            if not part.indices:
                continue
            if mat_name not in mat_map:
                mat_map[mat_name] = len(used_mats)
                used_mats.append(mat_name)
            pos_b = bytearray()
            pmin = [1e9, 1e9, 1e9]
            pmax = [-1e9, -1e9, -1e9]
            for p in part.positions:
                pos_b.extend(struct.pack("<fff", p[0], p[1], p[2]))
                for k in range(3):
                    pmin[k] = min(pmin[k], p[k])
                    pmax[k] = max(pmax[k], p[k])
                    gmin[k] = min(gmin[k], p[k])
                    gmax[k] = max(gmax[k], p[k])
            pos_acc = len(accessors)
            accessors.append({
                "bufferView": add_bv(bytes(pos_b), 34962),
                "componentType": 5126,
                "count": len(part.positions),
                "type": "VEC3",
                "min": [round(v, 5) for v in pmin],
                "max": [round(v, 5) for v in pmax],
            })
            nrm_b = bytearray()
            for n in part.normals:
                nrm_b.extend(struct.pack("<fff", n[0], n[1], n[2]))
            nrm_acc = len(accessors)
            accessors.append({"bufferView": add_bv(bytes(nrm_b), 34962), "componentType": 5126, "count": len(part.normals), "type": "VEC3"})
            uv_b = bytearray()
            for uv in part.uvs:
                uv_b.extend(struct.pack("<ff", uv[0], uv[1]))
            uv_acc = len(accessors)
            accessors.append({"bufferView": add_bv(bytes(uv_b), 34962), "componentType": 5126, "count": len(part.uvs), "type": "VEC2"})
            idx_b = bytearray()
            for ix in part.indices:
                idx_b.extend(struct.pack("<I", ix))
            idx_acc = len(accessors)
            accessors.append({"bufferView": add_bv(bytes(idx_b), 34963), "componentType": 5125, "count": len(part.indices), "type": "SCALAR"})

            total_tris += len(part.indices) // 3
            prims.append({
                "attributes": {"POSITION": pos_acc, "NORMAL": nrm_acc, "TEXCOORD_0": uv_acc},
                "indices": idx_acc,
                "material": mat_map[mat_name],
                "mode": 4,
            })
        if prims:
            mi = len(meshes_gltf)
            meshes_gltf.append({"name": node.name, "primitives": prims})
            nodes_gltf.append({"name": node.name, "mesh": mi})

    mats_gltf = []
    for mn in used_mats:
        m = materials[mn]
        albedo_i = embed_tex(m.tex_key, "albedo")
        mr_i = embed_tex(m.tex_key, "mr")
        mats_gltf.append({
            "name": m.name,
            "pbrMetallicRoughness": {
                "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
                "baseColorTexture": {"index": albedo_i},
                "metallicFactor": 1.0,
                "roughnessFactor": 1.0,
                "metallicRoughnessTexture": {"index": mr_i},
            },
            "emissiveFactor": [0.0, 0.0, 0.0],
            "doubleSided": False,
        })

    pad4()
    gltf = {
        "asset": {"version": "2.0", "generator": "SoulSlayers-p195-PropEngine (Matte PBR 512x512)"},
        "scene": 0,
        "scenes": [{"name": "Scene", "nodes": list(range(len(nodes_gltf)))}],
        "nodes": nodes_gltf,
        "meshes": meshes_gltf,
        "materials": mats_gltf,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_data)}],
        "images": images_gltf,
        "textures": textures_gltf,
        "samplers": samplers_gltf,
    }
    json_b = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_b) % 4 != 0:
        json_b += b" "

    total_len = 12 + 8 + len(json_b) + 8 + len(bin_data)
    with open(filepath, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total_len))
        f.write(struct.pack("<II", len(json_b), 0x4E4F534A))
        f.write(json_b)
        f.write(struct.pack("<II", len(bin_data), 0x004E4942))
        f.write(bin_data)

    return {
        "filename": filepath.name,
        "triangle_count": total_tris,
        "bounds_min": [round(v, 3) for v in gmin],
        "bounds_max": [round(v, 3) for v in gmax],
        "dimensions": [round(gmax[k] - gmin[k], 3) for k in range(3)],
        "file_bytes": total_len,
    }


# ============================================================
# 3) 6 GAME-READY LOW-POLY PROPS (Origin bottom-center Y=0)
# ============================================================
def build_torii_gate() -> R6Node:
    n = R6Node("torii_gate_p195")
    # Two tapered lacquer red pillars on chamfered ebony bases
    for sx in (-3.2, 3.2):
        n.add_cylinder("ebony", (sx, 0.25, 0), 0.72, 0.62, 0.50, segments=8)
        n.add_cylinder("ebony", (sx, 0.78, 0), 0.58, 0.50, 0.56, segments=8)
        n.add_cylinder("lacquer_red", (sx, 4.15, 0), 0.44, 0.36, 6.18, segments=10, rings=2)
        n.add_cylinder("antique_gold", (sx, 1.32, 0), 0.46, 0.46, 0.14, segments=10)
        n.add_cylinder("antique_gold", (sx, 6.45, 0), 0.40, 0.40, 0.16, segments=10)
    # Lower crossbeam (nuki) + end wedges
    n.add_box("lacquer_red", (0, 5.65, 0), (8.8, 0.48, 0.34))
    for sx in (-3.2, 3.2):
        n.add_box("ebony", (sx, 5.65, 0), (0.98, 0.58, 0.42))
    # Central plaque (gakuzuka)
    n.add_box("ebony", (0, 6.42, 0), (0.92, 1.18, 0.26))
    n.add_box("antique_gold", (0, 6.42, 0), (0.74, 0.96, 0.30))
    n.add_box("lacquer_red", (0, 6.42, 0), (0.58, 0.78, 0.33))
    # Upper shimaki + slightly upturned kasagi roof cap
    n.add_box("lacquer_red", (0, 7.22, 0), (9.8, 0.52, 0.72))
    n.add_box("ebony", (0, 7.62, 0), (10.6, 0.36, 1.05))
    for side in (-1, 1):
        n.add_box("ebony", (side * 5.65, 7.78, 0), (1.35, 0.30, 1.02), rot=(0, 0, side * 0.24))
        n.add_box("antique_gold", (side * 6.22, 7.90, 0), (0.16, 0.34, 1.06), rot=(0, 0, side * 0.24))
    return n


def build_lantern_post() -> R6Node:
    n = R6Node("lantern_post_p195")
    # Stepped chamfered ebony stone base
    n.add_cylinder("ebony", (0, 0.16, 0), 0.95, 0.85, 0.32, segments=6)
    n.add_cylinder("ebony", (0, 0.48, 0), 0.72, 0.52, 0.32, segments=6)
    n.add_cylinder("antique_gold", (0, 0.68, 0), 0.50, 0.50, 0.08, segments=6)
    # Tall tapered shaft
    n.add_cylinder("ebony", (0, 2.02, 0), 0.34, 0.26, 2.60, segments=8, rings=2)
    # Chudai platform
    n.add_cylinder("ebony", (0, 3.44, 0), 0.36, 0.76, 0.28, segments=6)
    n.add_cylinder("antique_gold", (0, 3.60, 0), 0.74, 0.74, 0.08, segments=6)
    # Hibukuro firebox with MATTE ivory paper core (NO emission/glow) + ebony corner posts
    n.add_cylinder("ivory", (0, 4.18, 0), 0.48, 0.48, 1.08, segments=6)
    for i in range(6):
        a = 2 * math.pi * i / 6
        n.add_box("ebony", (math.cos(a) * 0.52, 4.18, math.sin(a) * 0.52), (0.12, 1.12, 0.12))
    # Pyramidal roof cap + antique gold finial (hoju)
    n.add_cylinder("ebony", (0, 4.92, 0), 1.18, 0.46, 0.42, segments=6)
    n.add_cylinder("lacquer_red", (0, 5.16, 0), 0.52, 0.20, 0.14, segments=6)
    n.add_sphere("antique_gold", (0, 5.38, 0), (0.20, 0.24, 0.20), segs=10, rings=6)
    n.add_cone("antique_gold", (0, 5.66, 0), 0.10, 0.26, segs=8)
    return n


def build_arena_pillar() -> R6Node:
    n = R6Node("arena_pillar_p195")
    # Chamfered ebony base plinth
    n.add_box("ebony", (0, 0.28, 0), (2.40, 0.56, 2.40))
    n.add_cylinder("ebony", (0, 0.78, 0), 1.24, 0.96, 0.44, segments=8)
    n.add_cylinder("antique_gold", (0, 1.08, 0), 1.00, 1.00, 0.18, segments=8)
    # Tapered octagonal ebony shaft with antique gold bands
    n.add_cylinder("ebony", (0, 4.55, 0), 0.86, 0.74, 6.76, segments=8, rings=3)
    for hy in (2.4, 4.55, 6.7):
        n.add_cylinder("antique_gold", (0, hy, 0), 0.88, 0.88, 0.20, segments=8)
    # Lacquer red crest collar near top
    n.add_cylinder("lacquer_red", (0, 7.62, 0), 0.84, 0.94, 0.48, segments=8)
    # Chamfered capital cap
    n.add_cylinder("antique_gold", (0, 7.96, 0), 1.04, 1.04, 0.18, segments=8)
    n.add_cylinder("ebony", (0, 8.28, 0), 1.02, 1.32, 0.46, segments=8)
    n.add_box("ebony", (0, 8.74, 0), (2.56, 0.48, 2.56))
    return n


def build_shrine_wall_segment() -> R6Node:
    n = R6Node("shrine_wall_segment_p195")
    # Tileable width = 8.0 units
    # Ebony stone base curb
    n.add_box("ebony", (0, 0.45, 0), (8.0, 0.90, 0.92))
    n.add_box("antique_gold", (0, 0.93, 0), (8.0, 0.08, 0.96))
    # Ivory plaster infill panel
    n.add_box("ivory", (0, 3.15, 0), (7.6, 4.36, 0.46))
    # Lacquer red structural frame (posts + rails + vertical lattice ribs)
    for px in (-3.82, 0.0, 3.82):
        n.add_box("lacquer_red", (px, 3.15, 0), (0.38, 4.42, 0.64))
    for py in (1.14, 3.15, 5.18):
        n.add_box("lacquer_red", (0, py, 0), (8.0, 0.28, 0.60))
    for px in (-1.91, 1.91):
        n.add_box("lacquer_red", (px, 3.15, 0), (0.16, 4.02, 0.54))
    # Overhanging ebony roof cap + antique gold ridge beam
    n.add_box("ebony", (0, 5.56, 0), (8.0, 0.48, 1.48))
    n.add_box("ebony", (0, 5.96, 0), (8.0, 0.36, 0.92))
    n.add_box("antique_gold", (0, 6.20, 0), (8.0, 0.14, 0.34))
    return n


def build_dojo_weapon_rack() -> R6Node:
    n = R6Node("dojo_weapon_rack_p195")
    # Twin splayed ebony legs + bottom rail
    for sx in (-1.65, 1.65):
        n.add_box("ebony", (sx, 0.14, 0), (0.28, 0.28, 1.56))
        n.add_box("ebony", (sx, 1.52, 0), (0.24, 2.52, 0.30))
        n.add_box("antique_gold", (sx, 0.28, 0), (0.32, 0.10, 0.40))
        n.add_box("antique_gold", (sx, 2.74, 0), (0.30, 0.12, 0.36))
    # Horizontal crossbars
    n.add_box("lacquer_red", (0, 0.62, 0), (3.55, 0.18, 0.22))
    n.add_box("ebony", (0, 1.48, 0), (3.55, 0.20, 0.24))
    n.add_box("ebony", (0, 2.34, 0), (3.55, 0.20, 0.24))
    # 3 low-poly katanas resting horizontally
    for wy, z_off in ((1.06, -0.14), (1.76, -0.14), (2.46, -0.14)):
        # Lacquer red scabbard (saya)
        n.add_box("lacquer_red", (0.38, wy, z_off), (3.10, 0.11, 0.08))
        # Antique gold tsuba guard & collar
        n.add_cylinder("antique_gold", (-1.18, wy, z_off), 0.16, 0.16, 0.06, segments=10, rot=(0, 0, math.pi * 0.5))
        n.add_box("antique_gold", (1.92, wy, z_off), (0.12, 0.13, 0.10))
        # Ebony wrapped hilt (tsuka)
        n.add_cylinder("ebony", (-1.68, wy, z_off), 0.065, 0.065, 0.94, segments=8, rot=(0, 0, math.pi * 0.5))
        # Antique gold pommel
        n.add_cylinder("antique_gold", (-2.16, wy, z_off), 0.075, 0.075, 0.10, segments=8, rot=(0, 0, math.pi * 0.5))
    return n


def build_bounty_board() -> R6Node:
    n = R6Node("bounty_board_p195")
    # Twin ebony posts grounded at Y=0
    for sx in (-2.55, 2.55):
        n.add_box("ebony", (sx, 0.16, 0), (0.62, 0.32, 0.62))
        n.add_box("ebony", (sx, 2.68, 0), (0.36, 4.76, 0.36))
        n.add_box("antique_gold", (sx, 0.36, 0), (0.42, 0.10, 0.42))
        n.add_box("antique_gold", (sx, 4.86, 0), (0.42, 0.10, 0.42))
    # Main flat notice board backing (clean for Roblox SurfaceGui / ProximityPrompt)
    n.add_box("ebony", (0, 3.02, 0), (4.86, 2.94, 0.24))
    n.add_box("antique_gold", (0, 4.52, 0), (5.06, 0.12, 0.30))
    n.add_box("antique_gold", (0, 1.52, 0), (5.06, 0.12, 0.30))
    # Lacquer red crest bar above board
    n.add_box("lacquer_red", (0, 4.74, 0), (5.16, 0.24, 0.38))
    # Pitched ebony roof cap + gold ridge
    n.add_box("ebony", (0, 5.14, 0.44), (5.86, 0.22, 1.18), rot=(0.42, 0, 0))
    n.add_box("ebony", (0, 5.14, -0.44), (5.86, 0.22, 1.18), rot=(-0.42, 0, 0))
    n.add_box("antique_gold", (0, 5.44, 0), (5.92, 0.16, 0.24))
    # 5 clean flat ivory parchment sheets on front (-Z) face (no z-fighting)
    sheets = [
        (-1.48, 3.60, 1.12, 1.24),
        (0.00, 3.62, 1.18, 1.28),
        (1.48, 3.56, 1.08, 1.22),
        (-0.82, 2.26, 1.14, 0.96),
        (0.86, 2.26, 1.16, 0.96),
    ]
    for sx, sy, sw, sh in sheets:
        n.add_box("ivory", (sx, sy, -0.145), (sw, sh, 0.03))
        n.add_box("antique_gold", (sx, sy + sh * 0.44, -0.165), (0.14, 0.09, 0.02))
    return n


# ============================================================
# 4) PURE PYTHON 512x512 SOFTWARE STUDIO PREVIEW RENDERER
# ============================================================
def render_preview_png(filepath: Path, node: R6Node, materials: Dict[str, Material], size: int = 512):
    # Compute bounding box
    gmin = [1e9, 1e9, 1e9]
    gmax = [-1e9, -1e9, -1e9]
    tris = []
    for m_name, part in node.parts.items():
        m = materials[m_name]
        hx = m.hex_color.lstrip("#")
        base_rgb = (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))
        pos = part.positions
        nrm = part.normals
        ind = part.indices
        for i in range(0, len(ind), 3):
            p0, p1, p2 = pos[ind[i]], pos[ind[i + 1]], pos[ind[i + 2]]
            n = nrm[ind[i]]
            for p in (p0, p1, p2):
                for k in range(3):
                    gmin[k] = min(gmin[k], p[k])
                    gmax[k] = max(gmax[k], p[k])
            tris.append((p0, p1, p2, n, base_rgb))

    cx = (gmin[0] + gmax[0]) * 0.5
    cy = (gmin[1] + gmax[1]) * 0.5
    cz = (gmin[2] + gmax[2]) * 0.5
    span = max(gmax[0] - gmin[0], gmax[1] - gmin[1], gmax[2] - gmin[2], 1.0)

    # Soft studio background gradient
    pixels = bytearray(size * size * 3)
    for y in range(size):
        t = y / (size - 1)
        r = int(52 + 26 * (1 - t))
        g = int(54 + 28 * (1 - t))
        b = int(62 + 30 * (1 - t))
        row = y * size * 3
        for x in range(size):
            pixels[row + x * 3] = r
            pixels[row + x * 3 + 1] = g
            pixels[row + x * 3 + 2] = b

    zbuf = [-1e9] * (size * size)
    # 3/4 studio camera viewing front (-Z) slightly from right & above
    yaw = math.radians(28)
    pitch = math.radians(16)
    cyaw, syaw = math.cos(yaw), math.sin(yaw)
    cpit, spit = math.cos(pitch), math.sin(pitch)
    scale = (size * 0.72) / span
    l_key = v_norm((0.55, 0.72, -0.42))
    l_fill = v_norm((-0.65, 0.30, 0.65))

    def proj(p):
        x, y, z = p[0] - cx, p[1] - cy, p[2] - cz
        xr = x * cyaw - z * syaw
        zr = x * syaw + z * cyaw
        yr = y * cpit - zr * spit
        zf = y * spit + zr * cpit
        sx = xr * scale + size * 0.5
        sy = -yr * scale + size * 0.52
        return sx, sy, -zf  # larger z = closer

    for p0, p1, p2, n, rgb in tris:
        s0, s1, s2 = proj(p0), proj(p1), proj(p2)
        minx = max(0, int(min(s0[0], s1[0], s2[0])))
        maxx = min(size - 1, int(max(s0[0], s1[0], s2[0])))
        miny = max(0, int(min(s0[1], s1[1], s2[1])))
        maxy = min(size - 1, int(max(s0[1], s1[1], s2[1])))
        denom = (s1[1] - s2[1]) * (s0[0] - s2[0]) + (s2[0] - s1[0]) * (s0[1] - s2[1])
        if abs(denom) < 1e-5:
            continue
        inv_d = 1.0 / denom
        # Studio directional + ambient shading
        dot_k = max(0.0, n[0] * l_key[0] + n[1] * l_key[1] + n[2] * l_key[2])
        dot_f = max(0.0, n[0] * l_fill[0] + n[1] * l_fill[1] + n[2] * l_fill[2])
        lum = 0.42 + 0.68 * dot_k + 0.25 * dot_f
        cr = _clamp_u8(rgb[0] * lum)
        cg = _clamp_u8(rgb[1] * lum)
        cb = _clamp_u8(rgb[2] * lum)
        for py in range(miny, maxy + 1):
            for px in range(minx, maxx + 1):
                w0 = ((s1[1] - s2[1]) * (px - s2[0]) + (s2[0] - s1[0]) * (py - s2[1])) * inv_d
                w1 = ((s2[1] - s0[1]) * (px - s2[0]) + (s0[0] - s2[0]) * (py - s2[1])) * inv_d
                w2 = 1.0 - w0 - w1
                if w0 >= 0.0 and w1 >= 0.0 and w2 >= 0.0:
                    z = w0 * s0[2] + w1 * s1[2] + w2 * s2[2]
                    idx = py * size + px
                    if z > zbuf[idx]:
                        zbuf[idx] = z
                        pi = idx * 3
                        pixels[pi] = cr
                        pixels[pi + 1] = cg
                        pixels[pi + 2] = cb

    filepath.write_bytes(write_png_rgb(size, size, pixels))


def main():
    print("Building 512x512 matte PBR texture maps (Albedo + Roughness)...")
    tex_cache = build_prop_textures(size=512)
    materials = make_prop_materials()

    builders = [
        ("torii_gate_p195", "Traditional Japanese Torii Gate", 1500, build_torii_gate),
        ("lantern_post_p195", "Ebony & Stone Lantern Post (No Emission)", 900, build_lantern_post),
        ("arena_pillar_p195", "Ebony & Antique Gold Arena Pillar", 800, build_arena_pillar),
        ("shrine_wall_segment_p195", "Modular Shrine Wall Segment (Tileable)", 1000, build_shrine_wall_segment),
        ("dojo_weapon_rack_p195", "Dojo Weapon Rack with Katanas", 1200, build_dojo_weapon_rack),
        ("bounty_board_p195", "Ebony & Gold Bounty Notice Board", 1000, build_bounty_board),
    ]

    manifest = {
        "project": "Soul Slayers — Phase 195 Props (Matte PBR)",
        "palette": {
            "lacquer_red": {"hex": "#301010", "roughness": "0.55-0.70", "metallic": 0.0},
            "ebony": {"hex": "#161314", "roughness": "0.72-0.88", "metallic": 0.0},
            "antique_gold": {"hex": "#BA9856", "roughness": "0.42-0.55", "metallic": "0.65-0.80"},
            "ivory": {"hex": "#E6E0D2", "roughness": "0.85-0.95", "metallic": 0.0},
        },
        "emissive": 0,
        "textures_size": "512x512",
        "props": [],
    }

    for name, title, budget, fn in builders:
        node = fn()
        glb_path = PROPS_DIR / f"{name}.glb"
        prev_path = PREVIEWS_DIR / f"{name}.png"
        info = export_prop_glb(glb_path, [node], materials, tex_cache)
        render_preview_png(prev_path, node, materials, size=512)
        assert info["triangle_count"] < budget, f"{name} exceeded budget: {info['triangle_count']} >= {budget}"
        entry = {
            "name": name,
            "title": title,
            "filename": f"{name}.glb",
            "path": f"Props/{name}.glb",
            "preview_png": f"previews/{name}.png",
            "triangle_count": info["triangle_count"],
            "budget_max": budget,
            "bounds_min": info["bounds_min"],
            "bounds_max": info["bounds_max"],
            "dimensions": info["dimensions"],
            "file_bytes": info["file_bytes"],
            "textures_baked": True,
            "emissive": 0,
        }
        manifest["props"].append(entry)
        print(f"[PROP] {name:26s} | {info['triangle_count']:4d} / {budget:4d} tris | dims={info['dimensions']} | minY={info['bounds_min'][1]}")

    manifest_path = PROPS_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Package SoulSlayers_CloudAssets.zip with exact requested layout
    zip_path = ROOT / "SoulSlayers_CloudAssets.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for entry in manifest["props"]:
            zf.write(PROPS_DIR / entry["filename"], arcname=entry["filename"])
            zf.write(PREVIEWS_DIR / f"{entry['name']}.png", arcname=f"previews/{entry['name']}.png")
        zf.write(manifest_path, arcname="manifest.json")

    print(f"\nDone! Packaged {zip_path} ({zip_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

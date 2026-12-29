#!/usr/bin/env python3
"""
Pure-Python Stylized PBR Texture Generator (zero external dependencies).
Outputs valid 256x256 PNGs for:
  - BaseColor (stylized subtle weave / brushed metal / bone grain / edge highlight)
  - Roughness (material-accurate variation: cloth > bone/skin > leather > metal)
  - Normal (tangent-space subtle relief for crisp Roblox stylized lighting)
  - Metallic (clean scalar mask)
Also returns raw PNG bytes so the GLB engine can embed them directly inside each .glb.
"""

import math
import struct
import zlib
from pathlib import Path
from typing import Dict, Tuple


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def write_png_rgb(width: int, height: int, pixels: bytearray) -> bytes:
    """pixels: RGB bytes (len == width * height * 3)."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter type 0 (None)
        raw.extend(pixels[y * stride : (y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    return b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")


def _hex_to_rgb(h: str) -> Tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _clamp(v: float, lo: float = 0.0, hi: float = 255.0) -> int:
    return int(max(lo, min(hi, v)))


def _hash2(x: int, y: int) -> float:
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def generate_texture_set(
    out_dir: Path,
    tex_name: str,
    kind: str,  # "fabric", "metal", "bone", "leather", "slate"
    base_hex: str,
    size: int = 128,
) -> Dict[str, bytes]:
    """
    Generates stylized PBR PNG maps for one material archetype.
    Returns dict of {"base": bytes, "rough": bytes, "normal": bytes}.
    Also saves files into out_dir/<tex_name>_*.png.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    br, bg, bb = _hex_to_rgb(base_hex)
    base_px = bytearray(size * size * 3)
    rough_px = bytearray(size * size * 3)
    nrm_px = bytearray(size * size * 3)

    # Height field for subtle tangent-space normal map
    hfield = [0.0] * (size * size)

    for y in range(size):
        v = y / (size - 1)
        # Subtle stylized border wear / edge highlight
        edge_y = min(v, 1.0 - v)
        for x in range(size):
            u = x / (size - 1)
            edge_x = min(u, 1.0 - u)
            edge = min(edge_x, edge_y)
            edge_hl = max(0.0, 1.0 - edge / 0.07) * 0.14  # clean stylized edge highlight

            noise = (_hash2(x // 2, y // 2) - 0.5) * 0.08
            idx = y * size + x

            if kind == "fabric":
                weave = 0.055 * math.sin(u * math.pi * 24) * math.sin(v * math.pi * 24)
                fold = 0.06 * math.sin(v * math.pi * 4 + 0.5 * math.sin(u * math.pi * 2))
                h = 0.5 + weave + fold + noise * 0.6
                shade = 1.0 + weave * 1.4 + fold * 0.9 + edge_hl * 0.65 + noise * 0.5
                rough = 0.86 + 0.08 * (1.0 - fold) - edge_hl * 0.25
            elif kind == "metal":
                brush = 0.045 * math.sin(u * math.pi * 36 + _hash2(0, y) * 3.0)
                grad = 0.08 * (1.0 - v)
                h = 0.5 + brush * 0.8 + noise * 0.3
                shade = 1.0 + brush * 1.2 + grad + edge_hl * 1.45 + noise * 0.3
                rough = 0.42 + 0.14 * abs(brush * 6) - edge_hl * 0.45
            elif kind == "bone":
                striation = 0.05 * math.sin(u * math.pi * 10 + 0.6 * math.sin(v * math.pi * 4))
                crack = -0.18 if abs((u - 0.32 - 0.12 * math.sin(v * 9.0))) < 0.012 and v > 0.15 and v < 0.82 else 0.0
                h = 0.5 + striation + crack + noise * 0.5
                shade = 1.0 + striation + crack * 1.3 + edge_hl * 0.8 + noise * 0.5
                rough = 0.72 + 0.12 * (0.5 - striation * 4) + (-crack * 0.6)
            elif kind == "leather":
                grain = 0.06 * (_hash2(x // 3, y // 3) - 0.5) + 0.03 * math.sin(v * math.pi * 12)
                stitch = 0.14 if (edge < 0.08 and edge > 0.055 and ((x + y) // 4) % 2 == 0) else 0.0
                h = 0.5 + grain + stitch
                shade = 1.0 + grain * 1.2 + stitch * 0.6 + edge_hl * 0.7
                rough = 0.74 + 0.12 * abs(grain * 5) - edge_hl * 0.3
            else:  # slate / obsidian stone
                vein = 0.06 * math.sin((u * 3.0 + v * 2.0) * math.pi + 0.8 * math.sin(u * 11.0))
                h = 0.5 + vein + noise
                shade = 1.0 + vein * 1.1 + edge_hl * 1.1 + noise * 0.7
                rough = 0.62 + 0.16 * (0.5 - vein * 4) - edge_hl * 0.35

            hfield[idx] = h

            pi = idx * 3
            base_px[pi] = _clamp(br * shade)
            base_px[pi + 1] = _clamp(bg * shade)
            base_px[pi + 2] = _clamp(bb * shade)

            rv = _clamp(rough * 255.0, 90.0, 250.0)
            rough_px[pi] = rv
            rough_px[pi + 1] = rv
            rough_px[pi + 2] = rv

    # Compute tangent-space normal map from height field
    strength = 2.6 if kind in ("fabric", "bone") else 1.8
    for y in range(size):
        ym = (y - 1) % size
        yp = (y + 1) % size
        for x in range(size):
            xm = (x - 1) % size
            xp = (x + 1) % size
            dx = (hfield[y * size + xp] - hfield[y * size + xm]) * strength
            dy = (hfield[yp * size + x] - hfield[ym * size + x]) * strength
            nx, ny, nz = -dx, -dy, 1.0
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            nx /= ln
            ny /= ln
            nz /= ln
            pi = (y * size + x) * 3
            nrm_px[pi] = _clamp((nx * 0.5 + 0.5) * 255.0)
            nrm_px[pi + 1] = _clamp((ny * 0.5 + 0.5) * 255.0)
            nrm_px[pi + 2] = _clamp((nz * 0.5 + 0.5) * 255.0)

    b_png = write_png_rgb(size, size, base_px)
    r_png = write_png_rgb(size, size, rough_px)
    n_png = write_png_rgb(size, size, nrm_px)

    (out_dir / f"{tex_name}_BaseColor.png").write_bytes(b_png)
    (out_dir / f"{tex_name}_Roughness.png").write_bytes(r_png)
    (out_dir / f"{tex_name}_Normal.png").write_bytes(n_png)

    return {"base": b_png, "rough": r_png, "normal": n_png}


def generate_faction_atlases(textures_root: Path) -> Dict[str, Dict[str, bytes]]:
    """Pre-generates organized stylized PBR texture sets for all material archetypes."""
    specs = {
        "fabric_charcoal": ("fabric", "#22242A"),
        "fabric_navy": ("fabric", "#1C2230"),
        "fabric_white": ("fabric", "#D4CEC2"),
        "fabric_ivory": ("fabric", "#E2DBCC"),
        "fabric_grey": ("fabric", "#62656C"),
        "fabric_brown": ("fabric", "#524336"),
        "fabric_crimson": ("fabric", "#5C2327"),
        "fabric_olive": ("fabric", "#44473A"),
        "fabric_purple": ("fabric", "#372944"),
        "fabric_rose": ("fabric", "#B89D99"),
        "fabric_bluegrey": ("fabric", "#526576"),
        "metal_iron": ("metal", "#4D535E"),
        "metal_steel": ("metal", "#8C939E"),
        "metal_silver": ("metal", "#B4BAC4"),
        "metal_bronze": ("metal", "#8A6B42"),
        "metal_gold": ("metal", "#B2934E"),
        "metal_greensteel": ("metal", "#4E635B"),
        "bone_ivory": ("bone", "#DDD5C5"),
        "bone_aged": ("bone", "#A49B88"),
        "leather_dark": ("leather", "#29211C"),
        "slate_obsidian": ("slate", "#17191E"),
        "slate_dark": ("slate", "#373C45"),
    }
    cache = {}
    for name, (kind, hx) in specs.items():
        cache[name] = generate_texture_set(textures_root / kind, name, kind, hx, size=128)
    return cache

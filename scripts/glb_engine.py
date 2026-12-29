#!/usr/bin/env python3
"""
Soul Slayers 3D - Procedural R6 Modular GLB Generator Engine
Pure Python 3.12 glTF 2.0 Binary (.glb) exporter.
Strictly PBR Matte Only (emissiveFactor = [0, 0, 0]).
Orientation: +Y Up, facing -Z (Roblox forward), feet grounded at Y = 0.
"""

import json
import math
import struct
from typing import Dict, List, Tuple, Optional

Vec3 = Tuple[float, float, float]


def v_add(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_scale(a: Vec3, s: float) -> Vec3:
    return (a[0] * s, a[1] * s, a[2] * s)


def v_cross(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def v_len(a: Vec3) -> float:
    return math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])


def v_norm(a: Vec3) -> Vec3:
    l = v_len(a)
    if l < 1e-8:
        return (0.0, 1.0, 0.0)
    return (a[0] / l, a[1] / l, a[2] / l)


def rot_xyz(p: Vec3, rx: float, ry: float, rz: float) -> Vec3:
    x, y, z = p
    if rx != 0.0:
        cx, sx = math.cos(rx), math.sin(rx)
        y, z = y * cx - z * sx, y * sx + z * cx
    if ry != 0.0:
        cy, sy = math.cos(ry), math.sin(ry)
        x, z = x * cy + z * sy, -x * sy + z * cy
    if rz != 0.0:
        cz, sz = math.cos(rz), math.sin(rz)
        x, y = x * cz - y * sz, x * sz + y * cz
    return (x, y, z)


class Material:
    """Strictly PBR Matte Material (emissive always [0, 0, 0])."""

    def __init__(
        self,
        name: str,
        hex_color: str,
        roughness: float = 0.85,
        metallic: float = 0.05,
        alpha: float = 1.0,
    ):
        self.name = name
        h = hex_color.lstrip("#")
        r = int(h[0:2], 16) / 255.0
        g = int(h[2:4], 16) / 255.0
        b = int(h[4:6], 16) / 255.0
        # Convert sRGB hex to linear for glTF baseColorFactor
        def srgb_to_lin(c: float) -> float:
            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

        self.base_color = [
            round(srgb_to_lin(r), 4),
            round(srgb_to_lin(g), 4),
            round(srgb_to_lin(b), 4),
            round(alpha, 4),
        ]
        self.hex_color = hex_color
        # Enforce matte bounds (no glossy mirror or neon)
        self.roughness = max(0.42, min(0.98, roughness))
        self.metallic = max(0.0, min(0.88, metallic))
        self.emissive = [0.0, 0.0, 0.0]

    def to_gltf(self) -> dict:
        return {
            "name": self.name,
            "pbrMetallicRoughness": {
                "baseColorFactor": self.base_color,
                "metallicFactor": self.metallic,
                "roughnessFactor": self.roughness,
            },
            "emissiveFactor": [0.0, 0.0, 0.0],
            "doubleSided": False,
        }


class MeshPart:
    """A single sub-mesh sharing one material inside an R6 node."""

    def __init__(self, material_name: str):
        self.material_name = material_name
        self.positions: List[Vec3] = []
        self.normals: List[Vec3] = []
        self.uvs: List[Tuple[float, float]] = []
        self.indices: List[int] = []

    def add_tri(self, p0: Vec3, p1: Vec3, p2: Vec3, uv0=(0, 0), uv1=(1, 0), uv2=(0, 1)):
        n = v_norm(v_cross(v_sub(p1, p0), v_sub(p2, p0)))
        base = len(self.positions)
        self.positions.extend([p0, p1, p2])
        self.normals.extend([n, n, n])
        self.uvs.extend([uv0, uv1, uv2])
        self.indices.extend([base, base + 1, base + 2])

    def add_quad(self, p0: Vec3, p1: Vec3, p2: Vec3, p3: Vec3, uv0=(0, 0), uv1=(1, 0), uv2=(1, 1), uv3=(0, 1)):
        n = v_norm(v_cross(v_sub(p1, p0), v_sub(p2, p0)))
        base = len(self.positions)
        self.positions.extend([p0, p1, p2, p3])
        self.normals.extend([n, n, n, n])
        self.uvs.extend([uv0, uv1, uv2, uv3])
        self.indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    def transform(self, offset: Vec3 = (0, 0, 0), rot: Vec3 = (0, 0, 0), scale: float = 1.0):
        rx, ry, rz = rot
        new_pos = []
        new_nrm = []
        for p, n in zip(self.positions, self.normals):
            sp = (p[0] * scale, p[1] * scale, p[2] * scale)
            rp = rot_xyz(sp, rx, ry, rz)
            new_pos.append(v_add(rp, offset))
            rn = rot_xyz(n, rx, ry, rz)
            new_nrm.append(v_norm(rn))
        self.positions = new_pos
        self.normals = new_nrm

    def tri_count(self) -> int:
        return len(self.indices) // 3


class R6Node:
    """Modular R6 body part containing one or more MeshParts grouped by material."""

    def __init__(self, name: str):
        self.name = name
        self.parts: Dict[str, MeshPart] = {}

    def get_part(self, mat_name: str) -> MeshPart:
        if mat_name not in self.parts:
            self.parts[mat_name] = MeshPart(mat_name)
        return self.parts[mat_name]

    def tri_count(self) -> int:
        return sum(p.tri_count() for p in self.parts.values())

    def add_box(
        self,
        mat: str,
        center: Vec3,
        size: Vec3,
        rot: Vec3 = (0, 0, 0),
        subdiv: int = 1,
    ):
        part = self.get_part(mat)
        hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        rx, ry, rz = rot

        def xform(p: Vec3) -> Vec3:
            return v_add(rot_xyz(p, rx, ry, rz), center)

        faces = [
            # +Z (back)
            ((-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)),
            # -Z (front)
            ((hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)),
            # +X (right)
            ((hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)),
            # -X (left)
            ((-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)),
            # +Y (top)
            ((-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)),
            # -Y (bottom)
            ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)),
        ]
        n = max(1, subdiv)
        for p0, p1, p2, p3 in faces:
            for i in range(n):
                u0, u1 = i / n, (i + 1) / n
                for j in range(n):
                    v0, v1 = j / n, (j + 1) / n

                    def bilerp(u, v):
                        return (
                            p0[0] * (1 - u) * (1 - v) + p1[0] * u * (1 - v) + p2[0] * u * v + p3[0] * (1 - u) * v,
                            p0[1] * (1 - u) * (1 - v) + p1[1] * u * (1 - v) + p2[1] * u * v + p3[1] * (1 - u) * v,
                            p0[2] * (1 - u) * (1 - v) + p1[2] * u * (1 - v) + p2[2] * u * v + p3[2] * (1 - u) * v,
                        )

                    part.add_quad(
                        xform(bilerp(u0, v0)),
                        xform(bilerp(u1, v0)),
                        xform(bilerp(u1, v1)),
                        xform(bilerp(u0, v1)),
                        (u0, v0), (u1, v0), (u1, v1), (u0, v1),
                    )

    def add_cylinder(
        self,
        mat: str,
        center: Vec3,
        r_bottom: float,
        r_top: float,
        height: float,
        segments: int = 12,
        rot: Vec3 = (0, 0, 0),
        rings: int = 1,
        cap_bottom: bool = True,
        cap_top: bool = True,
    ):
        part = self.get_part(mat)
        rx, ry, rz = rot
        hy = height * 0.5

        def xform(p: Vec3) -> Vec3:
            return v_add(rot_xyz(p, rx, ry, rz), center)

        for r_idx in range(rings):
            t0 = r_idx / rings
            t1 = (r_idx + 1) / rings
            y0 = -hy + height * t0
            y1 = -hy + height * t1
            rad0 = r_bottom + (r_top - r_bottom) * t0
            rad1 = r_bottom + (r_top - r_bottom) * t1
            for s in range(segments):
                a0 = (2.0 * math.pi * s) / segments
                a1 = (2.0 * math.pi * (s + 1)) / segments
                c0, s0 = math.cos(a0), math.sin(a0)
                c1, s1 = math.cos(a1), math.sin(a1)
                p0 = xform((c0 * rad0, y0, s0 * rad0))
                p1 = xform((c1 * rad0, y0, s1 * rad0))
                p2 = xform((c1 * rad1, y1, s1 * rad1))
                p3 = xform((c0 * rad1, y1, s0 * rad1))
                part.add_quad(
                    p0, p1, p2, p3,
                    (s / segments, t0), ((s + 1) / segments, t0),
                    ((s + 1) / segments, t1), (s / segments, t1),
                )
        if cap_top and r_top > 1e-5:
            top_c = xform((0, hy, 0))
            for s in range(segments):
                a0 = (2.0 * math.pi * s) / segments
                a1 = (2.0 * math.pi * (s + 1)) / segments
                p0 = xform((math.cos(a0) * r_top, hy, math.sin(a0) * r_top))
                p1 = xform((math.cos(a1) * r_top, hy, math.sin(a1) * r_top))
                part.add_tri(top_c, p1, p0, (0.5, 0.5), (1, 0.5), (0.5, 1))
        if cap_bottom and r_bottom > 1e-5:
            bot_c = xform((0, -hy, 0))
            for s in range(segments):
                a0 = (2.0 * math.pi * s) / segments
                a1 = (2.0 * math.pi * (s + 1)) / segments
                p0 = xform((math.cos(a0) * r_bottom, -hy, math.sin(a0) * r_bottom))
                p1 = xform((math.cos(a1) * r_bottom, -hy, math.sin(a1) * r_bottom))
                part.add_tri(bot_c, p0, p1, (0.5, 0.5), (0, 0.5), (0.5, 0))

    def add_sphere(
        self,
        mat: str,
        center: Vec3,
        radii: Vec3,
        segs: int = 12,
        rings: int = 8,
        rot: Vec3 = (0, 0, 0),
    ):
        part = self.get_part(mat)
        rx, ry, rz = rot
        sx, sy, sz = radii

        def xform(p: Vec3) -> Vec3:
            return v_add(rot_xyz(p, rx, ry, rz), center)

        for i in range(rings):
            phi0 = math.pi * (i / rings - 0.5)
            phi1 = math.pi * ((i + 1) / rings - 0.5)
            cp0, sp0 = math.cos(phi0), math.sin(phi0)
            cp1, sp1 = math.cos(phi1), math.sin(phi1)
            for j in range(segs):
                th0 = 2.0 * math.pi * j / segs
                th1 = 2.0 * math.pi * (j + 1) / segs
                p0 = xform((cp0 * math.cos(th0) * sx, sp0 * sy, cp0 * math.sin(th0) * sz))
                p1 = xform((cp0 * math.cos(th1) * sx, sp0 * sy, cp0 * math.sin(th1) * sz))
                p2 = xform((cp1 * math.cos(th1) * sx, sp1 * sy, cp1 * math.sin(th1) * sz))
                p3 = xform((cp1 * math.cos(th0) * sx, sp1 * sy, cp1 * math.sin(th0) * sz))
                part.add_quad(
                    p0, p1, p2, p3,
                    (j / segs, i / rings), ((j + 1) / segs, i / rings),
                    ((j + 1) / segs, (i + 1) / rings), (j / segs, (i + 1) / rings),
                )

    def add_cone(
        self,
        mat: str,
        center: Vec3,
        radius: float,
        height: float,
        segs: int = 8,
        rot: Vec3 = (0, 0, 0),
    ):
        self.add_cylinder(mat, center, radius, 0.002, height, segs, rot, rings=1, cap_bottom=True, cap_top=False)

    def add_curved_horn(
        self,
        mat: str,
        base: Vec3,
        length: float,
        r_base: float,
        curve_dir: Vec3,
        segs: int = 7,
        steps: int = 6,
    ):
        part = self.get_part(mat)
        rings_pts = []
        for i in range(steps + 1):
            t = i / steps
            r = r_base * (1.0 - 0.88 * t)
            # Quadratic curve upward + outward
            cx = base[0] + curve_dir[0] * length * t + 0.15 * length * t * t * (1 if curve_dir[0] >= 0 else -1)
            cy = base[1] + curve_dir[1] * length * t + 0.35 * length * t * t
            cz = base[2] + curve_dir[2] * length * t
            ring = []
            for s in range(segs):
                a = 2.0 * math.pi * s / segs
                ring.append((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.6, cz + math.sin(a) * r))
            rings_pts.append(ring)
        for i in range(steps):
            for s in range(segs):
                sn = (s + 1) % segs
                part.add_quad(
                    rings_pts[i][s], rings_pts[i][sn],
                    rings_pts[i + 1][sn], rings_pts[i + 1][s],
                    (s / segs, i / steps), ((s + 1) / segs, i / steps),
                    ((s + 1) / segs, (i + 1) / steps), (s / segs, (i + 1) / steps),
                )

    def add_wing_panel(
        self,
        mat: str,
        origin: Vec3,
        side: int,  # -1 left, +1 right
        span: float = 1.6,
        height: float = 1.3,
        thickness: float = 0.05,
        folds: int = 5,
    ):
        """Creates a thick sculpted bat/hollow/ivory wing panel (no flipped faces)."""
        part = self.get_part(mat)
        ox, oy, oz = origin
        ht = thickness * 0.5
        for f in range(folds):
            t0, t1 = f / folds, (f + 1) / folds
            x0 = ox + side * (0.12 + span * t0)
            x1 = ox + side * (0.12 + span * t1)
            y_top0 = oy + height * (0.45 * math.sin(t0 * math.pi * 0.9) + 0.15)
            y_top1 = oy + height * (0.45 * math.sin(t1 * math.pi * 0.9) + 0.15)
            y_bot0 = oy - height * (0.55 + 0.25 * math.sin(t0 * math.pi * 2.5))
            y_bot1 = oy - height * (0.55 + 0.25 * math.sin(t1 * math.pi * 2.5))
            z0 = oz + 0.18 + 0.35 * t0
            z1 = oz + 0.18 + 0.35 * t1
            # Front and back face with thickness
            if side > 0:
                part.add_quad((x0, y_bot0, z0 - ht), (x1, y_bot1, z1 - ht), (x1, y_top1, z1 - ht), (x0, y_top0, z0 - ht))
                part.add_quad((x1, y_bot1, z1 + ht), (x0, y_bot0, z0 + ht), (x0, y_top0, z0 + ht), (x1, y_top1, z1 + ht))
            else:
                part.add_quad((x1, y_bot1, z1 - ht), (x0, y_bot0, z0 - ht), (x0, y_top0, z0 - ht), (x1, y_top1, z1 - ht))
                part.add_quad((x0, y_bot0, z0 + ht), (x1, y_bot1, z1 + ht), (x1, y_top1, z1 + ht), (x0, y_top0, z0 + ht))
            # Top ridge
            part.add_quad((x0, y_top0, z0 - ht), (x1, y_top1, z1 - ht), (x1, y_top1, z1 + ht), (x0, y_top0, z0 + ht))


def export_glb(filepath: str, nodes: List[R6Node], materials: Dict[str, Material]) -> dict:
    """Exports nodes + materials to a spec-compliant glTF 2.0 binary (.glb)."""
    bin_data = bytearray()
    buffer_views = []
    accessors = []
    meshes_gltf = []
    nodes_gltf = []
    used_mat_names = []
    mat_index_map: Dict[str, int] = {}

    def pad4(buf: bytearray):
        while len(buf) % 4 != 0:
            buf.append(0)

    def add_buffer_view(data: bytes, target: int) -> int:
        pad4(bin_data)
        offset = len(bin_data)
        bin_data.extend(data)
        bv_idx = len(buffer_views)
        buffer_views.append({
            "buffer": 0,
            "byteOffset": offset,
            "byteLength": len(data),
            "target": target,
        })
        return bv_idx

    total_tris = 0
    global_min = [1e9, 1e9, 1e9]
    global_max = [-1e9, -1e9, -1e9]

    for node in nodes:
        if not node.parts:
            continue
        primitives = []
        for mat_name, part in node.parts.items():
            if not part.indices:
                continue
            if mat_name not in mat_index_map:
                mat_index_map[mat_name] = len(used_mat_names)
                used_mat_names.append(mat_name)
            mat_idx = mat_index_map[mat_name]

            # Positions
            pos_bytes = bytearray()
            pmin = [1e9, 1e9, 1e9]
            pmax = [-1e9, -1e9, -1e9]
            for p in part.positions:
                pos_bytes.extend(struct.pack("<fff", p[0], p[1], p[2]))
                for k in range(3):
                    pmin[k] = min(pmin[k], p[k])
                    pmax[k] = max(pmax[k], p[k])
                    global_min[k] = min(global_min[k], p[k])
                    global_max[k] = max(global_max[k], p[k])
            pos_bv = add_buffer_view(bytes(pos_bytes), 34962)  # ARRAY_BUFFER
            pos_acc = len(accessors)
            accessors.append({
                "bufferView": pos_bv,
                "componentType": 5126,  # FLOAT
                "count": len(part.positions),
                "type": "VEC3",
                "min": [round(v, 5) for v in pmin],
                "max": [round(v, 5) for v in pmax],
            })

            # Normals
            nrm_bytes = bytearray()
            for n in part.normals:
                nrm_bytes.extend(struct.pack("<fff", n[0], n[1], n[2]))
            nrm_bv = add_buffer_view(bytes(nrm_bytes), 34962)
            nrm_acc = len(accessors)
            accessors.append({
                "bufferView": nrm_bv,
                "componentType": 5126,
                "count": len(part.normals),
                "type": "VEC3",
            })

            # UVs
            uv_bytes = bytearray()
            for uv in part.uvs:
                uv_bytes.extend(struct.pack("<ff", uv[0], uv[1]))
            uv_bv = add_buffer_view(bytes(uv_bytes), 34962)
            uv_acc = len(accessors)
            accessors.append({
                "bufferView": uv_bv,
                "componentType": 5126,
                "count": len(part.uvs),
                "type": "VEC2",
            })

            # Indices (UNSIGNED_INT)
            idx_bytes = bytearray()
            for idx in part.indices:
                idx_bytes.extend(struct.pack("<I", idx))
            idx_bv = add_buffer_view(bytes(idx_bytes), 34963)  # ELEMENT_ARRAY_BUFFER
            idx_acc = len(accessors)
            accessors.append({
                "bufferView": idx_bv,
                "componentType": 5125,  # UNSIGNED_INT
                "count": len(part.indices),
                "type": "SCALAR",
            })

            total_tris += len(part.indices) // 3
            primitives.append({
                "attributes": {
                    "POSITION": pos_acc,
                    "NORMAL": nrm_acc,
                    "TEXCOORD_0": uv_acc,
                },
                "indices": idx_acc,
                "material": mat_idx,
                "mode": 4,  # TRIANGLES
            })

        if primitives:
            mesh_idx = len(meshes_gltf)
            meshes_gltf.append({"name": node.name, "primitives": primitives})
            nodes_gltf.append({"name": node.name, "mesh": mesh_idx})

    pad4(bin_data)
    materials_gltf = [materials[m].to_gltf() for m in used_mat_names]

    gltf_json = {
        "asset": {
            "version": "2.0",
            "generator": "SoulSlayers-3D-Engine (PBR Matte R6 Modular)",
        },
        "scene": 0,
        "scenes": [{"name": "Scene", "nodes": list(range(len(nodes_gltf)))}],
        "nodes": nodes_gltf,
        "meshes": meshes_gltf,
        "materials": materials_gltf,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_data)}],
    }

    json_bytes = json.dumps(gltf_json, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_length = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
    header = struct.pack("<III", 0x46546C67, 2, total_length)
    json_chunk_hdr = struct.pack("<II", len(json_bytes), 0x4E4F534A)
    bin_chunk_hdr = struct.pack("<II", len(bin_data), 0x004E4942)

    with open(filepath, "wb") as f:
        f.write(header)
        f.write(json_chunk_hdr)
        f.write(json_bytes)
        f.write(bin_chunk_hdr)
        f.write(bin_data)

    dims = [
        round(global_max[k] - global_min[k], 3) if global_max[k] >= global_min[k] else 0.0
        for k in range(3)
    ]
    return {
        "triangles": total_tris,
        "parts": [n["name"] for n in nodes_gltf],
        "dimensions": {"x": dims[0], "y": dims[1], "z": dims[2]},
        "minY": round(global_min[1], 4) if global_min[1] < 1e8 else 0.0,
        "file_bytes": total_length,
    }

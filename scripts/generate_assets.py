#!/usr/bin/env python3
"""
Soul Slayers 3D v2 — Authentic Roblox R6 Style + Fierce/Menacing Expressions
Generates all 17 Enemies, 13 Bosses, and 30 separate Weapons in strictly PBR Matte
R6 Modular glTF 2.0 (.glb) format + manifest.json.
Orientation: +Y Up, facing -Z (Roblox forward), feet grounded at Y = 0.
"""

import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb_engine import Material, R6Node, export_glb

ROOT = Path("/home/antigravity/soul-slayers-3d")
ENEMIES_DIR = ROOT / "Enemies"
BOSSES_DIR = ROOT / "Bosses"
WEAPONS_DIR = ROOT / "Weapons"

ENEMIES_DIR.mkdir(parents=True, exist_ok=True)
BOSSES_DIR.mkdir(parents=True, exist_ok=True)
WEAPONS_DIR.mkdir(parents=True, exist_ok=True)


def make_materials(palette: dict) -> dict:
    mats = {}
    defaults = {
        "bone": ("#DCD4C4", 0.78, 0.04),
        "bone_dark": ("#9E9583", 0.84, 0.05),
        "skin_pale": ("#C7BFB2", 0.86, 0.0),
        "skin_warm": ("#B59A82", 0.85, 0.0),
        "charcoal": ("#1E2025", 0.88, 0.05),
        "obsidian": ("#121317", 0.60, 0.28),
        "slate": ("#353A42", 0.76, 0.20),
        "iron": ("#4A4F59", 0.52, 0.70),
        "steel": ("#858C96", 0.44, 0.80),
        "silver_matte": ("#ADB3BC", 0.44, 0.76),
        "bronze": ("#82653F", 0.54, 0.66),
        "gold_tarnished": ("#A88A49", 0.48, 0.72),
        "ivory": ("#DDD6C7", 0.84, 0.02),
        "white_cloth": ("#CFC9BD", 0.90, 0.01),
        "grey_cloth": ("#5B5E63", 0.92, 0.01),
        "brown_cloth": ("#4F4032", 0.92, 0.01),
        "navy_cloth": ("#191F2B", 0.90, 0.02),
        "crimson_matte": ("#572125", 0.88, 0.03),
        "purple_matte": ("#32253D", 0.88, 0.04),
        "olive_cloth": ("#414436", 0.92, 0.02),
        "rose_ivory": ("#B59996", 0.88, 0.02),
        "blue_grey": ("#516373", 0.86, 0.08),
        "green_steel": ("#4B5E57", 0.48, 0.65),
        "leather": ("#261F1A", 0.82, 0.06),
        "blonde": ("#B59C64", 0.82, 0.02),
        "blue_hair": ("#456478", 0.84, 0.02),
        "wood_dark": ("#34261C", 0.90, 0.02),
        "hogyoku_matte": ("#4D6678", 0.46, 0.30),
        "eye_red_matte": ("#7A2424", 0.72, 0.05),
        "eye_gold_matte": ("#9E7D38", 0.70, 0.08),
        "scar_matte": ("#6E4842", 0.88, 0.0),
    }
    for k, (hx, rough, met) in defaults.items():
        mats[k] = Material(k, hx, rough, met)
    for k, val in palette.items():
        if isinstance(val, tuple):
            mats[k] = Material(k, val[0], val[1], val[2])
        else:
            mats[k] = Material(k, val, 0.86, 0.06)
    return mats


def add_r6_bevel_block(node: R6Node, mat: str, center, size, rot=(0, 0, 0), subdiv=3):
    """Authentic Roblox R6 block with crisp layered beveled edges for higher visual craft."""
    cx, cy, cz = center
    sx, sy, sz = size
    node.add_box(mat, (cx, cy, cz), (sx * 0.94, sy, sz * 0.94), rot=rot, subdiv=subdiv)
    node.add_box(mat, (cx, cy, cz), (sx, sy * 0.92, sz * 0.88), rot=rot, subdiv=max(2, subdiv - 1))
    node.add_box(mat, (cx, cy, cz), (sx * 0.88, sy * 0.92, sz), rot=rot, subdiv=max(2, subdiv - 1))


def build_base_r6(cfg: dict, is_boss: bool = False):
    """
    Authentic Roblox R6 proportions (classic blocky silhouette):
      - Legs:  1.0 x 2.0 x 1.0  (feet grounded at Y = 0)
      - Torso: 2.0 x 2.0 x 1.0  (Y = 2.0 to 4.0)
      - Arms:  1.0 x 2.0 x 1.0  (slight aggressive stance)
      - Head:  1.25 x 1.2 x 1.2 (iconic Roblox cylindrical-blocky head, Y = 4.0 to 5.2)
    Every character has a FIERCE, ANGRY, BATTLE-HARDENED face (zero smiling!).
    """
    s = cfg.get("scale", 1.0)
    sub = 4 if is_boss else 3
    seg_h = 20 if is_boss else 14
    seg_c = 16 if is_boss else 12

    mats = make_materials(cfg.get("palette", {}))
    body_mat = cfg.get("body_mat", "charcoal")
    cloth_mat = cfg.get("cloth_mat", body_mat)
    trim_mat = cfg.get("trim_mat", "ivory")
    accent_mat = cfg.get("accent_mat", "iron")
    head_mat = cfg.get("head_mat", "skin_warm")
    leg_mat = cfg.get("leg_mat", cloth_mat)
    arm_mat = cfg.get("arm_mat", cloth_mat)
    faction = cfg.get("faction", "SHINIGAMY")
    feats = cfg.get("features", [])
    arm_angle = cfg.get("arm_angle", 0.16 if is_boss else 0.12)

    Head = R6Node("Head")
    Torso = R6Node("Torso")
    LeftArm = R6Node("LeftArm")
    RightArm = R6Node("RightArm")
    LeftLeg = R6Node("LeftLeg")
    RightLeg = R6Node("RightLeg")

    # ============================================================
    # 1) R6 LEGS (Y = 0.0 to 2.0)
    # ============================================================
    for leg_node, sx, side in [(LeftLeg, -0.52 * s, -1), (RightLeg, 0.52 * s, 1)]:
        # Main R6 leg block
        add_r6_bevel_block(leg_node, leg_mat, (sx, 1.02 * s, 0), (0.98 * s, 1.98 * s, 0.98 * s), subdiv=sub)
        # Heavy combat boot
        boot_mat = "obsidian" if faction in ("HOLLOV", "KUINCY") else "leather"
        leg_node.add_box(boot_mat, (sx, 0.22 * s, -0.06 * s), (1.06 * s, 0.44 * s, 1.16 * s), subdiv=2)
        leg_node.add_box(accent_mat, (sx, 0.42 * s, -0.04 * s), (1.08 * s, 0.12 * s, 1.12 * s), subdiv=2)
        # Armored greave / shin plate
        leg_node.add_box(accent_mat, (sx, 0.92 * s, -0.49 * s), (0.82 * s, 0.72 * s, 0.12 * s), subdiv=2)
        # Knee guard angled forward
        leg_node.add_box(trim_mat if is_boss else accent_mat, (sx, 1.28 * s, -0.52 * s), (0.68 * s, 0.26 * s, 0.14 * s), subdiv=2)
        if is_boss:
            # Thigh armor band
            leg_node.add_box(accent_mat, (sx, 1.72 * s, -0.48 * s), (0.86 * s, 0.24 * s, 0.12 * s), subdiv=2)
            # Side strap buckle
            leg_node.add_box("gold_tarnished" if faction == "KUINCY" else "bronze",
                             (sx + side * 0.50 * s, 1.02 * s, 0), (0.08 * s, 0.28 * s, 0.28 * s))

    # ============================================================
    # 2) R6 TORSO (Y = 2.0 to 4.0)
    # ============================================================
    add_r6_bevel_block(Torso, cloth_mat, (0, 3.0 * s, 0), (2.02 * s, 2.0 * s, 1.04 * s), subdiv=sub)
    # Layered waist obi / belt + central buckle
    Torso.add_box(cfg.get("belt_mat", trim_mat), (0, 2.24 * s, 0), (2.14 * s, 0.36 * s, 1.14 * s), subdiv=sub)
    Torso.add_box(accent_mat, (0, 2.24 * s, -0.58 * s), (0.52 * s, 0.38 * s, 0.12 * s), subdiv=2)
    # Tassets / armored waist flaps (gives powerful samurai silhouette)
    for sx in (-0.72 * s, 0.72 * s):
        Torso.add_box(cloth_mat, (sx, 1.88 * s, -0.44 * s), (0.68 * s, 0.46 * s, 0.16 * s), rot=(-0.18, 0, 0), subdiv=2)
        Torso.add_box(trim_mat, (sx, 1.66 * s, -0.48 * s), (0.70 * s, 0.10 * s, 0.18 * s), rot=(-0.18, 0, 0))
    # High samurai collar
    Torso.add_box(trim_mat, (0, 3.98 * s, 0.08 * s), (1.42 * s, 0.34 * s, 1.16 * s), subdiv=2)
    Torso.add_box(cloth_mat, (0, 4.02 * s, 0.22 * s), (1.30 * s, 0.38 * s, 0.76 * s), subdiv=2)
    # Crossed chest lapels / samurai harness
    Torso.add_box(trim_mat, (-0.34 * s, 3.22 * s, -0.53 * s), (0.30 * s, 1.24 * s, 0.10 * s), rot=(0, 0, 0.28), subdiv=2)
    Torso.add_box(trim_mat, (0.34 * s, 3.22 * s, -0.53 * s), (0.30 * s, 1.24 * s, 0.10 * s), rot=(0, 0, -0.28), subdiv=2)
    # Sternum / chest armor plate on bosses and armored enemies
    if is_boss or cfg.get("pauldrons"):
        Torso.add_box(accent_mat, (0, 3.38 * s, -0.56 * s), (1.48 * s, 0.62 * s, 0.14 * s), subdiv=2)
        Torso.add_box(trim_mat, (0, 3.66 * s, -0.58 * s), (1.56 * s, 0.12 * s, 0.16 * s))

    # ============================================================
    # 3) R6 ARMS (Aggressive stance, slight outward angle + forward ready)
    # ============================================================
    for arm_node, side in [(LeftArm, -1), (RightArm, 1)]:
        ax = side * (1.54 * s)
        # Main R6 arm block
        add_r6_bevel_block(arm_node, arm_mat, (ax, 3.04 * s, -0.04 * s),
                           (0.96 * s, 1.94 * s, 0.96 * s), rot=(0.06, 0, side * arm_angle), subdiv=sub)
        # Elbow armor / sleeve wrap
        ex = side * (1.54 * s + math.sin(arm_angle) * 0.18 * s)
        arm_node.add_box(trim_mat, (ex, 3.00 * s, -0.04 * s),
                         (1.04 * s, 0.18 * s, 1.04 * s), rot=(0.06, 0, side * arm_angle), subdiv=2)
        # Armored forearm bracer
        fx = side * (1.54 * s + math.sin(arm_angle) * 0.48 * s)
        arm_node.add_box(accent_mat, (fx, 2.52 * s, -0.06 * s),
                         (1.08 * s, 0.54 * s, 1.08 * s), rot=(0.06, 0, side * arm_angle), subdiv=2)
        # Clenched fist / gauntlet (never open/friendly)
        hx = side * (1.54 * s + math.sin(arm_angle) * 0.88 * s)
        hand_mat = "obsidian" if (cfg.get("gloved") or faction == "HOLLOV") else head_mat
        arm_node.add_box(hand_mat, (hx, 2.12 * s, -0.08 * s), (0.88 * s, 0.38 * s, 0.90 * s), subdiv=2)
        # Knuckle ridge
        arm_node.add_box(accent_mat, (hx, 2.02 * s, -0.52 * s), (0.78 * s, 0.14 * s, 0.10 * s))
        # Pauldrons / layered samurai shoulder guards
        if cfg.get("pauldrons") or is_boss:
            p_mat = cfg.get("pauldron_mat", accent_mat)
            arm_node.add_box(p_mat, (side * 1.62 * s, 3.88 * s, 0),
                             (1.18 * s, 0.44 * s, 1.24 * s), rot=(0, 0, -side * 0.28), subdiv=2)
            arm_node.add_box(trim_mat, (side * 1.72 * s, 4.10 * s, 0),
                             (1.04 * s, 0.14 * s, 1.18 * s), rot=(0, 0, -side * 0.28))
            if is_boss:
                # Secondary spiked shoulder rim
                arm_node.add_cone(p_mat, (side * 2.12 * s, 4.22 * s, 0),
                                  0.18 * s, 0.52 * s, segs=6, rot=(0, 0, -side * 0.65))

    # ============================================================
    # 4) ICONIC ROBLOX R6 HEAD + FIERCE / ANGRY FACE
    # ============================================================
    # Classic R6 cylindrical head with slight bevel (clean, unmistakable Roblox R6 silhouette)
    Head.add_cylinder(head_mat, (0, 4.62 * s, 0), 0.64 * s, 0.64 * s, 1.16 * s, segments=seg_h, rings=2)
    Head.add_cylinder(head_mat, (0, 5.20 * s, 0), 0.64 * s, 0.54 * s, 0.14 * s, segments=seg_h, rings=1)
    Head.add_cylinder(head_mat, (0, 4.04 * s, 0), 0.54 * s, 0.64 * s, 0.14 * s, segments=seg_h, rings=1)

    # Neck guard / shadow under chin
    Head.add_cylinder("obsidian", (0, 4.00 * s, 0), 0.42 * s, 0.42 * s, 0.18 * s, segments=12)

    # FIERCE, MENACING EXPRESSION (Zero smiling!)
    eye_mat = "eye_red_matte" if faction == "HOLLOV" else ("eye_gold_matte" if faction == "KUINCY" else "obsidian")
    # Deep recessed dark eye sockets
    Head.add_box("obsidian", (-0.23 * s, 4.64 * s, -0.59 * s), (0.26 * s, 0.14 * s, 0.10 * s), rot=(0, 0, -0.22))
    Head.add_box("obsidian", (0.23 * s, 4.64 * s, -0.59 * s), (0.26 * s, 0.14 * s, 0.10 * s), rot=(0, 0, 0.22))
    # Narrow fierce glare slits inside sockets (strictly matte!)
    Head.add_box(eye_mat, (-0.22 * s, 4.63 * s, -0.64 * s), (0.16 * s, 0.05 * s, 0.04 * s), rot=(0, 0, -0.24))
    Head.add_box(eye_mat, (0.22 * s, 4.63 * s, -0.64 * s), (0.16 * s, 0.05 * s, 0.04 * s), rot=(0, 0, 0.24))
    # Heavy angry furrowed brows (angled sharply inward downward = fierce/angry!)
    Head.add_box("charcoal", (-0.24 * s, 4.78 * s, -0.63 * s), (0.34 * s, 0.09 * s, 0.10 * s), rot=(0, 0, -0.36))
    Head.add_box("charcoal", (0.24 * s, 4.78 * s, -0.63 * s), (0.34 * s, 0.09 * s, 0.10 * s), rot=(0, 0, 0.36))
    # Grim frowning / clenched jaw mouth (NEVER smiling)
    Head.add_box("obsidian", (0, 4.32 * s, -0.61 * s), (0.38 * s, 0.07 * s, 0.08 * s))
    Head.add_box("obsidian", (-0.18 * s, 4.28 * s, -0.61 * s), (0.08 * s, 0.08 * s, 0.08 * s), rot=(0, 0, 0.45))
    Head.add_box("obsidian", (0.18 * s, 4.28 * s, -0.61 * s), (0.08 * s, 0.08 * s, 0.08 * s), rot=(0, 0, -0.45))
    # Clenched grim teeth lines on Hollows/Bosses
    if is_boss or faction == "HOLLOV":
        Head.add_box("bone", (0, 4.32 * s, -0.65 * s), (0.28 * s, 0.04 * s, 0.03 * s))
        Head.add_box("scar_matte", (-0.28 * s, 4.52 * s, -0.61 * s), (0.04 * s, 0.34 * s, 0.04 * s), rot=(0, 0, 0.25))

    # ============================================================
    # 5) CHARACTER-SPECIFIC SCULPTED FEATURES
    # ============================================================
    if "mask_hollow" in feats:
        # Aggressive sculpted skull mask covering front of R6 head
        Head.add_box("bone", (0, 4.66 * s, -0.34 * s), (1.16 * s, 1.08 * s, 0.68 * s), subdiv=3)
        # Cheekbone ridges
        Head.add_box("bone_dark", (-0.42 * s, 4.46 * s, -0.64 * s), (0.34 * s, 0.24 * s, 0.18 * s), rot=(0, 0.28, -0.22))
        Head.add_box("bone_dark", (0.42 * s, 4.46 * s, -0.64 * s), (0.34 * s, 0.24 * s, 0.18 * s), rot=(0, -0.28, 0.22))
        # Hollow angry triangular eye voids
        Head.add_box("obsidian", (-0.26 * s, 4.70 * s, -0.69 * s), (0.26 * s, 0.18 * s, 0.08 * s), rot=(0, 0, -0.32))
        Head.add_box("obsidian", (0.26 * s, 4.70 * s, -0.69 * s), (0.26 * s, 0.18 * s, 0.08 * s), rot=(0, 0, 0.32))
        # Jagged fanged jaw
        Head.add_box("obsidian", (0, 4.30 * s, -0.68 * s), (0.64 * s, 0.16 * s, 0.10 * s))
        for fx in (-0.20 * s, -0.07 * s, 0.07 * s, 0.20 * s):
            Head.add_cone("bone", (fx, 4.35 * s, -0.71 * s), 0.055 * s, 0.15 * s, segs=5, rot=(math.pi, 0, 0))

    if "mask_long" in feats:
        Head.add_cylinder("bone", (0, 4.60 * s, -0.92 * s), 0.12 * s, 0.44 * s, 0.96 * s,
                          segments=seg_c, rot=(math.pi * 0.48, 0, 0), rings=3)
        Head.add_box("bone_dark", (0, 4.74 * s, -0.92 * s), (0.14 * s, 0.16 * s, 0.88 * s))

    if "mask_jaw" in feats:
        Head.add_box("bone", (0.34 * s, 4.34 * s, -0.44 * s), (0.44 * s, 0.28 * s, 0.42 * s),
                     rot=(0, -0.45, 0.18), subdiv=2)
        for tx in (0.24 * s, 0.36 * s, 0.48 * s):
            Head.add_cone("bone", (tx, 4.44 * s, -0.60 * s), 0.045 * s, 0.14 * s, segs=5)

    if "mask_half" in feats:
        Head.add_box("bone", (0, 4.32 * s, -0.48 * s), (1.06 * s, 0.32 * s, 0.38 * s), subdiv=2)
        Head.add_box("obsidian", (0, 4.32 * s, -0.67 * s), (0.76 * s, 0.08 * s, 0.04 * s))

    if "horns_curved" in feats:
        hmat = cfg.get("horn_mat", "bone")
        Head.add_curved_horn(hmat, (-0.42 * s, 5.12 * s, -0.10 * s), 0.98 * s, 0.14 * s, (-0.85, 0.95, -0.15), segs=8, steps=6)
        Head.add_curved_horn(hmat, (0.42 * s, 5.12 * s, -0.10 * s), 0.98 * s, 0.14 * s, (0.85, 0.95, -0.15), segs=8, steps=6)

    if "antlers" in feats:
        for side in (-1, 1):
            Head.add_curved_horn("bone", (side * 0.38 * s, 5.18 * s, 0), 1.48 * s, 0.12 * s, (side * 0.72, 1.0, 0.05), segs=8, steps=7)
            Head.add_curved_horn("bone_dark", (side * 0.74 * s, 5.66 * s, 0), 0.72 * s, 0.07 * s, (side * 0.9, 0.6, -0.2), segs=6, steps=5)
            Head.add_curved_horn("bone_dark", (side * 0.56 * s, 5.96 * s, 0.12 * s), 0.62 * s, 0.06 * s, (side * 0.3, 1.0, 0.2), segs=6, steps=4)

    if "hair_spiky" in feats:
        hmat = cfg.get("hair_mat", "charcoal")
        # Dense anime hair cap + sharp aggressive spikes
        Head.add_cylinder(hmat, (0, 5.06 * s, 0.06 * s), 0.70 * s, 0.64 * s, 0.42 * s, segments=14, rings=2)
        for i in range(9 if is_boss else 7):
            ang = -1.35 + (2.7 * i / max(1, (8 if is_boss else 6)))
            Head.add_cone(hmat, (math.sin(ang) * 0.48 * s, 5.28 * s, math.cos(ang) * 0.34 * s),
                          0.22 * s, 0.74 * s, segs=7, rot=(0.52, ang, -ang * 0.48))

    if "hair_topknot" in feats:
        Head.add_cylinder("charcoal", (0, 5.34 * s, 0.10 * s), 0.26 * s, 0.18 * s, 0.46 * s, segments=12, rings=2)
        Head.add_box("crimson_matte", (0, 4.96 * s, 0), (1.36 * s, 0.18 * s, 1.36 * s), subdiv=2)

    if "crown" in feats:
        cmat = cfg.get("crown_mat", "gold_tarnished")
        Head.add_cylinder(cmat, (0, 5.24 * s, 0), 0.64 * s, 0.70 * s, 0.30 * s, segments=16, rings=2)
        for i in range(7):
            a = 2 * math.pi * i / 7
            Head.add_cone(cmat, (math.cos(a) * 0.64 * s, 5.58 * s, math.sin(a) * 0.64 * s), 0.12 * s, 0.48 * s, segs=6)

    if "helmet_cap" in feats:
        Head.add_cylinder(cloth_mat, (0, 5.14 * s, 0), 0.72 * s, 0.66 * s, 0.36 * s, segments=14, rings=2)
        Head.add_box("obsidian", (0, 4.96 * s, -0.58 * s), (1.16 * s, 0.10 * s, 0.48 * s))

    if "eyepatch" in feats:
        Head.add_box("obsidian", (0.26 * s, 4.66 * s, -0.64 * s), (0.34 * s, 0.26 * s, 0.12 * s))
        Head.add_cylinder("leather", (0, 4.72 * s, 0), 0.67 * s, 0.67 * s, 0.09 * s, segments=16, rot=(0.16, 0, 0.24))

    if "ribs" in feats:
        for i in range(4):
            y = (2.62 + i * 0.32) * s
            Torso.add_box("bone", (0, y, -0.56 * s), (1.84 * s, 0.12 * s, 0.18 * s), subdiv=2)
            Torso.add_box("bone_dark", (0, y, 0.56 * s), (1.36 * s, 0.12 * s, 0.20 * s), subdiv=2)

    if "back_spines" in feats:
        for i in range(5):
            y = (2.55 + i * 0.38) * s
            Torso.add_cone("bone", (0, y, 0.74 * s), 0.14 * s, 0.68 * s, segs=7, rot=(1.18, 0, 0))

    if "cloak" in feats:
        cmat = cfg.get("cloak_mat", cloth_mat)
        Torso.add_box(cmat, (0, 2.52 * s, 0.64 * s), (2.34 * s, 3.05 * s, 0.16 * s), rot=(0.14, 0, 0), subdiv=sub)
        Torso.add_box(trim_mat, (0, 1.06 * s, 0.82 * s), (2.38 * s, 0.24 * s, 0.18 * s), subdiv=2)

    if "haori" in feats:
        Torso.add_box("white_cloth", (0, 2.72 * s, 0.60 * s), (2.28 * s, 2.52 * s, 0.14 * s), rot=(0.10, 0, 0), subdiv=sub)
        for sx in (-1.02 * s, 1.02 * s):
            Torso.add_box("white_cloth", (sx, 2.72 * s, -0.02 * s), (0.36 * s, 2.48 * s, 1.18 * s), subdiv=2)

    if "scarf" in feats:
        smat = cfg.get("scarf_mat", "grey_cloth")
        Torso.add_cylinder(smat, (0, 4.04 * s, 0), 0.82 * s, 0.88 * s, 0.42 * s, segments=16, rings=2)
        Torso.add_box(smat, (0.30 * s, 2.92 * s, 0.68 * s), (0.52 * s, 1.92 * s, 0.14 * s), rot=(0.18, 0, 0.14), subdiv=3)

    if "wings_bat" in feats:
        wmat = cfg.get("wing_mat", "charcoal")
        Torso.add_wing_panel(wmat, (-0.35 * s, 3.68 * s, 0.54 * s), -1, span=2.10 * s, height=1.78 * s, thickness=0.07 * s, folds=6)
        Torso.add_wing_panel(wmat, (0.35 * s, 3.68 * s, 0.54 * s), 1, span=2.10 * s, height=1.78 * s, thickness=0.07 * s, folds=6)

    if "wings_ivory" in feats:
        Torso.add_wing_panel("ivory", (-0.35 * s, 3.74 * s, 0.58 * s), -1, span=1.90 * s, height=1.65 * s, thickness=0.09 * s, folds=6)
        Torso.add_wing_panel("ivory", (0.35 * s, 3.74 * s, 0.58 * s), 1, span=1.90 * s, height=1.65 * s, thickness=0.09 * s, folds=6)

    if "hogyoku" in feats:
        Torso.add_box("obsidian", (0, 3.38 * s, -0.60 * s), (0.52 * s, 0.52 * s, 0.14 * s), rot=(0, 0, 0.785), subdiv=2)
        Torso.add_sphere("hogyoku_matte", (0, 3.38 * s, -0.66 * s), (0.17 * s, 0.17 * s, 0.17 * s), segs=12, rings=8)

    if "cross_emblem" in feats:
        Torso.add_box("gold_tarnished", (0, 3.38 * s, -0.60 * s), (0.14 * s, 0.90 * s, 0.08 * s))
        Torso.add_box("gold_tarnished", (0, 3.48 * s, -0.60 * s), (0.66 * s, 0.14 * s, 0.08 * s))

    nodes = [Head, Torso, LeftArm, RightArm, LeftLeg, RightLeg]
    return nodes, mats


def build_weapon(wtype: str, mats: dict, is_boss: bool = False) -> R6Node:
    W = R6Node("Weapon")
    blade_mat = "steel" if not is_boss else "silver_matte"
    guard_mat = "gold_tarnished" if is_boss else "iron"

    if wtype == "katana":
        W.add_cylinder("leather", (0, 0.45, 0), 0.065, 0.065, 0.92, segments=10, rings=2)
        W.add_cylinder(guard_mat, (0, 0.94, 0), 0.24, 0.24, 0.07, segments=12)
        W.add_box(blade_mat, (0, 2.60, 0), (0.06, 3.32, 0.16), subdiv=3 if is_boss else 2)
        W.add_cone(blade_mat, (0, 4.40, 0), 0.10, 0.34, segs=6)
    elif wtype == "odachi":
        W.add_cylinder("leather", (0, 0.65, 0), 0.07, 0.07, 1.32, segments=10, rings=2)
        W.add_cylinder(guard_mat, (0, 1.34, 0), 0.28, 0.28, 0.08, segments=12)
        W.add_box("slate", (0, 3.60, 0), (0.07, 4.52, 0.20), subdiv=4 if is_boss else 2)
        W.add_cone("slate", (0, 6.02, 0), 0.13, 0.42, segs=6)
    elif wtype == "greatsword":
        W.add_cylinder("leather", (0, 0.60, 0), 0.09, 0.09, 1.22, segments=10, rings=2)
        W.add_box(guard_mat, (0, 1.26, 0), (1.22, 0.20, 0.26), subdiv=2)
        W.add_box("obsidian", (0, 3.30, 0), (0.56, 3.96, 0.14), subdiv=4 if is_boss else 2)
        W.add_box("bronze", (0, 3.05, 0), (0.16, 3.16, 0.18), subdiv=2)
        W.add_cone("obsidian", (0, 5.56, 0), 0.28, 0.64, segs=6)
    elif wtype == "bone_blade":
        W.add_cylinder("bone_dark", (0, 0.45, 0), 0.085, 0.085, 0.92, segments=8)
        W.add_box("bone", (0, 2.30, 0), (0.12, 2.92, 0.38), subdiv=3)
        for i in range(4):
            W.add_cone("bone", (0, 1.35 + i * 0.58, -0.24), 0.09, 0.32, segs=6, rot=(-1.2, 0, 0))
    elif wtype == "bone_cleaver":
        W.add_cylinder("wood_dark", (0, 0.60, 0), 0.11, 0.11, 1.22, segments=10)
        W.add_box("bone", (0, 2.48, -0.10), (0.16, 2.82, 0.90), subdiv=4)
        W.add_box("bone_dark", (0, 2.48, 0.30), (0.20, 2.88, 0.20), subdiv=2)
    elif wtype == "twin_axes":
        for ox in (-0.58, 0.58):
            W.add_cylinder("wood_dark", (ox, 1.75, 0), 0.095, 0.085, 3.55, segments=10, rings=2)
            W.add_box("iron", (ox, 2.88, -0.46), (0.14, 1.40, 1.00), subdiv=3)
            W.add_box("bronze", (ox, 2.88, 0), (0.28, 0.48, 0.34), subdiv=2)
    elif wtype == "spear":
        W.add_cylinder("green_steel", (0, 2.15, 0), 0.06, 0.06, 4.35, segments=10, rings=3)
        W.add_cone("green_steel", (0, 4.78, 0), 0.18, 0.96, segs=8)
    elif wtype == "skull_staff":
        W.add_cylinder("wood_dark", (0, 1.85, 0), 0.08, 0.07, 3.75, segments=10, rings=3)
        W.add_sphere("bone", (0, 3.90, 0), (0.30, 0.34, 0.30), segs=12, rings=8)
        W.add_curved_horn("bone_dark", (-0.18, 4.10, 0), 0.48, 0.065, (-0.7, 0.9, 0), segs=6, steps=4)
        W.add_curved_horn("bone_dark", (0.18, 4.10, 0), 0.48, 0.065, (0.7, 0.9, 0), segs=6, steps=4)
    else:
        W.add_cylinder("iron", (0, 0.40, 0), 0.075, 0.075, 0.82, segments=8)
        W.add_box("slate", (0, 1.88, 0), (0.09, 2.30, 0.20), subdiv=2)
    return W


ENEMIES = [
    {"name": "Basic Hollov", "level": 5, "faction": "HOLLOV", "region": "CarakuraTown", "weapon": "bone_blade",
     "body_mat": "charcoal", "cloth_mat": "charcoal", "head_mat": "charcoal", "trim_mat": "bone", "accent_mat": "obsidian",
     "features": ["mask_hollow"]},
    {"name": "Shrieker Hollov", "level": 50, "faction": "HOLLOV", "region": "CarakuraTown", "weapon": "bone_blade",
     "body_mat": "charcoal", "cloth_mat": "slate", "head_mat": "charcoal", "trim_mat": "bone", "accent_mat": "obsidian",
     "features": ["mask_hollow", "mask_long", "wings_bat"]},
    {"name": "Rucongai Bandit", "level": 220, "faction": "SHINIGAMY", "region": "Rucongai", "weapon": "katana",
     "body_mat": "brown_cloth", "cloth_mat": "brown_cloth", "trim_mat": "grey_cloth", "accent_mat": "iron",
     "features": ["scarf"]},
    {"name": "Corrupt Soul Reapar", "level": 300, "faction": "SHINIGAMY", "region": "Rucongai", "weapon": "katana",
     "body_mat": "obsidian", "cloth_mat": "obsidian", "trim_mat": "bone_dark", "accent_mat": "iron",
     "pauldrons": True, "features": ["mask_half", "back_spines"]},
    {"name": "Seated Officer", "level": 480, "faction": "SHINIGAMY", "region": "Seireitey", "weapon": "katana",
     "body_mat": "navy_cloth", "cloth_mat": "navy_cloth", "trim_mat": "white_cloth", "accent_mat": "iron",
     "features": ["hair_spiky"]},
    {"name": "Lieutenant Squad", "level": 600, "faction": "SHINIGAMY", "region": "Seireitey", "weapon": "katana",
     "body_mat": "navy_cloth", "cloth_mat": "navy_cloth", "trim_mat": "ivory", "accent_mat": "steel",
     "pauldrons": True, "features": ["scarf", "hair_spiky"]},
    {"name": "Gillian Menoz Grande", "level": 880, "faction": "HOLLOV", "region": "MenozForest", "weapon": "bone_blade",
     "scale": 1.22, "body_mat": "obsidian", "cloth_mat": "obsidian", "head_mat": "obsidian", "trim_mat": "bone", "accent_mat": "bone_dark",
     "features": ["mask_hollow", "mask_long", "cloak"]},
    {"name": "Adjuchaz Beast", "level": 1000, "faction": "HOLLOV", "region": "MenozForest", "weapon": "bone_cleaver",
     "scale": 1.12, "body_mat": "slate", "cloth_mat": "slate", "head_mat": "bone_dark", "trim_mat": "bone", "accent_mat": "bone",
     "pauldrons": True, "features": ["mask_hollow", "horns_curved", "back_spines"]},
    {"name": "Numeron Arrankar", "level": 1180, "faction": "ARRANKAR", "region": "HuekoMundo", "weapon": "katana",
     "body_mat": "ivory", "cloth_mat": "ivory", "trim_mat": "obsidian", "accent_mat": "charcoal",
     "features": ["mask_jaw", "hair_spiky"]},
    {"name": "Privaron Espata", "level": 1320, "faction": "ARRANKAR", "region": "HuekoMundo", "weapon": "odachi",
     "body_mat": "white_cloth", "cloth_mat": "white_cloth", "trim_mat": "obsidian", "accent_mat": "iron",
     "pauldrons": True, "features": ["mask_jaw", "hair_spiky"]},
    {"name": "Frakcion Elite", "level": 1680, "faction": "ARRANKAR", "region": "HuekoMundo", "weapon": "katana",
     "body_mat": "white_cloth", "cloth_mat": "charcoal", "trim_mat": "ivory", "accent_mat": "steel",
     "pauldrons": True, "features": ["scarf", "mask_half"]},
    {"name": "Top Espata Guard", "level": 1820, "faction": "ARRANKAR", "region": "FakeCarakura", "weapon": "odachi",
     "body_mat": "white_cloth", "cloth_mat": "white_cloth", "trim_mat": "obsidian", "accent_mat": "silver_matte",
     "pauldrons": True, "features": ["mask_half", "cloak"]},
    {"name": "Soldot Trooper", "level": 2020, "faction": "KUINCY", "region": "Wandenreikh", "weapon": "katana",
     "body_mat": "grey_cloth", "cloth_mat": "white_cloth", "trim_mat": "slate", "accent_mat": "iron",
     "features": ["helmet_cap", "cloak"]},
    {"name": "Sternrytter Elite", "level": 2175, "faction": "KUINCY", "region": "Wandenreikh", "weapon": "odachi",
     "body_mat": "white_cloth", "cloth_mat": "white_cloth", "trim_mat": "gold_tarnished", "accent_mat": "gold_tarnished",
     "pauldrons": True, "features": ["cloak", "cross_emblem"]},
    {"name": "Divine Guard", "level": 2380, "faction": "DIVINE", "region": "Wandenreikh", "weapon": "spear",
     "body_mat": "blue_grey", "cloth_mat": "white_cloth", "trim_mat": "gold_tarnished", "accent_mat": "gold_tarnished",
     "pauldrons": True, "features": ["helmet_cap", "cloak"]},
    {"name": "Zero Squod Trial", "level": 2480, "faction": "DIVINE", "region": "Reiokiu", "weapon": "katana",
     "body_mat": "ivory", "cloth_mat": "grey_cloth", "trim_mat": "gold_tarnished", "accent_mat": "bronze",
     "pauldrons": True, "features": ["scarf", "hair_topknot"]},
    {"name": "Dangay Sentinel", "level": 2600, "faction": "DIVINE", "region": "Dangay", "weapon": "greatsword",
     "scale": 1.10, "body_mat": "obsidian", "cloth_mat": "slate", "trim_mat": "bronze", "accent_mat": "bronze",
     "pauldrons": True, "features": ["scarf", "helmet_cap", "ribs"]},
]

BOSSES = [
    {"name": "Fyshbone D", "level": 100, "faction": "HOLLOV", "region": "CarakuraTown", "weapon": "bone_blade",
     "scale": 1.18, "body_mat": "charcoal", "cloth_mat": "obsidian", "head_mat": "charcoal", "trim_mat": "bone", "accent_mat": "bone_dark",
     "pauldrons": True, "features": ["mask_hollow", "ribs", "back_spines"]},
    {"name": "Grand Fysher", "level": 125, "faction": "HOLLOV", "region": "CarakuraTown", "weapon": "bone_cleaver",
     "scale": 1.24, "body_mat": "brown_cloth", "cloth_mat": "charcoal", "head_mat": "charcoal", "trim_mat": "crimson_matte", "accent_mat": "bone",
     "pauldrons": True, "features": ["mask_hollow", "horns_curved", "cloak", "back_spines"]},
    {"name": "Jidanbo Ikkansaka", "level": 400, "faction": "SHINIGAMY", "region": "Seireitey", "weapon": "twin_axes",
     "scale": 1.35, "body_mat": "navy_cloth", "cloth_mat": "navy_cloth", "trim_mat": "bronze", "accent_mat": "iron",
     "pauldrons": True, "features": ["hair_topknot", "cloak"]},
    {"name": "Whispering Ravager", "level": 425, "faction": "SHINIGAMY", "region": "Rucongai", "weapon": "odachi",
     "scale": 1.16, "body_mat": "olive_cloth", "cloth_mat": "olive_cloth", "trim_mat": "grey_cloth", "accent_mat": "slate",
     "pauldrons": True, "features": ["eyepatch", "scarf", "cloak"]},
    {"name": "Kenpachi Zaraky", "level": 750, "faction": "SHINIGAMY", "region": "Seireitey", "weapon": "odachi",
     "scale": 1.22, "body_mat": "navy_cloth", "cloth_mat": "navy_cloth", "trim_mat": "white_cloth", "accent_mat": "gold_tarnished",
     "pauldrons": True, "features": ["haori", "eyepatch", "hair_spiky"]},
    {"name": "Byakuya Kuchiky", "level": 825, "faction": "SHINIGAMY", "region": "Seireitey", "weapon": "katana",
     "scale": 1.15, "body_mat": "navy_cloth", "cloth_mat": "navy_cloth", "trim_mat": "rose_ivory", "accent_mat": "silver_matte",
     "scarf_mat": "rose_ivory", "features": ["haori", "scarf", "hair_spiky"]},
    {"name": "Rudbornn Cheluta", "level": 1125, "faction": "ARRANKAR", "region": "MenozForest", "weapon": "skull_staff",
     "scale": 1.20, "body_mat": "obsidian", "cloth_mat": "obsidian", "trim_mat": "ivory", "accent_mat": "bone",
     "pauldrons": True, "features": ["mask_hollow", "antlers", "cloak"]},
    {"name": "Grimmjov Jaegerjaquez", "level": 1475, "faction": "ARRANKAR", "region": "HuekoMundo", "weapon": "katana",
     "scale": 1.16, "body_mat": "white_cloth", "cloth_mat": "white_cloth", "trim_mat": "blue_grey", "accent_mat": "obsidian",
     "hair_mat": "blue_hair", "features": ["mask_jaw", "hair_spiky", "haori"]},
    {"name": "Ulquiorra Cifar", "level": 1600, "faction": "ARRANKAR", "region": "HuekoMundo", "weapon": "spear",
     "scale": 1.16, "body_mat": "skin_pale", "cloth_mat": "white_cloth", "head_mat": "skin_pale", "trim_mat": "green_steel", "accent_mat": "obsidian",
     "wing_mat": "obsidian", "features": ["horns_curved", "wings_bat", "cloak"]},
    {"name": "Sosuke Aizan Hogyoku", "level": 1975, "faction": "SHINIGAMY", "region": "FakeCarakura", "weapon": "katana",
     "scale": 1.20, "body_mat": "ivory", "cloth_mat": "ivory", "trim_mat": "obsidian", "accent_mat": "silver_matte",
     "pauldrons": True, "features": ["wings_ivory", "hogyoku", "cloak"]},
    {"name": "Jugram Haschvalth", "level": 2325, "faction": "KUINCY", "region": "Wandenreikh", "weapon": "greatsword",
     "scale": 1.18, "body_mat": "white_cloth", "cloth_mat": "white_cloth", "trim_mat": "gold_tarnished", "accent_mat": "gold_tarnished",
     "hair_mat": "blonde", "pauldrons": True, "features": ["cloak", "cross_emblem", "hair_spiky"]},
    {"name": "Yhvach Soul King", "level": 2600, "faction": "KUINCY", "region": "Reiokiu", "weapon": "greatsword",
     "scale": 1.26, "body_mat": "obsidian", "cloth_mat": "obsidian", "trim_mat": "crimson_matte", "accent_mat": "gold_tarnished",
     "pauldrons": True, "features": ["crown", "cloak", "cross_emblem"]},
    {"name": "Rift Sovereign", "level": 2600, "faction": "KUINCY", "region": "Dangay", "weapon": "greatsword",
     "scale": 1.30, "body_mat": "obsidian", "cloth_mat": "purple_matte", "trim_mat": "bronze", "accent_mat": "bronze",
     "pauldrons": True, "features": ["crown", "cloak", "ribs", "back_spines"]},
]


def safe_filename(name: str) -> str:
    return name.replace(" ", "_")


def main():
    manifest = {
        "project": "Soul Slayers 3D Asset Pack (v2 — Roblox R6 Fierce Edition)",
        "style": "Authentic Roblox R6 Blocky-Beveled Anime/Samurai (Fierce/Menacing)",
        "rig": "R6 Modular (Head, Torso, LeftArm, RightArm, LeftLeg, RightLeg + Separate Weapon)",
        "pbr": "Matte Only (emissiveFactor = [0,0,0], zero Neon/Emission)",
        "orientation": "+Y Up, Facing -Z (Roblox forward), Feet at Y=0",
        "counts": {"enemies": len(ENEMIES), "bosses": len(BOSSES), "total": len(ENEMIES) + len(BOSSES)},
        "characters": [],
    }

    for is_boss, group, folder in [(False, ENEMIES, ENEMIES_DIR), (True, BOSSES, BOSSES_DIR)]:
        role = "Boss" if is_boss else "Enemy"
        for cfg in group:
            fname = safe_filename(cfg["name"])
            nodes, mats = build_base_r6(cfg, is_boss=is_boss)
            char_path = folder / f"{fname}.glb"
            char_info = export_glb(str(char_path), nodes, mats)

            w_node = build_weapon(cfg["weapon"], mats, is_boss=is_boss)
            w_name = f"{fname}_Weapon"
            w_path = WEAPONS_DIR / f"{w_name}.glb"
            w_info = export_glb(str(w_path), [w_node], mats)

            entry = {
                "name": cfg["name"],
                "id": fname,
                "type": role,
                "level": cfg["level"],
                "faction": cfg["faction"],
                "region": cfg["region"],
                "scale": cfg.get("scale", 1.0),
                "path": f"{folder.name}/{fname}.glb",
                "weapon_type": cfg["weapon"],
                "weapon_path": f"Weapons/{w_name}.glb",
                "triangles": char_info["triangles"],
                "weapon_triangles": w_info["triangles"],
                "parts": char_info["parts"],
                "dimensions": char_info["dimensions"],
                "weapon_dimensions": w_info["dimensions"],
                "minY": char_info["minY"],
                "file_bytes": char_info["file_bytes"],
                "weapon_file_bytes": w_info["file_bytes"],
                "emissive": 0,
            }
            manifest["characters"].append(entry)
            print(f"[{role:5s}] {cfg['name']:24s} | {char_info['triangles']:5d} tris | Wpn: {w_info['triangles']:4d} tris | Ymin={char_info['minY']}")

    manifest_path = ROOT / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"\nDone! Regenerated {len(manifest['characters'])} fierce R6 models -> {manifest_path}")


if __name__ == "__main__":
    main()

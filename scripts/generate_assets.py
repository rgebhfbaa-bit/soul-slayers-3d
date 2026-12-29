#!/usr/bin/env python3
"""
Generates all 17 Enemies, 13 Bosses, and 30 separate Weapons for Soul Slayers 3D
in strictly PBR Matte R6 Modular glTF 2.0 (.glb) format + manifest.json.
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

# Shared Matte PBR Palette (Zero Emission, Zero Neon)
def make_materials(palette: dict) -> dict:
    mats = {}
    defaults = {
        "bone": ("#DDD6C7", 0.78, 0.04),
        "bone_dark": ("#A89F8D", 0.82, 0.05),
        "skin_pale": ("#CFC7BA", 0.86, 0.0),
        "skin_warm": ("#BDA48E", 0.85, 0.0),
        "charcoal": ("#24262B", 0.88, 0.04),
        "obsidian": ("#17181C", 0.62, 0.25),
        "slate": ("#3D424A", 0.76, 0.18),
        "iron": ("#50555E", 0.54, 0.68),
        "steel": ("#8D939C", 0.46, 0.78),
        "silver_matte": ("#B5BAC2", 0.45, 0.75),
        "bronze": ("#8A6D46", 0.56, 0.64),
        "gold_tarnished": ("#B09352", 0.50, 0.70),
        "ivory": ("#E3DDD0", 0.84, 0.02),
        "white_cloth": ("#D4CFC4", 0.90, 0.01),
        "grey_cloth": ("#686A6E", 0.92, 0.01),
        "brown_cloth": ("#594A3B", 0.92, 0.01),
        "navy_cloth": ("#1E2430", 0.90, 0.02),
        "crimson_matte": ("#5C282B", 0.88, 0.03),
        "purple_matte": ("#3A2D45", 0.88, 0.04),
        "olive_cloth": ("#4A4C3E", 0.92, 0.02),
        "rose_ivory": ("#BFA6A3", 0.88, 0.02),
        "blue_grey": ("#5C6E7E", 0.86, 0.08),
        "green_steel": ("#556861", 0.48, 0.65),
        "leather": ("#2D2520", 0.82, 0.06),
        "blonde": ("#BDA46D", 0.82, 0.02),
        "blue_hair": ("#4F6E82", 0.84, 0.02),
        "wood_dark": ("#3B2D22", 0.90, 0.02),
        "hogyoku_matte": ("#566E7F", 0.48, 0.28),
    }
    for k, (hx, rough, met) in defaults.items():
        mats[k] = Material(k, hx, rough, met)
    for k, val in palette.items():
        if isinstance(val, tuple):
            mats[k] = Material(k, val[0], val[1], val[2])
        else:
            mats[k] = Material(k, val, 0.86, 0.06)
    return mats


def build_base_r6(cfg: dict, is_boss: bool = False):
    """Builds a modular R6 character with feet grounded at Y=0 and facing -Z."""
    s = cfg.get("scale", 1.0)
    # Detail multiplier to reliably hit 2500-5000 (enemies) and 6000-12000 (bosses)
    sub = 5 if is_boss else 3
    seg_h = 18 if is_boss else 12
    ring_h = 12 if is_boss else 8
    seg_c = 16 if is_boss else 10

    mats = make_materials(cfg.get("palette", {}))
    body_mat = cfg.get("body_mat", "charcoal")
    cloth_mat = cfg.get("cloth_mat", body_mat)
    trim_mat = cfg.get("trim_mat", "ivory")
    accent_mat = cfg.get("accent_mat", "iron")
    head_mat = cfg.get("head_mat", "skin_warm")
    leg_mat = cfg.get("leg_mat", cloth_mat)
    arm_mat = cfg.get("arm_mat", cloth_mat)
    arm_angle = cfg.get("arm_angle", 0.14)  # Slight A-pose

    Head = R6Node("Head")
    Torso = R6Node("Torso")
    LeftArm = R6Node("LeftArm")
    RightArm = R6Node("RightArm")
    LeftLeg = R6Node("LeftLeg")
    RightLeg = R6Node("RightLeg")

    # Standard R6 proportions (feet at Y=0)
    leg_h = 2.0 * s
    leg_w = 0.95 * s
    torso_h = 2.0 * s
    torso_w = 2.0 * s
    torso_d = 1.0 * s
    arm_h = 1.95 * s
    arm_w = 0.90 * s

    # --- LEGS ---
    for leg_node, sx in [(LeftLeg, -0.52 * s), (RightLeg, 0.52 * s)]:
        leg_node.add_box(leg_mat, (sx, 1.0 * s, 0), (leg_w, leg_h, leg_w), subdiv=sub)
        # Boots / sandals
        leg_node.add_box("obsidian" if "hollow" in cfg.get("style", "") else "leather",
                         (sx, 0.18 * s, -0.05 * s), (leg_w * 1.04, 0.36 * s, leg_w * 1.12), subdiv=2)
        # Knee guard / wrap
        leg_node.add_box(accent_mat, (sx, 1.05 * s, -0.46 * s), (leg_w * 0.78, 0.32 * s, 0.12 * s), subdiv=2)
        if is_boss:
            leg_node.add_box(trim_mat, (sx, 0.52 * s, 0), (leg_w * 1.06, 0.14 * s, leg_w * 1.06), subdiv=2)
            leg_node.add_box(accent_mat, (sx, 1.48 * s, -0.48 * s), (leg_w * 0.85, 0.42 * s, 0.14 * s), subdiv=2)

    # --- TORSO ---
    Torso.add_box(cloth_mat, (0, 3.0 * s, 0), (torso_w, torso_h, torso_d), subdiv=sub + (1 if is_boss else 0))
    # Obi / Waist Belt
    Torso.add_box(cfg.get("belt_mat", trim_mat), (0, 2.22 * s, 0), (torso_w * 1.06, 0.34 * s, torso_d * 1.08), subdiv=sub)
    # Collar / Lapel
    Torso.add_box(trim_mat, (0, 3.92 * s, -0.02 * s), (torso_w * 0.72, 0.24 * s, torso_d * 1.06), subdiv=2)
    # Chest sash / front emblem
    Torso.add_box(trim_mat, (0, 3.25 * s, -0.52 * s), (0.34 * s, 1.05 * s, 0.08 * s), rot=(0, 0, 0.22), subdiv=2)
    Torso.add_box(trim_mat, (0, 3.25 * s, -0.52 * s), (0.34 * s, 1.05 * s, 0.08 * s), rot=(0, 0, -0.22), subdiv=2)

    # --- ARMS (Slight A-Pose) ---
    for arm_node, side in [(LeftArm, -1), (RightArm, 1)]:
        ax = side * (1.52 * s)
        arm_node.add_box(arm_mat, (ax, 3.05 * s, 0), (arm_w, arm_h, arm_w), rot=(0, 0, side * arm_angle), subdiv=sub)
        # Hand / Gauntlet
        hx = side * (1.52 * s + math.sin(arm_angle) * 0.85 * s)
        hy = 2.18 * s
        arm_node.add_box(head_mat if not cfg.get("gloved") else "obsidian",
                         (hx, hy, 0), (arm_w * 0.86, 0.36 * s, arm_w * 0.86), subdiv=2)
        # Forearm bracer
        arm_node.add_box(accent_mat,
                         (side * (1.52 * s + math.sin(arm_angle) * 0.45 * s), 2.58 * s, 0),
                         (arm_w * 1.04, 0.48 * s, arm_w * 1.04), rot=(0, 0, side * arm_angle), subdiv=2)
        # Shoulder pad / pauldron if requested
        if cfg.get("pauldrons"):
            p_mat = cfg.get("pauldron_mat", accent_mat)
            arm_node.add_box(p_mat, (side * 1.56 * s, 3.92 * s, 0), (1.12 * s, 0.42 * s, 1.18 * s),
                             rot=(0, 0, -side * 0.25), subdiv=3 if is_boss else 2)
            if is_boss:
                arm_node.add_box(trim_mat, (side * 1.62 * s, 4.14 * s, 0), (1.02 * s, 0.14 * s, 1.12 * s),
                                 rot=(0, 0, -side * 0.25), subdiv=2)

    # --- HEAD ---
    Head.add_sphere(head_mat, (0, 4.62 * s, 0), (0.62 * s, 0.65 * s, 0.62 * s), segs=seg_h, rings=ring_h)
    # Eyes (strictly matte dark slits - zero emission)
    Head.add_box("obsidian", (-0.20 * s, 4.66 * s, -0.57 * s), (0.16 * s, 0.06 * s, 0.06 * s))
    Head.add_box("obsidian", (0.20 * s, 4.66 * s, -0.57 * s), (0.16 * s, 0.06 * s, 0.06 * s))

    # --- FEATURE MODIFIERS ---
    feats = cfg.get("features", [])

    if "mask_hollow" in feats:
        Head.add_sphere("bone", (0, 4.62 * s, -0.14 * s), (0.58 * s, 0.64 * s, 0.56 * s), segs=seg_h, rings=ring_h)
        Head.add_box("obsidian", (-0.20 * s, 4.66 * s, -0.66 * s), (0.18 * s, 0.10 * s, 0.08 * s))
        Head.add_box("obsidian", (0.20 * s, 4.66 * s, -0.66 * s), (0.18 * s, 0.10 * s, 0.08 * s))
        Head.add_box("bone_dark", (0, 4.30 * s, -0.58 * s), (0.48 * s, 0.18 * s, 0.14 * s), subdiv=2)

    if "mask_long" in feats:
        Head.add_cylinder("bone", (0, 4.58 * s, -0.78 * s), 0.14 * s, 0.42 * s, 0.95 * s, segments=seg_c, rot=(math.pi * 0.46, 0, 0), rings=3)

    if "mask_jaw" in feats:
        Head.add_box("bone", (0.28 * s, 4.38 * s, -0.44 * s), (0.36 * s, 0.24 * s, 0.34 * s), rot=(0, -0.45, 0.15), subdiv=2)

    if "mask_half" in feats:
        Head.add_box("bone", (0, 4.38 * s, -0.52 * s), (0.76 * s, 0.28 * s, 0.28 * s), subdiv=2)

    if "horns_curved" in feats:
        Head.add_curved_horn(cfg.get("horn_mat", "bone"), (-0.38 * s, 5.05 * s, -0.10 * s), 0.85 * s, 0.12 * s, (-0.8, 0.9, -0.1), segs=8, steps=6)
        Head.add_curved_horn(cfg.get("horn_mat", "bone"), (0.38 * s, 5.05 * s, -0.10 * s), 0.85 * s, 0.12 * s, (0.8, 0.9, -0.1), segs=8, steps=6)

    if "antlers" in feats:
        for side in (-1, 1):
            Head.add_curved_horn("bone", (side * 0.32 * s, 5.10 * s, 0), 1.35 * s, 0.10 * s, (side * 0.7, 1.0, 0.05), segs=8, steps=7)
            Head.add_curved_horn("bone_dark", (side * 0.65 * s, 5.55 * s, 0), 0.65 * s, 0.06 * s, (side * 0.9, 0.6, -0.2), segs=6, steps=5)
            Head.add_curved_horn("bone_dark", (side * 0.52 * s, 5.85 * s, 0.1 * s), 0.55 * s, 0.05 * s, (side * 0.3, 1.0, 0.2), segs=6, steps=4)

    if "hair_spiky" in feats:
        hmat = cfg.get("hair_mat", "charcoal")
        for i in range(9 if is_boss else 6):
            ang = -1.2 + (2.4 * i / max(1, (8 if is_boss else 5)))
            Head.add_cone(hmat, (math.sin(ang) * 0.42 * s, 5.18 * s, math.cos(ang) * 0.30 * s),
                          0.20 * s, 0.62 * s, segs=8, rot=(0.45, ang, -ang * 0.4))

    if "hair_topknot" in feats:
        Head.add_cylinder("charcoal", (0, 5.25 * s, 0.08 * s), 0.24 * s, 0.18 * s, 0.42 * s, segments=12, rings=2)
        Head.add_box("crimson_matte", (0, 4.92 * s, 0), (1.30 * s, 0.16 * s, 1.30 * s), subdiv=2)

    if "crown" in feats:
        cmat = cfg.get("crown_mat", "gold_tarnished")
        Head.add_cylinder(cmat, (0, 5.18 * s, 0), 0.56 * s, 0.62 * s, 0.28 * s, segments=16, rings=2)
        for i in range(6):
            a = 2 * math.pi * i / 6
            Head.add_cone(cmat, (math.cos(a) * 0.56 * s, 5.46 * s, math.sin(a) * 0.56 * s), 0.11 * s, 0.38 * s, segs=6)

    if "helmet_cap" in feats:
        Head.add_cylinder(cloth_mat, (0, 5.08 * s, 0), 0.66 * s, 0.60 * s, 0.32 * s, segments=14, rings=2)
        Head.add_box("obsidian", (0, 4.92 * s, -0.52 * s), (1.05 * s, 0.08 * s, 0.42 * s))

    if "eyepatch" in feats:
        Head.add_box("obsidian", (0.24 * s, 4.66 * s, -0.58 * s), (0.30 * s, 0.24 * s, 0.12 * s))
        Head.add_cylinder("leather", (0, 4.70 * s, 0), 0.63 * s, 0.63 * s, 0.08 * s, segments=16, rot=(0.15, 0, 0.22))

    if "ribs" in feats:
        for i in range(4):
            y = (2.68 + i * 0.30) * s
            Torso.add_box("bone", (0, y, -0.54 * s), (1.72 * s, 0.11 * s, 0.16 * s), subdiv=2)
            Torso.add_box("bone_dark", (0, y, 0.54 * s), (1.20 * s, 0.12 * s, 0.18 * s), subdiv=2)

    if "back_spines" in feats:
        for i in range(5):
            y = (2.6 + i * 0.36) * s
            Torso.add_cone("bone", (0, y, 0.72 * s), 0.13 * s, 0.58 * s, segs=7, rot=(1.15, 0, 0))

    if "cloak" in feats:
        cmat = cfg.get("cloak_mat", cloth_mat)
        # Thick sculpted cape on back (+Z)
        Torso.add_box(cmat, (0, 2.55 * s, 0.62 * s), (2.25 * s, 2.95 * s, 0.16 * s), rot=(0.12, 0, 0), subdiv=sub)
        Torso.add_box(trim_mat, (0, 1.12 * s, 0.78 * s), (2.30 * s, 0.22 * s, 0.18 * s), subdiv=2)

    if "haori" in feats:
        Torso.add_box("white_cloth", (0, 2.75 * s, 0.58 * s), (2.20 * s, 2.45 * s, 0.14 * s), rot=(0.08, 0, 0), subdiv=sub)
        for sx in (-0.98 * s, 0.98 * s):
            Torso.add_box("white_cloth", (sx, 2.75 * s, -0.02 * s), (0.34 * s, 2.42 * s, 1.12 * s), subdiv=2)

    if "scarf" in feats:
        smat = cfg.get("scarf_mat", "grey_cloth")
        Torso.add_cylinder(smat, (0, 4.02 * s, 0), 0.78 * s, 0.84 * s, 0.38 * s, segments=16, rings=2)
        Torso.add_box(smat, (0.28 * s, 2.95 * s, 0.66 * s), (0.48 * s, 1.85 * s, 0.14 * s), rot=(0.16, 0, 0.12), subdiv=3)

    if "wings_bat" in feats:
        wmat = cfg.get("wing_mat", "charcoal")
        Torso.add_wing_panel(wmat, (-0.35 * s, 3.65 * s, 0.52 * s), -1, span=1.95 * s, height=1.65 * s, thickness=0.07 * s, folds=6)
        Torso.add_wing_panel(wmat, (0.35 * s, 3.65 * s, 0.52 * s), 1, span=1.95 * s, height=1.65 * s, thickness=0.07 * s, folds=6)

    if "wings_ivory" in feats:
        Torso.add_wing_panel("ivory", (-0.35 * s, 3.70 * s, 0.55 * s), -1, span=1.75 * s, height=1.55 * s, thickness=0.09 * s, folds=6)
        Torso.add_wing_panel("ivory", (0.35 * s, 3.70 * s, 0.55 * s), 1, span=1.75 * s, height=1.55 * s, thickness=0.09 * s, folds=6)

    if "hogyoku" in feats:
        Torso.add_box("obsidian", (0, 3.35 * s, -0.56 * s), (0.48 * s, 0.48 * s, 0.12 * s), rot=(0, 0, 0.785), subdiv=2)
        Torso.add_sphere("hogyoku_matte", (0, 3.35 * s, -0.60 * s), (0.16 * s, 0.16 * s, 0.16 * s), segs=12, rings=8)

    if "cross_emblem" in feats:
        Torso.add_box("gold_tarnished", (0, 3.35 * s, -0.56 * s), (0.14 * s, 0.85 * s, 0.08 * s))
        Torso.add_box("gold_tarnished", (0, 3.45 * s, -0.56 * s), (0.62 * s, 0.14 * s, 0.08 * s))

    nodes = [Head, Torso, LeftArm, RightArm, LeftLeg, RightLeg]
    return nodes, mats


def build_weapon(wtype: str, mats: dict, is_boss: bool = False) -> R6Node:
    """Creates a standalone weapon mesh (≤800 tris enemy, ≤1500 tris boss)."""
    W = R6Node("Weapon")
    blade_mat = "steel" if not is_boss else "silver_matte"
    guard_mat = "gold_tarnished" if is_boss else "iron"

    if wtype == "katana":
        W.add_cylinder("leather", (0, 0.45, 0), 0.06, 0.06, 0.90, segments=10, rings=2)
        W.add_cylinder(guard_mat, (0, 0.92, 0), 0.22, 0.22, 0.06, segments=12)
        W.add_box(blade_mat, (0, 2.55, 0), (0.05, 3.25, 0.14), subdiv=3 if is_boss else 2)
        W.add_cone(blade_mat, (0, 4.30, 0), 0.09, 0.30, segs=6)

    elif wtype == "odachi":
        W.add_cylinder("leather", (0, 0.65, 0), 0.065, 0.065, 1.30, segments=10, rings=2)
        W.add_cylinder(guard_mat, (0, 1.32, 0), 0.26, 0.26, 0.07, segments=12)
        W.add_box("slate", (0, 3.55, 0), (0.06, 4.45, 0.18), subdiv=4 if is_boss else 2)
        W.add_cone("slate", (0, 5.95, 0), 0.12, 0.38, segs=6)

    elif wtype == "greatsword":
        W.add_cylinder("leather", (0, 0.60, 0), 0.08, 0.08, 1.20, segments=10, rings=2)
        W.add_box(guard_mat, (0, 1.24, 0), (1.15, 0.18, 0.24), subdiv=2)
        W.add_box("obsidian", (0, 3.25, 0), (0.52, 3.90, 0.12), subdiv=4 if is_boss else 2)
        W.add_box("bronze", (0, 3.00, 0), (0.14, 3.10, 0.16), subdiv=2)
        W.add_cone("obsidian", (0, 5.48, 0), 0.26, 0.60, segs=6)

    elif wtype == "bone_blade":
        W.add_cylinder("bone_dark", (0, 0.45, 0), 0.08, 0.08, 0.90, segments=8)
        W.add_box("bone", (0, 2.25, 0), (0.10, 2.85, 0.34), subdiv=3)
        for i in range(4):
            W.add_cone("bone", (0, 1.35 + i * 0.55, -0.22), 0.08, 0.28, segs=6, rot=(-1.2, 0, 0))

    elif wtype == "bone_cleaver":
        W.add_cylinder("wood_dark", (0, 0.60, 0), 0.10, 0.10, 1.20, segments=10)
        W.add_box("bone", (0, 2.45, -0.10), (0.14, 2.75, 0.85), subdiv=4)
        W.add_box("bone_dark", (0, 2.45, 0.28), (0.18, 2.80, 0.18), subdiv=2)

    elif wtype == "twin_axes":
        for ox in (-0.55, 0.55):
            W.add_cylinder("wood_dark", (ox, 1.75, 0), 0.09, 0.08, 3.50, segments=10, rings=2)
            W.add_box("iron", (ox, 2.85, -0.45), (0.12, 1.35, 0.95), subdiv=3)
            W.add_box("bronze", (ox, 2.85, 0), (0.26, 0.45, 0.32), subdiv=2)

    elif wtype == "spear":
        W.add_cylinder("green_steel", (0, 2.15, 0), 0.055, 0.055, 4.30, segments=10, rings=3)
        W.add_cone("green_steel", (0, 4.72, 0), 0.16, 0.92, segs=8)

    elif wtype == "skull_staff":
        W.add_cylinder("wood_dark", (0, 1.85, 0), 0.075, 0.065, 3.70, segments=10, rings=3)
        W.add_sphere("bone", (0, 3.85, 0), (0.28, 0.32, 0.28), segs=12, rings=8)
        W.add_curved_horn("bone_dark", (-0.18, 4.05, 0), 0.45, 0.06, (-0.7, 0.9, 0), segs=6, steps=4)
        W.add_curved_horn("bone_dark", (0.18, 4.05, 0), 0.45, 0.06, (0.7, 0.9, 0), segs=6, steps=4)

    else:  # clawed_gauntlet / default blade
        W.add_cylinder("iron", (0, 0.40, 0), 0.07, 0.07, 0.80, segments=8)
        W.add_box("slate", (0, 1.85, 0), (0.08, 2.25, 0.18), subdiv=2)

    return W


# ============================================================
# COMPLETE ROSTER: 17 ENEMIES + 13 BOSSES
# ============================================================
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
        "project": "Soul Slayers 3D Asset Pack",
        "style": "Realistic Matte Anime/Samurai (Roblox R6 Modular)",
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
    print(f"\nDone! Generated {len(manifest['characters'])} characters + weapons -> {manifest_path}")


if __name__ == "__main__":
    main()

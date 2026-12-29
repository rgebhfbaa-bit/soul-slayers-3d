# Soul Slayers 3D — Technical Report (v3 Production Edition)

- **Rig:** Roblox R6 Modular (`Head, Torso, LeftArm, RightArm, LeftLeg, RightLeg`)
- **Orientation:** `+Y Up`, `Facing -Z`, `Feet at Y = 0`
- **PBR:** Stylized Matte Base with embedded `BaseColor` + `Normal` PNG maps (`emissiveFactor = [0,0,0]`)
- **LODs:** `LOD0`, `LOD1`, `LOD2` generated for all 30 characters and 30 weapons

| Name | Type | Faction | LOD0 Tris | LOD1 Tris | LOD2 Tris | Wpn LOD0 Tris | Materials | Textures | MinY | RightGrip Attachment |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Basic Hollov | Enemy | HOLLOV | 7436 | 2740 | 2412 | 738 | 5 | 8 | 0.0 | `[1.68, 2.12, -0.08]` |
| Shrieker Hollov | Enemy | HOLLOV | 7620 | 2876 | 2548 | 738 | 6 | 10 | 0.0 | `[1.68, 2.12, -0.08]` |
| Rucongai Bandit | Enemy | SHINIGAMY | 7588 | 2796 | 2372 | 952 | 7 | 12 | 0.0 | `[1.68, 2.12, -0.08]` |
| Corrupt Soul Reapar | Enemy | SHINIGAMY | 7861 | 2925 | 2501 | 952 | 7 | 12 | 0.0 | `[1.68, 2.12, -0.08]` |
| Seated Officer | Enemy | SHINIGAMY | 7615 | 2823 | 2399 | 952 | 7 | 12 | 0.0 | `[1.68, 2.12, -0.08]` |
| Lieutenant Squad | Enemy | SHINIGAMY | 8143 | 3207 | 2783 | 952 | 8 | 14 | 0.0 | `[1.68, 2.12, -0.08]` |
| Gillian Menoz Grande | Enemy | HOLLOV | 7896 | 2900 | 2572 | 738 | 5 | 8 | 0.0 | `[2.05, 2.59, -0.1]` |
| Adjuchaz Beast | Enemy | HOLLOV | 7853 | 3157 | 2829 | 784 | 6 | 10 | 0.0 | `[1.88, 2.37, -0.09]` |
| Numeron Arrankar | Enemy | ARRANKAR | 7663 | 2871 | 2447 | 952 | 6 | 10 | 0.0 | `[1.68, 2.12, -0.08]` |
| Privaron Espata | Enemy | ARRANKAR | 7987 | 3051 | 2627 | 952 | 7 | 12 | 0.0 | `[1.68, 2.12, -0.08]` |
| Frakcion Elite | Enemy | ARRANKAR | 7960 | 3024 | 2600 | 952 | 8 | 14 | 0.0 | `[1.68, 2.12, -0.08]` |
| Top Espata Guard | Enemy | ARRANKAR | 8104 | 2916 | 2492 | 952 | 7 | 12 | 0.0 | `[1.68, 2.12, -0.08]` |
| Soldot Trooper | Enemy | KUINCY | 7444 | 2688 | 2360 | 952 | 7 | 10 | 0.0 | `[1.68, 2.12, -0.08]` |
| Sternrytter Elite | Enemy | KUINCY | 7696 | 2796 | 2468 | 952 | 6 | 8 | 0.0 | `[1.68, 2.12, -0.08]` |
| Divine Guard | Enemy | DIVINE | 7768 | 2868 | 2540 | 648 | 6 | 10 | 0.0 | `[1.68, 2.12, -0.08]` |
| Zero Squod Trial | Enemy | DIVINE | 7648 | 3000 | 2672 | 952 | 8 | 14 | 0.0 | `[1.68, 2.12, -0.08]` |
| Dangay Sentinel | Enemy | DIVINE | 8008 | 3360 | 3032 | 992 | 9 | 16 | 0.0 | `[1.85, 2.33, -0.09]` |
| Fyshbone D | Boss | HOLLOV | 13449 | 4673 | 3021 | 1074 | 6 | 10 | 0.0 | `[1.98, 2.5, -0.09]` |
| Grand Fysher | Boss | HOLLOV | 14073 | 4817 | 3105 | 1360 | 7 | 12 | 0.0 | `[2.08, 2.63, -0.1]` |
| Jidanbo Ikkansaka | Boss | SHINIGAMY | 14312 | 4352 | 2576 | 1216 | 9 | 16 | 0.0 | `[2.27, 2.86, -0.11]` |
| Whispering Ravager | Boss | SHINIGAMY | 14472 | 4512 | 2736 | 1528 | 9 | 16 | 0.0 | `[1.95, 2.46, -0.09]` |
| Kenpachi Zaraky | Boss | SHINIGAMY | 14877 | 4917 | 3141 | 1528 | 9 | 16 | 0.0 | `[2.05, 2.59, -0.1]` |
| Byakuya Kuchiky | Boss | SHINIGAMY | 14797 | 4837 | 3061 | 1528 | 11 | 20 | 0.0 | `[1.93, 2.44, -0.09]` |
| Rudbornn Cheluta | Boss | ARRANKAR | 15184 | 4840 | 3064 | 672 | 8 | 14 | 0.0 | `[2.02, 2.54, -0.1]` |
| Grimmjov Jaegerjaquez | Boss | ARRANKAR | 14561 | 4601 | 2825 | 1528 | 9 | 14 | 0.0 | `[1.95, 2.46, -0.09]` |
| Ulquiorra Cifar | Boss | ARRANKAR | 14480 | 4520 | 2744 | 984 | 8 | 14 | 0.0 | `[1.95, 2.46, -0.09]` |
| Sosuke Aizan Hogyoku | Boss | SHINIGAMY | 14504 | 4544 | 2768 | 1528 | 9 | 16 | 0.0 | `[2.02, 2.54, -0.1]` |
| Jugram Haschvalth | Boss | KUINCY | 13625 | 4433 | 2753 | 1712 | 8 | 10 | 0.0 | `[1.98, 2.5, -0.09]` |
| Yhvach Soul King | Boss | KUINCY | 13598 | 4406 | 2726 | 1712 | 7 | 10 | 0.0 | `[2.12, 2.67, -0.1]` |
| Rift Sovereign | Boss | KUINCY | 14039 | 4847 | 3167 | 1712 | 9 | 14 | 0.0 | `[2.18, 2.76, -0.1]` |

## QA Validation Summary
- **PASS (30/30 characters):** 6 R6 Modular parts, `+Y Up`, `Facing -Z`, `Feet Y=0.0`, `emissive=0`, valid `LOD0 > LOD1 > LOD2`.

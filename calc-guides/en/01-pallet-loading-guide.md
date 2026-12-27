---
title: "Pallet Loading Guide: How Many Boxes Fit on a 48x40 or EUR Pallet"
short: "How many boxes fit on a pallet"
description: "How to calculate boxes per layer, layers per pallet and pallets needed, with worked numbers for 48x40 in, 1200x1000, 1100x1100 and EUR/EPAL pallets."
keywords: ["pallet loading calculator", "boxes per pallet", "48x40 pallet", "1200x1000 pallet", "EPAL pallet", "pallet stacking pattern", "pinwheel pattern", "mixed pallet"]
calc_tabs: ["pallet", "container"]
base_date: 2026-12-20
updated: 2026-12-26
---

# How many boxes fit on a pallet

> The same boxes can fill five pallets or eight, depending on the pallet and the pattern. The answer comes from three things: **boxes per layer, number of layers and pallet size**.

## What decides the pallet count

1. **Outside box size** L×W×H. Use the packed outer size, not the inner size.
2. **Pallet size**: 1219×1016 mm (48×40 in, North America), 1200×1000 mm, 1100×1100 mm (T11, common in Korea and Japan) or 1200×800 mm (EUR/EPAL).
3. **Maximum load height**, including the pallet itself, for example 160 cm.
4. **Pallet weight and load rating**, which change with material and with rental or one-way use.

The calculation runs in this order.

```
Boxes per layer  = best box pattern for the pallet footprint
Layers           = floor((max load height − pallet height) ÷ box height)
Boxes per pallet = boxes per layer × layers
Pallets needed   = ceil(total boxes ÷ boxes per pallet)
Total height     = pallet height + (box height × layers)
```

## Pallet sizes compared (box 40×30×25 cm, 12 kg, 120 boxes)

Plastic rental pallets, maximum load height 160 cm.

| Pallet (mm) | Boxes per layer | Area used | Layers | Boxes per pallet | Pallets needed | Total height | Total weight incl. pallets |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1100×1100×150 (T11) | 8 | 79% | 5 | 40 | 3 | 140 cm | 1,499 kg |
| 1200×1000×150 | 10 | 100% | 5 | 50 | 3 (last one holds 20) | 140 cm | 1,500 kg |
| 1219×1016×150 (48×40 in) | 10 | 97% | 5 | 50 | 3 (last one holds 20) | 140 cm | 1,511 kg |
| 1200×800×144 (EUR/EPAL) | 8 | 100% | 5 | 40 | 3 | 139.4 cm | 1,484 kg |

- On the 1100×1100 pallet, two straight columns plus one rotated column give 8 boxes per layer (79%). Straight rows alone give only 6 (60%).
- The gap grows with bigger boxes. For 120 boxes of 50×40×30 cm, the 1100×1100 pallet holds 4 per layer (66%) and needs 8 pallets. The 1200×1000 pallet holds 6 per layer (100%) and needs 5.

## Loading patterns

- **Straight or 90° rotated rows**: every layer faces the same way. Simple, but it often wastes floor area.
- **Pinwheel**: the boxes at the four corners turn 90° each, which shrinks the hole in the middle.
- **Brick (interlocked) pattern**: odd and even layers are mirrored so the joints do not line up. This helps keep the load from falling apart.
- **Mixed sizes by layer**: put the larger, heavier size at the bottom and place a cardboard sheet between sizes to spread the weight.

## Common mistakes

- **Using the inner box size.** Even 5 mm can change the number of boxes per layer.
- **Forgetting the pallet height.** A 160 cm limit already includes about 15 cm of pallet.
- **Ignoring the load rating.** The calculator warns above 800 kg for one-way plastic, 1,000 kg for rental plastic and one-way wood, and 1,500 kg for rental wood. These are planning values, so check the rating of your own pallet.
- **Planning double stacking by height only.** Two 140 cm pallets need 280 cm, which does not fit a 40 ft high cube (269.8 cm inside). The bottom pallet must also carry the weight of the top one.
- **Double stacking a loose pattern.** If less than 80% of the area is used, or a gap is 5 cm or wider, the lower boxes can be crushed. Add pads or corner boards.

## Try it in the calculator

- **1. Pallet tab**: enter box size, weight and quantity to see patterns, layers, pallets needed, height, CBM and weight in 2D and 3D. Turn on sizes 2 and 3 for mixed pallets. Switch between in·lb and cm·kg at the top.
- **2. Container tab**: the pallet result carries over and shows pallets per container and containers needed.

## FAQ

**Q. Is a 1200×1000 pallet better than 1100×1100?**
It depends on the box. A 40×30 cm box fills 1200×1000 completely, while the 1100×1100 pallet reaches 79%. If the buyer asks for 48×40 in pallets, the size is already decided.

**Q. How much does an empty pallet weigh?**
The calculator starts from typical values such as 19.5 kg for a 1100×1100 rental plastic pallet, 20.0 kg for 1200×1000 and 23.8 kg for 48×40 in. Change the value if your pallet is different.

**Q. What maximum height should I use?**
Use the lowest limit on the route: container door, truck or warehouse rack. Inside height is 269.8 cm for a 40 ft high cube dry container.

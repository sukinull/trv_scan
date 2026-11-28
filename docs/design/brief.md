# Mechanical design brief — trv_scan rig v2 (plain language; "unknown" is an acceptable answer)

1. **What is it, who uses it?** Handheld scanner, also mountable on a small robot. One operator
   walking 30–90 min; right hand.
2. **What must it hold?**
   - Livox Mid-360S: 65 × 65 × 60 mm, 265 g, four M3 holes (5 mm deep) + locating hole in the base,
     needs a ≥ 3 mm metal plate, ≥ 10 mm air gap around it, no load on its top.
   - Insta360 X4: 46 × 26.3 × 123.6 mm (37.6 over the lenses), 203 g, 1/4"-20 thread in the base.
     Comes off daily without tools. (Camera model may change later.)
   - Raspberry Pi 5 + Active Cooler + Waveshare PCIe-to-M.2 Board (D) + NVMe SSD. Stack height unknown.
   - SmallRig VB99 SE battery: 112 × 72 × 53.8 mm, 595 g, D-Tap, on a mini V-lock plate.
   - Optional GNSS antenna later.
3. **How is it held / mounted?** One hand on an angled grip; stands on its battery foot; bolts to a
   robot through a pad at the foot.
4. **What must not be blocked?** LiDAR −7°…+52° all round except one rear wedge ≤ 25°; the camera's
   view upward (ceilings, vaults) and sideways; the Pi cooler's air path.
5. **What comes off, how often, with what tool?** Camera: daily, no tools. Battery: daily, no tools.
   Pi/SSD: monthly, one hex key. LiDAR: rarely, hex key.
6. **Environment.** Outdoors and indoors, sun up to ≈ 35 °C, no sealing needed yet, occasional
   knocks and a 1 m drop onto grass or concrete.
7. **Printer / materials.** Bambu Lab A1 (256 mm cube): PETG, PETG-CF, TPU. Can buy heat-set
   inserts, M2.5/M3 screws, dowel pins, a 3 mm aluminium plate, tubes/rods, camera-rig hardware.
8. **Adjustability for the test phase.** Head tilt 0 / 15 / 20 / 25°; camera height ± 30 mm; head
   reversible; LiDAR also mountable inverted below the grip (preset F of feature 001).
9. **Measuring ability.** Calipers only. Design must not need precise measurements from the owner.
10. **Look and feel.** Matte, monolithic product, not a bracket assembly. Grip angled back ≈ 18°,
    oval section, soft-touch zone recessed for a 2 mm pad, ring-shaped record button under the
    index finger. Compact body above the grip (compute bay) closed by a rear service cover with a
    tight parting line. LiDAR in a round collar that wraps only its base below the window band and
    reads as one piece with the body. Camera upright on a slim rear spine rising behind and over
    the LiDAR. Battery clipped under the grip as a weighted foot. Seams follow form changes and
    never cut through grip surfaces; 1–2 mm rounds on external edges; no screw heads on the grip side.
11. **Done means.** All gates pass; cosmetic faces print without supports; assembles with the
    listed hardware; survives a 1 m drop and a 2 h walk; camera re-seats without recalibration.

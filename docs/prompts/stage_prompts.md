# Stage prompts (paste into the agent; one stage per session is fine)

**S1–S2 — requirements and layouts**
```
Read AGENTS.md, docs/design/DESIGN_RULES.md, docs/design/engineering_requirements.md and
docs/design/brief.md. Do S1, then S2. Produce 3 layouts as massing models with FOV cones:
(A) LiDAR top-front on a metal datum plate, camera on a rear rod-pair spine above the LiDAR axis,
battery foot; (B) same with the head tilted 20° forward; (C) your own proposal.
For each: decision-sheet PNG (iso + side + FOV overlay), table with LiDAR blockage %, camera
occlusion, mass, COM offset, first-mode estimate. Recommend one. Stop and wait for me.
```

**S3–S4 — parts and joints**
```
Using layout <X>, do S3 and S4. Output a parts table (material, print orientation, supports), split-line
images, and an interface table (locating / fastening / how tolerance is absorbed / tool / order).
Mark which parts are bought metal. Show an exploded render. Stop and wait.
```

**S5 — detail one part**
```
Do S5 for <part>. Implement every relevant item of the feature checklist or waive it with a reason.
After each feature: rebuild, render, section-cut, run tests. Finish with a feature list linked to image
files.
```

**S6 — review**
```
Run all gates, then run the mech-reviewer sub-agent on the current build. Fix every CRITICAL and
MAJOR finding, re-run, and show me the before/after decision sheet.
```

**S7 — print pack**
```
Do S7. First generate go/no-go coupons for every press, slide, snap and insert fit. Then export
per-part 3MF/STEP oriented for the Bambu A1, slicer notes (walls, infill, modifiers near inserts),
hardware BOM with quantities, and a 10-step illustrated assembly guide.
```

**Giving visual targets**: attach the reference image plus the "Look and feel" paragraph of the
brief; mark up the image (circle what you want, cross out what you do not); say which features are
must / nice / ignore. Describe global shape first, then local, then fine detail.

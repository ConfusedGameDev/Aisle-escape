# Character asset specification

Original urban cartoon art direction: chunky silhouettes, saturated purple uniforms, lime accents, oversized shoes and expressive faces. No borrowed franchise characters or logos.

| Character | Asset | Silhouette |
|---|---|---|
| Mika | mika.glb | Compact athletic, orange hair, cap |
| Bruno | bruno.glb | Broad muscular torso, heavy shoes |
| Yuki | yuki.glb | Slim, mint hair, beanie, round glasses |

## Runtime contract
- glTF 2.0 binary, Y up, +Z forward, feet at origin, approximately 2 game units tall.
- Named animations: Idle, Run, CarryIdle, CarryRun, Guide.
- Named attachment node CargoSocket at chest height, facing forward.
- Keep collision and gameplay independent of visual geometry.
- Target 8k triangles per clerk, one 1024px texture atlas, maximum two materials. Test on mobile before increasing budgets.
- Preserve procedural fallback if asset loading fails.

## Acceptance
Check silhouettes from gameplay camera, cargo visibility at full capacity, animation transitions, no foot sliding, mobile frame rate and all existing gameplay interactions.

## Blender workflow

Editable Blender 5.2 files and preview renders live in `art/`. Each clerk uses twelve articulated meshes, a single material and vertex colors. In Blender, use Material Preview or Solid shading with Vertex colors. Idle is active by default. To preview another clip, mute Idle and unmute the corresponding tracks across all twelve parts in the NLA Editor.

From the repository root, regenerate all sources, previews and exports with the commands below. Save any hand edits separately first since regeneration overwrites the Blender files.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 --python tools/blender_characters.py
node tools/validate-characters.mjs
```

The game loads the checked-in Blender GLBs. Both `npm run assets:characters` and `npm run build` validate these files without regenerating them. The legacy generator in `tools/generate-characters.mjs` is only for placeholders and overwrites the GLBs if invoked directly.

## Reviewing the character shader

The game applies `clerkMaterial` in `index.html` to vertex-colored clerks, shoppers and market fixtures. On WebGL 2, `inkRenderer` draws outlines using scene depth. The HUD and aisle signs are composited separately. The Blender previews use Workbench lighting. To inspect the runtime colors, run the browser tests with `CLERK_PREVIEW=1` and Playwright Chromium installed. The Blender market test writes front and rear views to `art/lineup-toon-v8.png` and `art/lineup-toon-back-v8.png` using the exported GLBs, each clerk's Idle pose and the game shader. These views use a close-up orthographic camera.

Run `node tools/check-stride.mjs` after exporting. It checks both ankle paths at 120 points per cycle and checks that every animation starts at zero. Run and CarryRun cover 2.16 game units per loop. Keep this distance in sync with `cycleDistance` in the renderer. The game combines the Guide arm and head tracks with the lower body of Run while escorting a customer.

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

Status: specification only; GLB models and animation clips are not yet produced.

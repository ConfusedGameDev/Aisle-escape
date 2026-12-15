# Aisle Escape — shared development roadmap and handoff

Updated 2026-12-15. Read this file before changing the game from any PC, mobile, or coding-agent session. Update the handoff at each meaningful milestone.

## Product goal
A visually distinctive, polished supermarket stealth/stockroom game. The original concept art is the visual target; prioritize recognizable characters, expressive animation, cel-shaded/inked environments, colorful graffiti-inspired presentation, readable gameplay and memorable music. Judge progress against actual gameplay screenshots and playtests, not commit count.

## Source of truth and synchronization
- The currently deployed production game and its exact Git commit are the authoritative baseline, as explicitly directed by the owner. Production URL: https://aisle-escape.vercel.app.
- Before editing, check the production deployment SHA, main HEAD, current feature branch and ahead/behind counts. Fetch/pull latest changes on the PC; never assume another chat's context or local uncommitted files are available.
- Preserve PC-developed Blender models, assets, animations, camera, ink renderer, audio and gameplay systems. Do not replace them with older procedural placeholders.
- Develop on a short-lived branch from the latest main; reconcile any new main changes before review. Avoid concurrent edits to the same files. Do not force-push or blindly merge stale branches.
- Record the exact commit, preview URL, tests performed, unverified items and next task in this handoff. Merge to main only after relevant tests and owner-approved release scope; verify production deployment after merge.

## Priorities, in order
1. **Consolidation / current gate:** Review the production-polish changes against the current PC baseline and run an interactive regression on desktop and phone. Do not pile on unrelated optimizations. Integrate the tested changes without replacing PC work.
2. **Visual target:** Add the original two concept-art PNGs under docs/concept-art/ (Neon Supermarket Shift; Gameplay and UI Showcase). They have not yet been confirmed in the repository. Capture matching views of the actual game: character selection, aisle gameplay and delivery/feedback. Compare composition, silhouette, scale, colors, lighting, materials and UI. Identify the top three visible gaps and fix one at a time.
3. **Characters:** Preserve the Blender character pipeline; improve silhouette, facial personality, animation transitions, poses and presentation. Use the PC for model/rig/animation authoring where required.
4. **Environment and UI:** Improve art-directed fixtures, packaging, signage, lighting, visual storytelling and graffiti-styled HUD while protecting navigation and readability. Prefer authored assets over arbitrary procedural decorations.
5. **Music and sound:** Audition the existing Night Shift FM soundtrack before modifying it. Improve the mix, loops and action feedback based on actual listening; no claims of audio quality without playback.
6. **Game feel:** Playtest shift loop, customer stealth, delivery satisfaction, difficulty and progression. Optimize only measured bottlenecks or demonstrated defects.

## Release checklist
- Desktop and mobile: load game, select a clerk, start a shift, move and use controls, pick up/deliver stock, encounter customer detection/interruption, recover dropped stock, finish and restart a shift.
- Verify models/textures, camera, ink/occlusion, HUD, minimap, notifications and console errors.
- Listen to music and SFX; check mute and resume behavior. Measure frame rate if claiming performance improvement.
- A READY deployment, HTTP 200, static syntax checks and route equivalence tests are useful but are not interactive regression or visual/audio approval.
- No unrelated new feature work until the current consolidation gate is resolved. Keep production unchanged by runtime edits until the gate passes.

## Current handoff (2026-12-15)
- PC production baseline: b4e654d573fd01374f6510a10d82150bdeebbe3a (main before this documentation commit); matching shelf counts, delivery stamps, streaks, beat-synced meters; previous commits delivered animated Blender clerks, market assets, ink rendering, selection scene and Night Shift FM.
- Mobile candidate: feature/production-polish at dfc01830081105e40c49113b828a99bc3feba3a6; ten runtime commits based on the PC baseline. GitHub comparison confirmed 10 ahead, 0 behind before this documentation commit; only index.html changed. Preview: https://aisle-escape-idakykx15-jorgeconfusedgamedev-5282s-projects.vercel.app.
- Candidate changes: shared texture/material resources, adaptive resolution, cel-shading stability, SFX cleanup, HUD and minimap caching, notification and detection feedback, cached navigation adjacency and inactive particle/marker update avoidance.
- Prior checks reported: deployment READY, HTTP 200, JS syntax checks and 500 equivalent pathfinding route comparisons. Interactive regression, screenshots, audio playback and device FPS still unverified.
- Older feature/character-overhaul diverged from main (9 ahead, 4 behind before this documentation commit). PR #2 is not the integration path; do not merge it as-is. Recover only demonstrably missing changes if needed.
- Next concrete task: interactive regression of the mobile candidate, compare to production, then integrate only if checks pass. Then art comparison and the highest-impact visible gap.

## Local art pass (2026-12-15)
- Production, GitHub main and local main matched db7371fe194ea0eb14d3bbfcddc88c838ad85917 (PR #3 merged). Branch art/product-labels has uncommitted packaging changes. No deployment or preview URL.
- Regenerated market.blend and market.glb with Blender 5.3. Reviewed local art/products.png. Build and character checks passed. All 23 original mesh names and vertex colors present. Tallest product 0.536 fits 0.57 shelf clearance.
- Next check product readability at gameplay scale on desktop and phone with the ink shader. Interactive regression and audio remain unverified here.

## Bakery and in-game review
- Published packaging to art/product-labels at fb165e36775e4488c70fffd48ea17026f615117d. Local follow-up elongates the bakery loaves and adds angled cuts. No production changes.
- Local build passed. Edge screenshots at 1200x720 and emulated 390x844 confirmed the opening bakery view. Also checked Dairy, Drinks, Snacks and Household with temporary test-only spawn positions at 780x560. The camera favors caps and silhouettes. Local captures in art/game*.png and art/aisle*.png are ignored by Git.
- Next review the repeated FRESH endcap copy across departments. Full shift, physical phone and audio still unverified.

## Owner release preference (2026-12-15)
For completed changes, merge into main after relevant checks, monitor the production deployment for the merged commit, verify the live game, and notify the owner with the test URL when ready. The owner has authorized this workflow for future updates.

## Shopper pass from 03cc007ece8da4d548c46a03541d25a1d258b95b
- Updated all three Blender outfits. Shoppers 0, 4 and 5 push stocked carts. Basket clearance is visual and can change the rendered heading near shelves. AI, detection, and collision rules remain unchanged.
- Local build and all seven Edge tests passed, including grip, grounded wheels and bakery clearance. Reviewed staged in-engine lineup in art/crew.png. No physical phone test. Next check crowded turns and cart overlap in normal play.

## Browsing pass from ec20f7def41d5a697dec74717bcc7ad2ef0518bb
- Added two Blender shoppers, varied proportions, and short shelf inspections for walkers. Held products are visual copies. No stock changes. Alerts interrupt browsing.
- Build and all seven local Edge tests passed including outfit loading, item matching, interruption, cooldown and cart exclusion. Staged in-engine preview in art/browsing.png. Physical phone and full-shift balance remain unverified.

## Shopper reactions from 1f5089ee61819c3d13199af70404261fd0331d82
- Separate Blender heads with Notice and Blink shape keys, gaze, distance-based stride, raised hands for walkers and a larger alert badge. Detection rules unchanged.
- Build and all seven Edge tests passed. Added eight-shopper checks for reactions, reset, planted stance and cart grip. Staged preview in art/reactions.png. Physical device performance and full-shift testing remain open.

## Storefront from d5f2a538ef83c4d49e70be545434874045dfbaa7
- Six illustrated aisle posters and five decorative checkout lanes along the south rail. No checkout gameplay or navigation changes.
- Build and all seven Edge tests passed including checkout bounds and poster counts. Reviewed desktop and emulated phone at the south rail. No physical phone test.

## Checkout activity from ac448ddc37a4489a264e5a23815e0d60dd0522a2
- Lanes 02 and 04 have animated cashiers and scanner lighting. Pairs of walkers queue at alternating lanes, advance, and leave on alert. Cart users continue shopping.
- Build and all eight Edge tests passed, including queue advancement and restart. Staged checkout views in art/till1000.png and art/till390.png. Physical device testing and full-shift balance remain open.

## Customer style from local 57d18596ea6014ad723371f686409b7734c017af
- Rebuilt all five customer models using shared clerk face profiles and eye ribbons in tools/parts.py. Updated customer and cashier pivots, sneakers, jackets and cart reach. Playable character binaries untouched.
- Verified all three rebuilt clerk mesh position buffers against shipped exports in an isolated Blender build. Local build and all eight Edge tests passed. Staged in-engine lineup beside Mika in art/style.png. GitHub connector last reported revoked authorization. Check remote main before publishing both local commits.

## Customer stride from local ad27d36
- Split leg meshes into thighs, shins and shoes with independent knee and ankle rotations. Added rear garment, hair and accessory detail for the overhead view.
- Build and all eight Edge tests passed. Added world-space shoe placement checks across both stance phases for eight shoppers. Staged rear view in art/backAfter.png. Physical phone performance remains unverified.

## Timed service release (2026-12-15)
- Gameplay commit c0a6596353164731c3061fdcb87d9c1066caca19 builds on deployed d60f159. Staffed lanes 2 and 4 issue timed calls alongside shopper queues. Shift stars require 1500, 3200 and 5000 points.
- Local packaged preview at https://aisle.test/ via Playwright interception. Production target https://aisle-escape.vercel.app/ per owner approval.
- Build and all 12 Chrome tests passed including desktop and touch emulation, simultaneous tickets, expiry, dropped-item recovery, queue behavior and rating cutoffs. Checked screenshots and moved the till sign clear of the clerk.
- Next test full shifts on a physical phone and tune scoring from completion times. Audio quality and phone performance remain unverified.

## Recovery guidance
- Gameplay commit b6dd86a069b11e68ca293fa6221ff8bc2e0cd8ac on baseline 669a1e0. Tested packaged https://aisle.test/ through Playwright interception. All 13 Chrome tests passed including recovery on desktop and touch emulation. Checked mobile recovery and simultaneous ticket screenshots.
- Production target https://aisle-escape.vercel.app/. Next check bearings during full shifts on a physical phone. Arrows show direct bearings and do not route around shelves.

## Solid shoppers and checkout requests
- Gameplay commit 00865455420d277adf3c24ca89ff352e081d7cf1 on baseline 934323c. Calls lock a real shopper at a staffed counter. The delivery ring sits beside the queue.
- All 14 local Chrome tests passed using packaged https://aisle.test/ interception, including collision, real queue arrival, delivery and expiry. Checked desktop and emulated phone screenshots. Production target https://aisle-escape.vercel.app/. Next playtest crowded aisles on a physical phone. Shopper-to-shopper crowd avoidance remains separate work.

## Crowd escape and clerk faces
- Commit 073ad5b16c1b0e563b9fc1dcf831dbcfb42c0092 on 8374d9eceeca0a3f1af56e75439576633e62568e. Shoppers yield when movement stalls in a crowd. Waiting order customers stay put. Rebuilt three Blender models and portraits with smaller eyes, irises and frames.
- Packaged preview https://aisle.test/ via Playwright. Reproduced the original deadlock and a shelf pinch, then passed both tests and the full 16-test Chrome suite. Build and stride checks passed. Reviewed in-engine lineup and desktop and emulated phone selection. Production target https://aisle-escape.vercel.app/. Next check busy cart traffic on physical phone. Audio quality and device performance unverified.

## Checkout clearance and blinks (2026-12-16)
- Commit 721f6813732ddea2e7dfad424f9e23127cb07d2c on 8cfd3388331b77e9ee378c02abb7ddddf91b46a3. Reviewed all three Blender blinks in the renderer. Reproduced a cart cutting through a waiting customer, then verified the cart yields away and the player clears the queue.
- Packaged preview https://aisle.test/ via Playwright. Build, stride checks and 17 Chrome tests passed including emulated mobile. Production target https://aisle-escape.vercel.app/. Next check dense cart traffic away from checkout on physical hardware. General NPC path separation, device performance and audio remain unverified.

## Clerk face proportions (2026-12-16)
- Commit d0448e2bab4a3e9807e653537b1372d41fee449b built on 875444cd4162f6c68a54bdb861b1c45689ffbf3f. Rebuilt the three clerk heads and portraits. Customer models and gameplay unchanged. Local comparison in art/face-comparison.png.
- Packaged preview https://aisle.test/ via Playwright. Build and stride checks passed, as did all 17 Chrome tests. Reviewed neutral portraits, lineup and desktop and emulated phone selection. Target https://aisle-escape.vercel.app/. Physical phone and owner visual approval pending. Next compare profiles at gameplay scale.

## Elbow and knee pass (2026-12-16)
- Commit 6f321869c9faca88986ea874c4a729462a4f3ab0 on 11882eeb6f9175478684675b3b91c3d0df8722f4. Rebuilt three clerks and portraits. Matched joint contours, removed elbow bulges and tapered calves and forearms. Kept animation tracks and foot placement.
- Packaged preview https://aisle.test/ via Playwright. Compared idle and running frames, desktop selection and emulated phone gameplay. Local preview art/clerk-joints.gif has 96 frames. Build including new contour checks, stride checks and 17 Chrome tests passed. Production target https://aisle-escape.vercel.app/. Next check close-up carrying poses and physical phone performance. Shopper rigs unchanged.

## Centered smiles (2026-12-16)
- Commit a429821dd55bc168a7a81a0ebf91b1eaa5553b9f on f49ac18efc12ffed081a1e5ded3a3814616606bd. Mirrored mouth layers, corrected grin depth and reduced idle head tilt. Refreshed Blender sources, models and portraits.
- Packaged preview https://aisle.test/ via Playwright. Reviewed frontal and opposing angled renders in local art/mouth-check.png and menu. Build and 17 Chrome tests passed with phone emulation. Production target https://aisle-escape.vercel.app/. Physical phone review pending. Next review expression transitions at gameplay scale.

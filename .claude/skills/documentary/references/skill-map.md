# Skill map for documentaries

Every skill installed in this repo, by the stage where a documentary uses it. Load a skill with
`/<name>` when its row comes up.

## Engines

The default is HyperFrames: each chapter is a HyperFrames project, because it handles footage,
placed audio, captions, overlays and a block registry, all with deterministic renders. Other engines
make segments that are placed into chapters as clips (`long-form.md`).

| Skill | Use it for |
|---|---|
| `hyperframes` | The chapter engine: render contract, story and spec steps, work loop, review. Read it first for any chapter |
| `hyperframes-cli` | `init`, `check`, `snapshot`, `preview`, `render`, `transcribe`, `tts`, timeline and history |
| `hyperframes-registry` | About 450 ready blocks: transitions, titles, captions (`caption-editorial-emphasis`), charts, map overlays, camera moves. Search here before hand-building any named visual |
| `media-use` | Music, sound effects, images, logos, local or paid voiceover, transcripts, cutouts, grades, face hiding and audio mixing in chapters |
| `remotion-best-practices` | Router for the Remotion route: React compositions, data-driven or templated sequences |
| `remotion-create` | Scaffold a Remotion segment project |
| `remotion-markup` | Remotion content, animation and effects practice |
| `remotion-interactivity` | Structure Remotion markup so it stays editable in Remotion Studio |
| `remotion-elements` | Ready-made Remotion components: titles, backgrounds, charts, caption styles |
| `remotion-studio` | Preview a Remotion segment |
| `remotion-render` | Render a Remotion segment, a still, or an OpenTimelineIO timeline for an editor |
| `remotion-multimedia` | Media handling (Mediabunny) inside Remotion |
| `remotion-captions` | Remotion captions; `tools/transcribe.py` writes their `Caption[]` JSON |
| `remotion-maps` | Map animation in Remotion |
| `remotion-video` | General Remotion craft: `useCurrentFrame`, `interpolate`, `spring`, audio sync, batch renders |
| `remotion-docs` | Search the Remotion docs |
| `remotion-upgrade` | Upgrade Remotion packages in a segment |
| `remotion-license` | Remotion licensing: companies above the free tier need a license, so check before commercial use |
| `remotion-saas` | Only if the film grows an app, such as an interactive explorer of its data |
| `remotion-to-hyperframes` | Bring a Remotion composition, Manim render, Lottie or canvas piece into a chapter, checked frame by frame |
| `manim` | Maths, physics and computer-science sequences (Manim Community). ManimGL, the 3b1b original, is also installed: `long-form.md` |
| `javascript-animation` | Zero-asset sequences drawn frame by frame on a canvas: hand-drawn stories, illustrated reconstructions |
| `after-effects` | Handing work to or from an After Effects editor: expressions, export recipes, project hygiene |

## Development and pitching

| Skill | Use it for |
|---|---|
| `creative-brief` | Turning a commissioner's vague ask into a sign-off-ready brief (feeds `BRIEF.md`) |
| `motion-pricing` | Quoting a commissioned film |
| `client-revisions` | Revision rounds and scope language for a commissioned film |
| `brand-motion-guidelines` | A docuseries' motion bible: easing, timing and title rules shared across episodes |
| `presentation-video` | A narrated pitch-deck video for funders or a festival submission |
| `slideshow` | A live pitch deck with presenter notes |
| `figma` | Storyboards, title designs or a brand from Figma |
| `style-sampling` | Proven episode styles. `collage-explainer` (Vox-like history and policy), `3d-true-crime` and `animated-science-explainer` suit documentaries. Needs HyperFrames Pro |
| `reverse-any-video` | Rebuild a reference sequence the person owns or has rights to, then give it their content |

## Story, look and pacing

| Skill | Use it for |
|---|---|
| `motion-art-direction` | The film's motion language, tone, restraint and consistency across chapters (`SPEC.md`) |
| `shot-composition` | Framing, grids, safe areas, focal hierarchy, camera moves, and reframing for 9:16 cutdowns |
| `animation-principles` | Easing and timing that feels natural; durations for holds and transitions |
| `color-motion` | Palette, gradients and grading order. Matching archive and footage within a scene |
| `beat-sync-editing` | Cutting rhythm, J/L cuts, match cuts, speed ramps, the edit plan |
| `explainer-video` | Explanatory chapters: script → storyboard → narration and caption sync |

## Interviews and people

| Skill | Use it for |
|---|---|
| `talking-head-b-roll` | Interview or presenter footage: graphics drawn from what is said, placed line by line |
| `lower-thirds` | Name and role supers, place and date supers, corner bugs (transparent WebM or ProRes 4444) |
| `caption-animation` | Burned-in captions for vertical cutdowns. Word timing from Whisper |
| `talking-head` | An AI presenter made only from the person's own photos and an authorised voice. Never for real subjects (`standards.md`) |
| `text-message-animation` | Message threads rebuilt verbatim from records, labelled "Recreated from ..." |
| `audiogram` | Clips from interview or podcast audio for promotion |

## Archive, places and real footage

| Skill | Use it for |
|---|---|
| `photo-slideshow` | Archive photos: slow push or pan, mixed aspect ratios, dated supers |
| `map-animation` | Places, routes, regions; globe-to-street moves; editorial map style |
| `media-use` | Grading, restoration looks, cutouts and blurring faces on real footage (see Engines) |

## Explanation and data

| Skill | Use it for |
|---|---|
| `chart-animation` | Charts from data: races, lines, counters, ranked changes over time |
| `animated-infographic` | Designed infographic sequences: icons, key numbers, connectors |
| `diagram-animation` | Flowcharts, systems, sequences of events, step-by-step reveals |
| `isometric-animation` | 2.5D cutaways: buildings, machines, cities, layered systems |
| `whiteboard-animation` | Hand-drawn explanation passages |
| `wrapped-video` | A "year in numbers" or recap segment. Also per-viewer stat videos for a campaign |

## Reconstruction and visual worlds

All of these are labelled when they depict real people or events (`standards.md`).

| Skill | Use it for |
|---|---|
| `threejs-animation` | 3D reconstructions of scenes, buildings, vehicles; camera moves through a model |
| `particle-system` | Smoke, dust, crowds as points, snow, fields, flows |
| `shader-glsl` | Water, fire, heat, distortion, film-damage looks, image transitions |
| `generative-illustration` | Illustrated or painterly sequences from generated stills composited as sprites |
| `motion-background` | Subtle looping backgrounds behind titles, quotes and data |
| `ascii-animation` | Stylised data or computer-history passages |

## Titles and type

| Skill | Use it for |
|---|---|
| `kinetic-typography` | Title card, chapter cards, quote cards, thesis lines |
| `svg-animation` | Draw-on lines: routes, signatures, underlines on documents, diagrams |
| `logo-animation` | The production company or series ident |
| `lottie-animation` | Lottie icons and illustrations inside chapter scenes |
| `glassmorphism` | Frosted panels for UI-heavy tech documentaries, used sparingly |

## Sound

| Skill | Use it for |
|---|---|
| `soundtrack` | A score synthesised in code, or a supplied track, plus the check that cuts land without loudness jumps |
| `media-use` | Library music, effects, ambience, local TTS scratch narration, mixing and ducking (see Engines) |

## Delivery and promotion

| Skill | Use it for |
|---|---|
| `video-delivery-specs` | Platform specs, cutdown matrix, captions and accessibility, QC and handover checklist |
| `launch-video` | The trailer: hook → tease → reveal → montage → end card with the release date |
| `short-form-video` | Vertical cutdowns for Shorts, Reels and TikTok |
| `youtube-intro-outro` | Channel ident and the end screen for the last 20 s |
| `countdown-video` | Premiere or screening countdown |
| `testimonial-video` | Press and festival quote cards ("★★★★ ..."), with permission to quote |
| `ad-creative-video` | Paid promotion of the film in several aspect ratios |
| `promo-video` | Offers around the film: screening tickets, merchandise, a sale |
| `product-demo-video` | A sponsor segment or an app shown in the film, from its screenshots |

## A companion web page

For an interactive documentary or the film's site.

| Skill | Use it for |
|---|---|
| `gsap-web` | Scroll-driven storytelling pages (ScrollTrigger, pinning) |
| `page-transition-animation` | Chapter-to-chapter page transitions |
| `micro-interaction` | UI feedback on the page |
| `60fps-animation` | Keeping page animation smooth |
| `accessible-animation` | Reduced-motion support on the page |

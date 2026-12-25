# Design

One stylesheet (`assets/site.css`) for every page; no framework, no build step.

## Direction

A launcher at night, lit by the game's own colour. Near-black ground, pink as the only accent, Spiral Knights art and real launcher captures as the only saturated things on screen. Chrome stays quiet.

## Tokens

From the `brand` repository (`assets/brand/colors.json`), set in `:root` of `site.css`:

- Ground `#0e0e0e`, panel `#161616`, raised `#212121`, hairline `rgb(255 255 255 / .09)`, ink `#f5f5f5`, muted `#a6a6a6`.
- Pink `#ab4a81` for fills with white labels (5.2:1); `#e08bbb` for pink text on dark.
- Type: Unbounded (display, headlines), Instrument Sans (text), DM Mono (data), self-hosted in `assets/fonts/`. Sentence case, no tracked capitals.
- Radius 8 (controls), 16 (cards), 24 (frames). Section padding `clamp(72px, 9vw, 128px)`, content width 1296 px, 12-column grid, gap 24.

## Rules

- Sections are as tall as their content, never the viewport; the h2 comes first.
- One button pair (primary filled pink, secondary outline), one card recipe, one link look.
- No captions under pictures. Credits live in one footer line.
- skgfx pictures open in a larger view (`.viewer`, a native dialog, radius 24) with the same slider. Each has a `-full.webp` twin, named in `data-full` and loaded only when the view opens.
- Motion: the home hero scene crossfade, the SKradle window slides, the skgfx slider (user-driven), hover and press feedback. Everything stops under `prefers-reduced-motion` (still image) and off-screen.
- Captures show no status bar, clock, account name or release number (SKradle's come from its README and may show its version). skgfx pictures are real game captures of the same spot, without other players' names, and the line under a slider says how they were taken.
- Copy: plain, category first. No release version numbers. The disclaimer line sits in every footer.
- No third-party requests, except the Downloads page asking the GitHub API for the newest release. No analytics.

## Art

Spiral Knights art is used to show the game the launchers run (owner decision, 2026-12-16), credited in the footer and on `/legal/`. Sources are 1024 to 1600 px; they are shown darkened and cropped, never as the only content of a screen.

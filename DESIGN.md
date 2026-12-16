# Design

One system for every page. Built on the taste-skill kit (`assets/`, unedited); `assets/site.css` holds only what the kit lacks.

## Direction

A dark launcher for a game: near-black ground (each section a top-to-bottom gradient like the app icon), one pink accent, Spiral Knights art as the world, real launcher screenshots where they exist. Kind: gaming. Hero: photo (full-bleed art, words in a solid box). Nav: nav-cards. Footer: footer-dark with close-word. Buttons: solid. Moment: word-highlight (home, `#real`).

## Tokens

From the `brand` repository (`assets/brand/colors.json`), set in each page's `:root`:

- Ground `#0e0e0e` (gradient from `#1f1f1f` at the top), surface `#262626`, elevated `#303030`, ink `#ffffff`, muted `#a6a6a6`.
- Accent and action `#ab4a81` with white label (5.2:1). Pink text on dark would use `#e08bbb`; the kit uses ink for text, so pink only fills.
- Type: Urbanist (display 500, text 400) and DM Mono, self-hosted in `assets/fonts/`. Sizes, spacing and radius come from `system.css` (soft radius).

## Rules

- One section per screen, every section one or two screens tall, its h2 first and top-aligned; equal left and right edges on `.wrap`.
- One button pair (primary filled pink, secondary outline), one card recipe, one link look.
- No captions under pictures. Credits live in one footer line.
- Motion: the kit's hover and press layer, one hero entrance, the dealt moment. Everything rests under `prefers-reduced-motion`. No scroll-triggered fades on cards.
- Copy: plain, category first, 60 to 80 words a screen. No release version numbers. The disclaimer line sits in every footer.
- No third-party requests. No analytics.

## Art

Spiral Knights art is used to show the game the launchers run (owner decision, 2026-12-16), credited in the footer and on `/legal/`. The sources are low resolution (1024 to 1600 px); they are shown darkened and cropped, never as the only content of a screen.

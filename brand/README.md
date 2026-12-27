# Brand files

The shared look of the SKonstruct launchers (SKapsule for Android and iOS, SKradle for desktop): the app icon,
the logo glyph, the colour tokens and the legal line. Apps copy from here instead of from each other. `index.html` is the public [brand page](https://skonstruct.github.io/brand/).

## Contents

- `icon/icon-1024.png`: the app icon, a full-bleed 1024 px square (black gradient ground, pink glyph), sRGB. Rendered from the
  SVG. `icon-1024-light.png` is the same on white (iOS light, Android light ground); `icon-1024-tinted.png` is greyscale
  on black (iOS tinted). `icon-256*.png` are the same three at 256 px, for the brand page.
- `icon/logo.svg`: the glyph on its own, four pieces drawn as eight flat polygons in two groups: `<g id="outline">`
  (four `#963F6E` paths, painted first) and `<g id="fill">` (four `#AB4A81` paths on top). The fill sits on the outline, so
  the glyph does not tint or fade as a whole; for a one-colour glyph use the outline paths alone. It has a `viewBox`
  (798 x 1105, the glyph inset 52 units) and no fixed width or height, so it scales to any size.
- `icon/skonstruct.icon`: the layered icon for macOS 26 and iOS 26, an Icon Composer document (open it there to
  preview every mode). One glyph layer on a white ground, black in dark mode; the system draws the glass and the tinted
  and clear looks. Compile it with `xcrun actool <abs path>/skonstruct.icon --app-icon skonstruct ...` (Xcode 26 or newer;
  the path must be absolute).
- `icon/android/ic_launcher_foreground.webp`: the Android adaptive-icon foreground (432 px, transparent, glyph sized to the 66 dp safe zone).
- `icon/android/ic_launcher_monochrome.webp`: the same glyph as one silhouette, for Android 13 themed icons (alpha only).
- `tokens/colors.json`: the colours, below. Keys are `camelCase`; `spiralKnights` is the only group (flatten it as
  `spiralKnightsGold`, `--color-spiral-knights-gold`, and so on). Plain `#RRGGBB` sRGB, no alpha: an app that needs a
  translucent colour applies its own alpha to a token.
- `legal/disclaimer.md`: the line every app and page carries. Never claim affiliation with Grey Havens.
- `../scripts/render_brand.py`: draws the raster files from `logo.svg`. `../scripts/check_brand.py`: the CI check.

## Colours

The palette is the dark theme the apps share: near-black, never pure `#000000`. Screens paint the ground as the icon's vertical gradient (`logoGroundTop` at the top to `logoGroundBottom` at the bottom); `ground` is the flat colour for anywhere a gradient cannot go. `pink` is the accent. It is only 3.7:1 on `ground` (3.2:1 at the top of the gradient), so it is for fills,
large shapes and non-text parts; for pink text, icons and focus rings on dark surfaces use `pinkText`.

| Token                                      | Hex                             | Use                                                                                         |
| ------------------------------------------ | ------------------------------- | ------------------------------------------------------------------------------------------- |
| `ground`                                   | `#0E0E0E`                       | Flat base background (the bottom of the ground gradient).                                   |
| `surface`                                  | `#262626`                       | Default surface.                                                                            |
| `surfaceElevated`                          | `#303030`                       | Cards and panels one step above `surface`.                                                  |
| `text`                                     | `#FFFFFF`                       | Body text on any of the three above.                                                        |
| `textSecondary`                            | `#A6A6A6`                       | Secondary text on any of the three above.                                                   |
| `pink`                                     | `#AB4A81`                       | Accent fill; `onPink` text on it is 5.2:1.                                                  |
| `pinkHover`, `pinkPressed`                 | `#B04F86`, `#963F6E`            | The fill when hovered or pressed; `onPink` stays above 4.5:1.                               |
| `onPink`                                   | `#FFFFFF`                       | Text and icons on a pink fill.                                                              |
| `pinkText`                                 | `#E08BBB`                       | Pink text, icons and focus rings on dark surfaces (5.4:1 or more).                          |
| `error`, `success`, `warning`              | `#FF7B72`, `#43CDCA`, `#F2BF3A` | Status colours; 5.2:1 or more on the dark surfaces.                                         |
| `logoMint`, `logoOutline`                  | `#C0DEDC`, `#75A09C`            | The old teal glyph colours; the glyph is now `pink` on `pinkPressed`.                       |
| `logoGroundTop`, `logoGroundBottom`        | `#1F1F1F`, `#0E0E0E`            | The ground gradient: top to bottom, in the static app icons and on every screen background. |
| `amber`, `highlight`                       | `#F2BF3A`, `#FBC65B`            | Warm accents. `amber` is also `warning`.                                                    |
| `spiralKnights.gold`, `spiralKnights.teal` | `#FFC134`, `#43CDCA`            | The game's own colours, for places that should match the game.                              |

Light fills (mint, amber, gold, teal, `highlight`) take `ground` text, never white. State is never shown by colour alone.
`scripts/check_brand.py` fails if a listed pairing drops below its contrast (4.5:1 for text, 3:1 for `pink` on `ground`).

## Using it

Apps copy the files they need and say in their own docs which commit of this repository they copied from (commits before 2026-12-27 are in the former `SKonstruct/brand` repository); nothing is
linked at build time. When a file here changes, each app updates its copy on its own schedule.
`python3 scripts/check_brand.py` (also run by CI, standard library only) checks the tokens and their contrast, the SVG, the
icon (a 1024 px PNG with an sRGB chunk) and the line endings.

To change the glyph, edit `icon/logo.svg` (plain `M`/`L`/`Z` paths, one subpath each) and run `python3 scripts/render_brand.py`
(needs Pillow and numpy); commit the SVG and the files it writes together.

Platform icons are made from these by each app. The ground follows the OS where it can: iOS and macOS compile
`skonstruct.icon` (light, dark, tinted and clear; older systems get the flat fallback it renders), Android uses the foreground on a white or black ground by theme (the
monochrome layer for themed icons). The Windows and Linux icons are static (a full-bleed rounded square, black ground),
and macOS older than 26 gets Apple's template (the art at 824 of 1024 px with rounded corners and a soft shadow).

## License

All rights reserved, see [LICENSE](LICENSE).

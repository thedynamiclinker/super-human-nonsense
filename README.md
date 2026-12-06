# Super Human Nonsense

Pick a word, then follow the words that give it meaning. This reader has six rooms for everyday language, human nature, learning, computing, YHWH, and old stories. Each room has its own reading and the corresponding longer book. The dictionary works offline, including its search and word lookup.

## Build and preview

```sh
make website              # writes build/index.html
make serve                # preview at http://127.0.0.1:8433/
make check                # validate the reader and legacy directory
```

The site uses the graph exported by Human Says Nonsense. In the Root Enterprise workspace, `make sync` from Alpha Omega refreshes `etc/graph.json`. Keep that generated snapshot with this repo for standalone builds. Build against another export with `make website GRAPH=/path/to/graph.json`.

Edit the room readings in `reader/rooms.json`. Each whitespace-separated word resolves to a single dictionary ID. Use `surface=term` for an inflection or to spell out which specialized sense to link. Prose in a room is checked against that room's vocabulary. Lookup shows the core and the room's visible context additions, with other tagged contexts available in the same panel. The dictionary entries are regular HTML link destinations and still work without JavaScript.

## Root Enterprise directory

The earlier directory is available at `build/directory/index.html`. `make serve PUBLIC=1` also fetches public repository listings for it. Edit `organizations.json` for the organization cards. To compare the cards to current enterprise membership, run `make enterprise-organizations` with `gh` signed in as an enterprise admin with `read:enterprise`.

## Update the Obsidian Publish sites

The sibling folders `thedynamiclinker.com/` and `wethenameless.com/` are the existing vaults and GitHub checkouts. Push their `master` branches to their existing `origin` remotes to back up the source. To update the live sites, open each folder as a vault in the Obsidian desktop app and use **Publish changes**. Select the existing site for each domain.

| Site | Homepage in site settings | Files to publish |
| --- | --- | --- |
| `thedynamiclinker.com` | `About Us` | `About Us.md`, `publish.css` |
| `wethenameless.com` | `The Book` | `The Book.md`, `The Need.md`, `Start with Sumerian.md`, `include/first-sumerian-signs.png`, `publish.css` |

Keep the existing site and custom domain for each vault. The homepage note names preserve their existing URLs. If retired pages or screenshots are still live, remove them from the public site using the Publish panel. Open both domains in a private browser window and follow the directory and curriculum links to check the updated pages.

## Artwork

`site/assets/tablet-and-circuit.webp` is an illustration from the built-in ImageGen tool.

<details>
<summary>ImageGen prompt</summary>

> Use case: photorealistic-natural. Asset type: 3:2 landscape editorial photograph for the right side of a website hero. A small, weathered, warm ocher Mesopotamian cuneiform clay tablet fragment rests diagonally across a deep forest-green vintage computer circuit board. Museum-catalog still life, photographed from above at a slight angle with a 50mm lens. A single soft beam of late afternoon light rakes across the incised wedges, dusty clay and fine old copper traces. The tablet is the clear, large focal point, centered with breathing room and the edges fading into shadow. Tactile archaeological detail, quiet cinematic composition, warm sand and burnt orange against near-black green, restrained color, subtle analog film grain. The circuit board belongs to an ordinary old computer and sits flat on a near-black workbench. No people, lettering, branding, frames, overlays, watermark, screens, glowing or futuristic effects.

</details>

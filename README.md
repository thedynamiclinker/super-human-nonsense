# The Root Enterprise

The public front door for The Root Enterprise, at `https://thedynamiclinker.github.io/` once Pages is enabled. The directory lists our GitHub organizations and the repositories GitHub marks public. The two companion sites are Obsidian Publish vaults.

## Preview and build

Run these commands from this repository with Make and Python 3.9 or newer.

```sh
make serve          # preview at http://127.0.0.1:8000/
make serve PUBLIC=1 # include public repositories from GitHub in the preview
make check          # build and check public repository filtering
make build-public   # build the full site into build/
```

`make build` works offline. Each organization always has a direct GitHub directory link. The public build adds repository names, descriptions, archive status, and links. If a listing is unavailable during a build, the direct GitHub link still works as the entry point. The generated `build/` directory can also be uploaded to any static web host.

Edit `organizations.json` to update the organization cards. The initial list follows the current workspace checkouts. To get GitHub’s current enterprise membership, run `make enterprise-organizations` locally with `gh` signed in as an enterprise admin with `read:enterprise`. Compare those names to `organizations.json` and add the organizations intended for the public directory. The Pages workflow uses GitHub’s public repository endpoint and its own read-only token.

## Publish the GitHub directory

The home for this site is `thedynamiclinker/thedynamiclinker.github.io`, a public organization site on GitHub Pages. If the repository is new, create it once, then push this checkout’s `master` branch. Use a GitHub account with permission to create repositories in `thedynamiclinker` and administer Pages.

```sh
gh auth login --hostname github.com
gh auth setup-git
gh repo create thedynamiclinker/thedynamiclinker.github.io --public --description 'Public directory for The Root Enterprise'
git push https://github.com/thedynamiclinker/thedynamiclinker.github.io.git master
```

If the repository already exists, skip the creation command. If it already has site files, integrate this checkout’s changes into its `master` branch and push from that checkout.

On GitHub, open **Settings → Pages** and select **GitHub Actions** under **Source**. In **Actions**, open **Publish Root Enterprise directory** and choose **Run workflow** on `master`. Open the deployed URL from the workflow run. Future pushes to `master` publish the latest site, and the daily run refreshes the repository listings.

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

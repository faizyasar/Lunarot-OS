# Lunarot OS — working rules

- `index.html` is the master. Whatever is on `main` is what https://tarot.drr.ac/ serves
  (it frames https://lunarot-os.vercel.app/). There is no other source project.
- `index.html` is a `__bundler` single-file bundle: a JSON template plus base64/gzip assets,
  some of which are bundles themselves. Read/write it with `tools/bundle.py`; edit template
  text in place (see `patch_template` in `tools/release.py`) so untouched bytes stay identical.
- **Every change is logged and bumps the build.** After committing a change, run
  `python3 tools/release.py "<type>: <what changed>"` and commit the result. It updates
  `CHANGELOG.md`, the DEV HISTORY CHRONICLES devlog inside the OS, and `window.OS_BUILD`.
- Copy voice: plain, first person, unpretentious. Call it "the site", not "Lunarot".
  No self-describing UI copy (no narrating animations, no build notes in-world).
- Palette is monochrome: ink #000000, ash #080808, bone #efede8, surface #ffffff. No gold.

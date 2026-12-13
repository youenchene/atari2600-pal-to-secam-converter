# SECAM Workshop

- Use English for documentation, comments, commands, and user-facing text.
- Change colors only. Preserve instructions, timing, input, and audio. Verify `(before ^ after) & 0xF1 == 0` for every changed byte.
- Work from the repository root. Treat source cartridges as read-only and write outputs to `out/`. Keep ROMs and generated reviews out of Git. Only publish screenshots explicitly requested for documentation.
- For an unknown checksum, follow “Add a cartridge” in `README.md`. Confirm each offset’s role in the disassembly before adding it. A matching byte value alone is insufficient.
- After changes, run `python3 -m unittest -v`, then regenerate the review for affected games. Check gameplay objects and scores against their backgrounds. Report any scenes or colors without coverage.
- Leave approval to the human reviewer. Provide `out/index.html` and the previews. Run `build` only with the reviewer’s exported JSON for that ROM. If the captures diverge, correct the profile and repeat the review.

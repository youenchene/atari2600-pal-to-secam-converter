# Atari 2600 PAL to SECAM Converter

I started this project because I was frustrated by how ugly some PAL games looked on a SECAM Atari 2600. I wanted to keep the games exactly as they played and give them colors that made sense on an eight-color console.

## Why is the snow yellow?

*Mogul Maniac* shows what goes wrong. On SECAM, the sky turns bright green, the snow turns yellow, and both sets of slalom gates turn magenta. That last one matters when you're trying to pick your line down the slope.

<p align="center">
  <a href="docs/images/mogul-maniac-4x3.png">
    <img src="docs/images/mogul-maniac-4x3.png" width="720" alt="Mogul Maniac: original NTSC, unpatched SECAM with yellow snow and magenta gates, and patched SECAM with white snow and red and blue gates.">
  </a>
</p>

*Frame 780, captured in Stella2014 and displayed at the TV’s 4:3 aspect ratio. This example uses the NTSC release. The same palette mismatch affects PAL games.*

The converter adapts PAL and NTSC games to SECAM using a profile for each ROM. In this example, changing **eight bytes** brings back the blue sky, white snow, and distinct red and blue gates. Only color bits change. ROM size and frame timing stay the same.

## Getting started

**No ROMs are included.** Place your own ROMs in the `in/` folder. The examples use `Mogul-Maniac-1983-Amiga.a26` and `Surf-s-Up-1983-Amiga.a26`. You can start with either game. The tool matches each ROM to a profile by SHA-256, regardless of its filename.

Choose **[OpenCode](#option-1-opencode)** for a guided workflow or **[Python](#option-2-python)** to run the converter directly. Both use the same local tools and browser review. You need Python 3.10+, `curl`, `tar`, `make`, and a C++ compiler. The workflow has been tested on Apple Silicon Macs.

### Option 1: OpenCode

Start [OpenCode](https://opencode.ai/docs/) from the repository root:

```sh
opencode
```

In the OpenCode prompt, run the following command to build the capture core if needed and review all `.a26` files in `in/`:

```text
/secam-review
```

To review just one game, use `/secam-review in/Mogul-Maniac-1983-Amiga.a26` instead.

[Review the colors](#review-the-colors) in `out/index.html` and export the approval JSON. Then return to the OpenCode prompt and run the matching command for each approved game:

```text
/secam-build in/Mogul-Maniac-1983-Amiga.a26 ~/Downloads/Mogul-validation.json
/secam-build in/Surf-s-Up-1983-Amiga.a26 ~/Downloads/Surf-validation.json
```

### Option 2: Python

From the repository root, build the capture core once, then generate the review:

```sh
python3 setup.py
python3 secam.py review in/*.a26
```

`setup.py` downloads and verifies the Stella2014 source archive, then builds a local emulator core for `capture.py`. To review just one game, replace `in/*.a26` with its path.

[Review the colors](#review-the-colors) in `out/index.html` and export the approval JSON. Then run the matching command in your terminal for each approved game:

```sh
python3 secam.py build in/Mogul-Maniac-1983-Amiga.a26 ~/Downloads/Mogul-validation.json
python3 secam.py build in/Surf-s-Up-1983-Amiga.a26 ~/Downloads/Surf-validation.json
```

## Review the colors

Open `out/index.html` in a browser. The page works offline without a server. Each new review replaces this file.

1. Select a game and scene. Compare the original colors, the unmodified ROM on SECAM, and the patched ROM.
2. Click a pixel to find its color setting. Choose from the eight SECAM colors. A setting can affect several scenes, so changing one clears all approvals for that game.
3. Check **Approve this scene** for each scene. Click **Export approval JSON** once per game before closing the page.
4. Return to your chosen workflow and run the build command with the actual path to the downloaded JSON.

## Output files

Previews use the `.preview.a26` suffix. Both workflows write the approved ROM without `.preview` and a JSON log with file offsets, old and new values, and checksums to `out/`. Git ignores the core, ROMs, and generated files.

Both included game profiles target NTSC releases. Use `SECAM60` in Stella to preview SECAM colors at their original frame rate:

```sh
stella -format SECAM60 "out/Mogul Maniac [SECAM60].preview.a26"
```

## How it works

The TIA color registers are `COLUP0`, `COLUP1`, `COLUPF`, and `COLUBK` (`$06`–`$09`). On SECAM, only bits 1–3 select the color. For example, `$88` is blue on NTSC but selects `$08` (green) on SECAM. Changing it to `$82` restores blue while preserving every other bit, including bit 0. The RGB swatches represent emulator output.

Profiles use file offsets, including for both banks of Surf’s Up. The proposed colors prioritize gameplay contrast: red and blue gates against white snow, or a yellow surfer against blue or cyan water. Mogul Maniac’s animated title also reads program bytes as colors. The patch leaves those bytes intact.

Each scenario replays the same inputs from startup. Additional runs shift the colors of individual groups to identify which pixels they affect. The browser uses these pixel masks to preview edits. `build` checks the review ID, replays the patched ROM, compares each captured SECAM pixel against the preview, and checks the scanline count of every frame.

Nonlinear color effects can cause verification to fail. Visual approval covers only the captured scenes. Select **Show all groups** to see which groups never appeared in the captures.

## Add a cartridge

1. Run `python3 secam.py inspect path/to/game.a26` to get the checksum, estimated frame rate, and possible `LDA #… / STA COLU…` sequences. Frame rate alone cannot distinguish PAL60 from NTSC. Confirm the source palette against documentation for the specific release.
2. Check TIA writes in the disassembly. Trace them to constants or tables and exclude bytes shared with game logic.
3. Register a profile in `PROFILES` in `profiles.py`. Set `standard` to `"PAL"` or `"NTSC"`. Use `group` for offsets or inclusive ranges sharing a source color index and choose an even target value from 0 to 14. Use `gradient` to split a table by source index.
4. Map frame numbers (starting at 1) to scene names in `shots`. Each `keys` entry is `[start, end, button]`, inclusive. Libretro button IDs are fire `0`, reset `3`, and up/down/left/right `4`–`7`.
5. Run `python3 -m unittest -v`, regenerate the review, and check gameplay contrast. The PAL test uses a synthetic 312-line ROM. The two game profiles use NTSC.

## References

- [NTSC, PAL, and SECAM TIA color tables](https://www.qotile.net/minidig/docs/tia_color.html): 128, 104, and 8 distinct colors.
- [Stella, PaletteHandler.cxx](https://github.com/stella-emu/stella/blob/b0778f7237c22c6beadfbbdaa306cafd5ae1e265/src/common/PaletteHandler.cxx): `palettes.json` uses the even entries of the active standard tables before display adjustments, taking the first eight for SECAM. © Bradford W. Mott, Stephen Anthony, and the Stella team, [GPL v2](https://github.com/stella-emu/stella/blob/b0778f7237c22c6beadfbbdaa306cafd5ae1e265/License.txt).
- Stella [display formats](https://github.com/stella-emu/stella/blob/master/src/emucore/Console.cxx) and [cartridge identification](https://github.com/stella-emu/stella/blob/master/src/emucore/DefProps.hxx).
- [Stella2014-libretro capture core revision](https://github.com/libretro/stella2014-libretro/tree/7d1361e407e63f29e52892655069e5fb4096e691).

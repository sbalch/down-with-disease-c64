# How the concert runs

## Follow one bass note

Open [voice0.txt](../score/voice0.txt). Each line gives a duration in 10 ms ticks, a patch, and a pitch. The opening D is D1, or MIDI note 26. A sharp is written as `F#3`. The semicolon starts a comment. Here is a short example you can enter in the score.

```text
 18  bass      D1
  6  rest
```

1. [pack_score.py](../tools/pack_score.py) converts the example to the bytes `12 01 1a 06 00` in hexadecimal. A sounding event takes three bytes. A rest takes two. The packer appends one zero-duration byte after the final event.
2. In [player.a](../src/player.a), `play_voice` uses X as the voice number. When `left,x` reaches zero, the routine reads the next event through the zero-page pointer at `$fb/$fc`. It updates the stream pointer, loads the patch envelope, and resets the note’s age.
3. `bass_sound` gives the note a sawtooth attack, then modulates the pulse width on subsequent ticks. `apply` looks up D1’s frequency and writes it to the SID. Voice 0 uses registers starting at `$d400`. The other voices start seven and fourteen bytes later.
4. `pitch_ready` updates the frequency and pulse width before the waveform and gate. It clears the gate on the note’s last tick, which lets the next attack retrigger. The six-tick rest then keeps the gate low for 60 ms.

The three score files advance independently. Voice 0 carries the bass. Voice 1 switches between the vocal melody, guitar and keys. Voice 2 fits chord or keyboard fragments between drum hits. In the 32-bar exchange, listen for the bass statement and clipped clavinet response, the half-time organ passage, and the denser guitar and drum patterns that lead back into the main jam. Each score has a comment at the first event on or after each chapter boundary.

**To change a phrase**, edit pitches in its score and run `make`. Keeping the same durations keeps later notes aligned with the other voices and lighting cues. To divide a 20-tick note into two equal events, give each a duration of 10. The SID will articulate a new attack on the second event.

## The clock and the SID

The BASIC line at `$0801` runs `SYS 2061`, entering `entry` at `$080d`. The distributed PRG first decompresses the program into RAM and jumps to that same entry point. The code banks out BASIC and KERNAL ROM and keeps the I/O registers accessible. That lets the CPU read and write bitmap RAM underneath the KERNAL address range.

`start_timer` sets CIA 1 Timer B to a nominal 100 Hz. It uses the KERNAL’s PAL/NTSC flag at `$02a6` to pick a reload value. Once per tick, the player services all three voices, advances the stage, and checks for Space or end-of-song. It waits for the high byte of the timer to fall below a threshold and rise again at reload. A 50 Hz PAL screen and a roughly 60 Hz NTSC screen can therefore use the same score durations.

`wave`, `attack`, `sustain` and `pulse_width` share the patch ordering in the score packer. For example, patch 18 is clavinet and 19 is organ. A chord patch cycles through three pitches on one oscillator. A snare combines short pitched components with noise. These tricks leave the other two oscillators available.

Each pitch table occupies one aligned 256-byte page. The first half holds the low bytes for MIDI notes 0–127, and the second half holds the high bytes. Bends and vibrato select a different page. `apply` writes the selected page into two absolute-indexed load instructions, so the inner loop can look up both bytes with the pitch in Y. On NTSC it adjusts the PAL frequency word for the faster SID clock. To change the tuning bank or modulation curves, edit [make_tables.py](../tools/make_tables.py), then run `make tables` and `make`.

## Follow a lighting cue

[art/cues.json](../art/cues.json) stores pairs of absolute score ticks and look numbers. The pair `[21894, 6]` changes the look at 218.94 seconds, as the keyboard and bass exchange begins.

1. [make_stage_tables.py](../tools/make_stage_tables.py) splits the times into low and high bytes and supplies the screen colors, highlights and 16-color remapping table for each look.
2. In [stage-engine.a](../src/stage-engine.a), `stage_tick` compares the cue against its 16-bit counter. On a match, it loads the new palette, sets the beam sweep delay and starts a color wash across the band.
3. `draw_beams` updates up to 21 of the 268 active light cells per tick. Each of 16 fan positions stores one glyph number per cell. The glyph dictionary holds the eight bitmap rows for that shape. Reusing these shapes saves RAM and moves the beam without copying the full 8 KB bitmap.
4. `draw_poses` applies up to 17 small changes per tick. Each record holds a bitmap address and an XOR mask. Applying the same overlay twice restores those pixels. Looks 6 and 7 select the keyboard-break pose order.
5. `wash_band` recolors up to 12 cells per tick from saved reference colors. `highlights` reads the third voice’s current patch and note age. A fresh snare or crash can flash a pair of the eight lamp sprites.

The work limits leave time for the next audio tick. Raising them or adding expensive per-cell effects can make the busy-wait miss a timer reload, slowing the performance.

**To move a light change**, edit the first number in its cue, keeping times in ascending order. To change its colors, edit the selected entry in `looks` in the stage table generator. The [art renderer](../tools/render_art.py) builds the bitmap from [the band illustration](../art/band.png), computes 16 beam geometries, and encodes sparse performer poses. The ordinary build uses the checked-in asset bytes. To regenerate them from the illustration and cue source using the release’s Python package versions, run the following with Python 3.12 or later. The release assets were generated with Python 3.14.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r art/requirements.txt
make artwork PYTHON="$PWD/.venv/bin/python"
make
```

## Memory map

These are the release layout’s principal addresses. ACME writes the exact symbols for each build to `build/labels.txt`.

| Address | Contents |
| --- | --- |
| `$0801`, `$080d` | BASIC launcher and native entry point |
| `$1100` | First page of the PAL pitch table |
| `$2200`, `$3d7c`, `$60a4` | Bass, lead and drum score streams |
| `$9100`, `$9900` | Beam glyphs and the 16 frame maps |
| `$c000–$c3e7` | Live screen color pairs for 1000 multicolor cells |
| `$c3f8–$c3ff` | Eight VIC-II sprite pointers |
| `$c400`, `$c800` | Copies of the original screen and color data used to apply new washes |
| `$cc00–$ccff` | Four 64-byte glint sprite shapes |
| `$d400`, `$d800` | SID register base and color RAM |
| `$e000–$ff3f` | 8000-byte multicolor bitmap |

In multicolor bitmap mode, one cell is four double-width pixels across by eight rows. Its two-bit pixel values select the global background, either nibble of the screen byte, or the cell’s color-RAM nibble. The beam renderer can therefore change shape by writing bitmap bytes and change color by writing the screen and color bytes. An assembly-time check stops the build if music and animation data grow into the VIC bank at `$c000`.

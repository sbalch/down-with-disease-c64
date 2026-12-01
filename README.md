# Down with Disease for Commodore 64

A 6:48 instrumental arrangement for one SID chip, with a VIC-II stage show inspired by Phish’s fall 1995 tour. The jam opens into a 32-bar bass and keyboard exchange before the guitar returns for the peak and outro.

![The four band members on a Commodore 64 multicolor bitmap stage beneath green and blue light fans](docs/stage.png)

## Play

[Download the disk image](https://github.com/sbalch/down-with-disease-c64/releases/download/v1.0.0/DISEASE-JAM.D64) or find it in [the disk directory](disk/DISEASE-JAM.D64). The [release](https://github.com/sbalch/down-with-disease-c64/releases/tag/v1.0.0) also includes a standalone PRG, an MP3 and a chaptered MP4 captured from VICE.

- **Commodore 64:** Mount the D64 on a compatible drive as device 8, or write it to a 1541 disk. Type the two commands below, pressing Return after each. Press **Space** to stop.
- **VICE:** Open the D64 with **Autostart disk/tape image**, or run `x64sc -autostart disk/DISEASE-JAM.D64` from the repository root. Both PAL and NTSC are supported.

```basic
LOAD"DISEASE JAM",8,1
RUN
```

## Build

Install Python 3.9 or later, GNU Make, ACME 0.97, Exomizer 3.1.2 and VICE 3.10’s `c1541`. Run these commands from the repository root. To use tools outside your PATH, pass absolute paths to Make, for example `make ACME=/opt/acme/bin/acme`.

```sh
make
make verify
```

The build writes the packed program and a 35-track disk image under `build/`. Verification compares that disk byte for byte against the checked-in release, then extracts its program with `c1541` and compares it to the assembled, packed PRG. After changing the music or artwork, expect the comparison with the release disk to differ.

## Read or edit the source

Start with the [source walkthrough](docs/source-guide.md). It follows one note from the score to a SID register, traces a stage cue to the screen, and maps the C64 memory used by the show.

| File | What to edit |
| --- | --- |
| [player.a](src/player.a) | 6510 startup, 100 Hz clock, event decoding, SID patches and pitch effects |
| [stage-engine.a](src/stage-engine.a) | Light sweeps, performer animation, color washes and drum-triggered glints |
| [score](score) | Three text scores with named pitches, patches and labeled song sections |
| [cues.json](art/cues.json) | The times at which the stage changes lighting look |
| [render_art.py](tools/render_art.py) | Stage composition, lamp geometry and conversion to the VIC-II bitmap |
| [make_stage_tables.py](tools/make_stage_tables.py) | Lighting palettes, cue tables, pose pointers and sprite shapes |

## Arrangement

| Time | Section |
| --- | --- |
| 0:00 | Song and opening bass riff |
| 2:52 | Guitar-led jam |
| 3:39 | Bass and keyboard exchange |
| 4:40 | Guitar re-entry |
| 5:56 | Peak |
| 6:24 | Outro |

“Down with Disease” was written by Trey Anastasio and Tom Marshall and performed by Phish. This fan arrangement draws on the [December 1, 1995 Hershey performance](https://phish.com/tours/dates/fri-1995-12-01-hersheypark-arena/). The additional 32 bars and lighting cues were written for the C64 version. The stage uses an AI-generated band illustration converted to a VIC-II bitmap. All audio in the downloads comes from the emulated SID.

Playback was checked through the complete show with an emulated NTSC C64/8580 and PAL C64/6581, and the disk was booted with 1541 drive emulation. Physical C64 playback remains untested.

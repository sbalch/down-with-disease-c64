PYTHON ?= python3
ACME ?= acme
EXOMIZER ?= exomizer
C1541 ?= c1541

BUILD = build
PROGRAM = $(BUILD)/DISEASE-JAM.PRG
DISK = $(BUILD)/DISEASE-JAM.D64
VOICES = $(addprefix $(BUILD)/voice,0.bin 1.bin 2.bin)
ART_FILES = bitmap.bin screen.bin colram.bin stars.bin glyphs.bin lightmaps.bin pose0.bin pose1.bin pose2.bin pose3.bin

.PHONY: all verify artwork tables
.DELETE_ON_ERROR:

all: $(DISK)

$(BUILD):
	mkdir -p "$@"

$(BUILD)/voice%.bin: score/voice%.txt tools/pack_score.py | $(BUILD)
	"$(PYTHON)" tools/pack_score.py "$<" "$@"

$(BUILD)/native.prg: src/player.a src/stage-engine.a src/tables.a src/visual-data.a $(addprefix assets/,$(ART_FILES)) $(VOICES)
	cd src && "$(ACME)" -f cbm -l ../$(BUILD)/labels.txt -o ../$@ player.a

$(PROGRAM): $(BUILD)/native.prg
	"$(EXOMIZER)" sfx 2061 -n -C -o "$@" "$<"

$(DISK): $(PROGRAM)
	"$(C1541)" -format 'phish fall 95,95' d64 "$@.tmp" -write "$<" 'disease jam'
	mv "$@.tmp" "$@"

# Compare the disk with the release copy, then extract and compare its payload.
verify: $(DISK)
	cmp disk/DISEASE-JAM.D64 "$(DISK)"
	"$(C1541)" -attach "$(DISK)" -read 'disease jam' "$(BUILD)/disk-readback.prg"
	cmp "$(PROGRAM)" "$(BUILD)/disk-readback.prg"

# These explicit targets regenerate the checked-in art assets and pitch tables.
artwork:
	"$(PYTHON)" tools/render_art.py
	"$(PYTHON)" tools/make_stage_tables.py
	cp $(addprefix $(BUILD)/art/,$(ART_FILES)) assets/
	cp $(BUILD)/art/visual-data.a src/

tables:
	"$(PYTHON)" tools/make_tables.py

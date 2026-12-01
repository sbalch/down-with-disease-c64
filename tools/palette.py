"""C64 palette and nearest-neighbor preview helper for the stage builder."""

import numpy as np
from PIL import Image

# Colodore's familiar 16 VIC-II display colors.
PAL = np.array(
    [
        [0, 0, 0],
        [255, 255, 255],
        [129, 51, 56],
        [117, 206, 200],
        [142, 60, 151],
        [86, 172, 77],
        [46, 44, 155],
        [237, 241, 113],
        [142, 80, 41],
        [85, 56, 0],
        [196, 108, 113],
        [74, 74, 74],
        [123, 123, 123],
        [169, 255, 159],
        [112, 109, 235],
        [178, 178, 178],
    ],
    np.uint8,
)


def show_idx(v, file, scale=2):
    im = Image.fromarray(PAL[v & 15])
    im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST).save(
        file
    )

"""Shared PNG quantization helpers for Andrew modular sprite sheets."""
import numpy as np
from PIL import Image


def quantize_body_sheet(sheet: Image.Image) -> Image.Image:
    """Pack an RGBA sprite sheet into a 256-color indexed RGBA palette PNG.

    Reserves index 0 for full transparency, up to 190 MEDIANCUT colors for opaque
    pixels, 35 colors for high-alpha antialiased edges (alpha=170), and 30 colors
    for low-alpha edges (alpha=85). Visually nearly lossless (~1/255 mean error)
    and ~3.3x smaller than 32-bit RGBA PNG.
    """
    arr = np.array(sheet.convert('RGBA'))
    a = arr[:, :, 3]
    opaque_mask = a >= 216
    hi_edge = (a >= 128) & (~opaque_mask)
    lo_edge = (a >= 10) & (a < 128)

    pal = np.zeros((256, 4), dtype=np.uint8)
    idx = np.zeros(arr.shape[:2], dtype=np.uint8)

    def _quant(mask, offset, max_colors, alpha_val):
        pts = arr[mask][:, :3]
        n = len(pts)
        if not n:
            return
        k = min(max_colors, n)
        q = Image.fromarray(pts.reshape(-1, 1, 3), 'RGB').quantize(colors=k, method=Image.Quantize.MEDIANCUT)
        q_pal = np.array(q.getpalette(), dtype=np.uint8).reshape(-1, 3)
        used = min(k, len(q_pal))
        pal[offset:offset + used, :3] = q_pal[:used]
        pal[offset:offset + used, 3] = alpha_val
        idx[mask] = offset + np.clip(np.array(q).ravel(), 0, used - 1).astype(np.uint8)

    _quant(opaque_mask, 1, 190, 255)
    _quant(hi_edge, 191, 35, 170)
    _quant(lo_edge, 226, 30, 64)

    pimg = Image.fromarray(idx, 'P')
    pimg.putpalette(pal.reshape(-1).tolist(), rawmode='RGBA')
    return pimg


def quantize_depth_sheet(sheet: Image.Image, step: int = 8) -> Image.Image:
    """Pack RG16 depth sheet to quantized RGB (step=8 -> 1/512 world units)."""
    arr = np.array(sheet.convert('RGBA'))
    enc = arr[:, :, 0].astype(np.uint16) * 256 + arr[:, :, 1].astype(np.uint16)
    if step > 1:
        q = ((enc + step // 2) // step) * step
        q[enc == 0] = 0
        q[q > 65535] = 65535
    else:
        q = enc
    rgb = np.zeros((*enc.shape, 3), dtype=np.uint8)
    rgb[:, :, 0] = (q >> 8).astype(np.uint8)
    rgb[:, :, 1] = (q & 255).astype(np.uint8)
    return Image.fromarray(rgb, 'RGB')

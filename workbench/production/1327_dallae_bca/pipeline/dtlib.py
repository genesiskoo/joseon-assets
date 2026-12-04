import numpy as np
from PIL import Image, ImageFilter
def detail_transfer(orig, svr, sigma=3.0):
    base = np.asarray(orig.resize(svr.size, Image.BICUBIC).convert("YCbCr"), np.float32)
    sy = np.asarray(svr.convert("YCbCr"), np.float32)[..., 0]
    sb = np.asarray(svr.convert("YCbCr").getchannel(0).filter(ImageFilter.GaussianBlur(sigma)), np.float32)
    by = np.asarray(Image.fromarray(base[..., 0].astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma)), np.float32)
    out = base.copy(); out[..., 0] = np.clip(by + (sy - sb), 0, 255)
    return Image.fromarray(out.astype(np.uint8), "YCbCr").convert("RGB")

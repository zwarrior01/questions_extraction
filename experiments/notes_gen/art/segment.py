"""Exact part silhouettes in a picture with Segment Anything (MobileSAM, ONNX on the CPU).

The model (Apache-2.0, vietanhdev/segment-anything-onnx-models: mobile_sam_20230629) lives outside the repo in
%LOCALAPPDATA%/qx-models/mobile_sam (env QX_SAM_DIR to override).

    seg = Segmenter('picture.webp')
    mask = seg.mask(pos=[[x, y], ...], neg=[[x, y], ...], box=[x0, y0, x1, y1])   # bool array, picture px
"""
import os
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

SAM_DIR = Path(os.getenv('QX_SAM_DIR') or Path(os.getenv('LOCALAPPDATA', Path.home())) / 'qx-models' / 'mobile_sam')


class Segmenter:
    def __init__(self, image, canvas=(682, 1024)):
        # this export expects the picture scaled to fit a fixed 682 x 1024 canvas (top-left), as AnyLabeling does
        im = Image.open(image).convert('RGB') if not isinstance(image, Image.Image) else image.convert('RGB')
        self.size = im.size
        H, W = canvas
        self.k = min(W / im.width, H / im.height)
        w, h = round(im.width * self.k), round(im.height * self.k)
        x = np.zeros((H, W, 3), np.float32)
        x[:h, :w] = np.asarray(im.resize((w, h), Image.BILINEAR), dtype=np.float32)
        opt = ort.SessionOptions(); opt.log_severity_level = 3
        enc = ort.InferenceSession(str(SAM_DIR / 'mobile_sam.encoder.onnx'), opt, providers=['CPUExecutionProvider'])
        self.dec = ort.InferenceSession(str(SAM_DIR / 'sam_vit_h_4b8939.decoder.onnx'), opt, providers=['CPUExecutionProvider'])
        self.emb = enc.run(None, {'input_image': x})[0]
        self.hw, self.wh = (H, W), (w, h)

    def mask(self, pos=(), neg=(), box=None):
        pts, lab = [], []
        for p in pos: pts.append(p); lab.append(1)
        for p in neg: pts.append(p); lab.append(0)
        if box: pts += [box[:2], box[2:]]; lab += [2, 3]
        else: pts.append([0, 0]); lab.append(-1)                       # padding point when there is no box
        c = (np.array(pts, dtype=np.float32) * self.k)[None]
        out = self.dec.run(None, {'image_embeddings': self.emb, 'point_coords': c, 'point_labels': np.array(lab, dtype=np.float32)[None],
                                  'mask_input': np.zeros((1, 1, 256, 256), np.float32), 'has_mask_input': np.zeros(1, np.float32),
                                  'orig_im_size': np.array(self.hw, dtype=np.float32)})
        m, iou = out[0][0], out[1][0]
        best = m[int(np.argmax(iou))] if m.ndim == 3 else m
        best = best[:self.wh[1], :self.wh[0]]                           # the picture's part of the canvas
        img = Image.fromarray(((best > 0) * 255).astype(np.uint8)).resize(self.size, Image.BILINEAR)
        return np.asarray(img) > 127

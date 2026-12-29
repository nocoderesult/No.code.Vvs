"""SAM 2.1 (Apache 2.0) prin ONNX: decupează un obiect după puncte puse pe el"""
import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import cv2, numpy as np, onnxruntime as ort
P = BAZA + 'sam/'
class Sam:
    def __init__(s, fire=2):
        o = ort.SessionOptions(); o.intra_op_num_threads = fire; s.e = ort.InferenceSession(P + 'vision_encoder.onnx', o, providers=['CPUExecutionProvider']); s.d = ort.InferenceSession(P + 'prompt_encoder_mask_decoder.onnx', o, providers=['CPUExecutionProvider'])
    def vede(s, im):  # BGR 8 biți
        s.h, s.w = im.shape[:2]; x = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255; x = (x - [.485, .456, .406]) / [.229, .224, .225]
        s.emb = {f'image_embeddings.{i}': v for i, v in enumerate(s.e.run(None, {'pixel_values': x.astype(np.float32).transpose(2, 0, 1)[None]}))}; return s
    def cauta(s, plus, minus=(), cutie=None, care=None):
        """puncte în pixeli; întoarce (logit la mărimea imaginii, scor)"""
        p = np.array(list(plus) + list(minus), np.float32).reshape(-1, 2) * [1024 / s.w, 1024 / s.h]; l = [1] * len(plus) + [0] * len(minus); b = np.zeros((1, 0, 4), np.float32) if cutie is None else (np.array(cutie, np.float32) * [1024 / s.w, 1024 / s.h] * 2).reshape(1, 1, 4) if 0 else (np.array(cutie, np.float32).reshape(2, 2) * [1024 / s.w, 1024 / s.h]).reshape(1, 1, 4).astype(np.float32)
        r = s.d.run(None, {**s.emb, 'input_points': p[None, None].astype(np.float32), 'input_labels': np.array(l, np.int64)[None, None], 'input_boxes': b}); sc = r[0][0, 0]; k = int(np.argmax(sc)) if care is None else care
        return cv2.resize(r[1][0, 0, k], (s.w, s.h), interpolation=cv2.INTER_CUBIC), float(sc[k])

import json
from pathlib import Path
import cv2
import numpy as np

class Classificador:
    def __init__(self, pasta_modelo, limiar=0.80):
        import keras
        pasta = Path(pasta_modelo)
        self.modelo = keras.models.load_model(pasta / "modelo.keras")
        self.classes = json.loads((pasta / "classes.json").read_text(encoding="utf-8"))
        self.tamanho = self.modelo.input_shape[1]
        self.limiar = limiar

    def prever(self, recortes_bgr):
        lote = np.stack([
            cv2.cvtColor(cv2.resize(r, (self.tamanho, self.tamanho)), cv2.COLOR_BGR2RGB)
            for r in recortes_bgr
        ]).astype("float32")
        prob = self.modelo.predict(lote, verbose=0)
        idx = prob.argmax(axis=1)
        conf = prob.max(axis=1)
        self.palpites = [self.classes[i] for i in idx]
        rotulos = [self.classes[i] if c >= self.limiar else None for i, c in zip(idx, conf)]
        return rotulos, [float(c) for c in conf]

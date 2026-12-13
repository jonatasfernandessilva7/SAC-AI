"""Classificador BERT (Conforme=1 / Não conforme=0). Se não houver modelo treinado, retorna None."""
from pathlib import Path
MODEL_DIR = Path(__file__).resolve().parent.parent / "train" / "models" / "bert-sac"
_cache = {}

def available(): return MODEL_DIR.exists()

def predict_conforme(text: str, max_len=512, stride=256):
    """Probabilidade média de 'Conforme' sobre janelas do texto (relatórios são longos)."""
    if not available(): return None
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    if "m" not in _cache:
        _cache["t"] = AutoTokenizer.from_pretrained(MODEL_DIR)
        _cache["m"] = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR).eval()
    tok, mdl = _cache["t"], _cache["m"]
    enc = tok(text, truncation=True, max_length=max_len, stride=stride,
              return_overflowing_tokens=True, padding=True, return_tensors="pt")
    enc.pop("overflow_to_sample_mapping", None)
    with torch.no_grad():
        probs = torch.softmax(mdl(**enc).logits, dim=-1)[:, 1]
    return float(probs.mean())

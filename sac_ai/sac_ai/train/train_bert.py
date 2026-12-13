"""Fine-tuning do BERTimbau para classificação Conforme/Não conforme. Uso: python train/train_bert.py"""
from pathlib import Path
from inspect import signature

import pandas as pd, numpy as np
from datasets import Dataset
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments

NAME = "neuralmind/bert-base-portuguese-cased"
OUTPUT_DIR = Path(__file__).resolve().parent / "models"
DATA_PATH = Path(__file__).resolve().parent / "data" / "train.csv"
df = pd.read_csv(DATA_PATH)
df = df.dropna(subset=["text", "label"]).copy()
df["text"] = df["text"].astype(str)
ds = Dataset.from_pandas(df).train_test_split(test_size=0.2, seed=42)
tok = AutoTokenizer.from_pretrained(NAME, local_files_only=True)
ds = ds.map(lambda b: tok(b["text"], truncation=True, max_length=256), batched=True)
model = AutoModelForSequenceClassification.from_pretrained(NAME, num_labels=2)

def metrics(ev):
    pred = np.argmax(ev.predictions, axis=1)
    p, r, f, _ = precision_recall_fscore_support(ev.label_ids, pred, average="binary")
    return dict(accuracy=accuracy_score(ev.label_ids, pred), precision=p, recall=r, f1=f)

args = TrainingArguments(str(OUTPUT_DIR / "runs"), num_train_epochs=3, per_device_train_batch_size=16, learning_rate=2e-5,
                         eval_strategy="epoch", save_strategy="no", report_to="none")
processing_arg = "processing_class" if "processing_class" in signature(Trainer.__init__).parameters else "tokenizer"
tr = Trainer(model=model, args=args, train_dataset=ds["train"], eval_dataset=ds["test"],
             compute_metrics=metrics, **{processing_arg: tok})
tr.train(); print(tr.evaluate())   # preencha a Tabela II do artigo com estes valores
tr.save_model(OUTPUT_DIR / "bert-sac"); tok.save_pretrained(OUTPUT_DIR / "bert-sac")

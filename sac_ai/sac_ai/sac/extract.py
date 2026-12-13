"""Extração de texto do PDF e identificação do CNPJ."""
import re, pdfplumber

CNPJ_RE = re.compile(r"\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}")

def pdf_to_text(file) -> str:
    out = []
    with pdfplumber.open(file) as pdf:
        for p in pdf.pages:
            out.append(p.extract_text() or "")
    return re.sub(r"[ \t]+", " ", "\n".join(out)).strip()

def digits(c: str) -> str:
    return re.sub(r"\D", "", c or "")

def valid_cnpj(c: str) -> bool:
    c = digits(c)
    if len(c) != 14 or len(set(c)) == 1:
        return False
    def dv(n, w):
        s = sum(int(a) * b for a, b in zip(n, w)); r = s % 11
        return "0" if r < 2 else str(11 - r)
    w1 = [5,4,3,2,9,8,7,6,5,4,3,2]; w2 = [6] + w1
    return c[12] == dv(c[:12], w1) and c[13] == dv(c[:13], w2)

def find_cnpj(text: str):
    for m in CNPJ_RE.findall(text):
        if valid_cnpj(m):
            return fmt_cnpj(m)
    return None

def fmt_cnpj(c: str) -> str:
    c = digits(c)
    return f"{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}" if len(c) == 14 else c

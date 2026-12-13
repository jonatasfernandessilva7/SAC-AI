"""Cruzamento com bases públicas. Coloque os CSVs em data/ (coluna 'cnpj').
 - data/embargos_ibama.csv : dados abertos do IBAMA (áreas embargadas) – colunas: cnpj, [descricao]
 - data/lista_suja_mte.csv : Cadastro de Empregadores (MTE)            – colunas: cnpj, [ano]
Atualize os arquivos periodicamente (limitação citada no artigo: atualização das bases)."""
from pathlib import Path
import pandas as pd
from .extract import digits

DATA = Path(__file__).resolve().parent.parent / "data"

def _load(name):
    p = DATA / name
    if not p.exists():
        return None
    df = pd.read_csv(p, dtype=str).fillna("")
    df["_c"] = df["cnpj"].map(digits)
    return df

def lookup(cnpj: str):
    """Retorna dict: {ibama: (bool|None, info), mte: (bool|None, info)}; None = base indisponível."""
    c = digits(cnpj); out = {}
    for key, f in (("ibama", "embargos_ibama.csv"), ("mte", "lista_suja_mte.csv")):
        df = _load(f)
        if df is None:
            out[key] = (None, "base não encontrada"); continue
        # CNPJ completo ou raiz (8 dígitos) para pegar filiais
        m = df[(df["_c"] == c) | (df["_c"].str[:8] == c[:8])] if len(c) == 14 else df.iloc[0:0]
        out[key] = (len(m) > 0, f"({len(m)} registro(s))" if len(m) else "")
    return out

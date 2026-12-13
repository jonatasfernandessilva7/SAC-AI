"""Conformidade (tabelas GRSAC), greenwashing e score de maturidade."""
import re
from dataclasses import dataclass, field

# Tabelas da IN BCB 153 / Res. BCB 139: GVR obrigatória p/ todos; EST e GER p/ S1 e S2;
# MEM e OPO facultativas.
TABLES = {
    "GVR": dict(nome="Governança de riscos SAC", req={"S1","S2","S3","S4","S5"},
                pat=r"\bGVR\b|governan[çc]a (dos |de )?riscos"),
    "EST": dict(nome="Estratégia e impactos nos negócios", req={"S1","S2"},
                pat=r"\bEST\b|estrat[ée]gia"),
    "GER": dict(nome="Gerenciamento de riscos SAC", req={"S1","S2"},
                pat=r"\bGER\b|gerenciamento de riscos"),
    "MEM": dict(nome="Métricas e indicadores", req=set(), pat=r"\bMEM\b|indicadores|m[ée]tricas"),
    "OPO": dict(nome="Oportunidades de negócios SAC", req=set(), pat=r"\bOPO\b|oportunidades"),
}
MISSING_PENALTY = {"EST": 20, "GVR": 15, "GER": 15}

GREENWASH = [
    ("vago", r"eco-?friendly|ecol[óo]gic[oa]s?|sustent[áa]vel por natureza|verde\b", "Termo vago ou exagerado sem comprovação", 5),
    ("absoluto", r"energia limpa|100% (verde|sustent[áa]vel)|carbono zero|neutro em carbono|zero impacto", "Alegação absoluta sem metodologia ou certificação", 5),
    ("oximoro", r"minera[çc][ãa]o verde|petr[óo]leo verde|desmatamento sustent[áa]vel", "Expressão contraditória", 5),
    ("voluntario", r"(por )?iniciativa (pr[óo]pria|volunt[áa]ria)|compromisso volunt[áa]rio|vai al[ée]m da lei", "Possível obrigação legal apresentada como voluntária", 5),
]
EVIDENCE = r"certifica[çc][ãa]o|auditad[oa]|verificad[oa] por|ISO ?14001|GHG Protocol|metodologia|SBTi"
NEGATIVE = r"multa|embargo|autua[çc][ãa]o|condena[çc][ãa]o|acidente|vazamento|passivo"

LEVELS = [(30,"Nível 1 – Não conforme"),(50,"Nível 2 – Baixo"),(70,"Nível 3 – Médio"),
          (85,"Nível 4 – Alto"),(100.1,"Nível 5 – Excelência")]

def level(score: float):
    for i,(lim,name) in enumerate(LEVELS, start=1):
        if score < lim: return i, name

@dataclass
class Result:
    score: float = 100
    penalties: list = field(default_factory=list)   # (descrição, pontos)
    tables: list = field(default_factory=list)      # (sigla, nome, presente, obrigatória)
    greenwash: list = field(default_factory=list)   # (trecho, motivo)
    recs: list = field(default_factory=list)
    nivel: int = 1
    nivel_nome: str = ""

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n", text) if len(s.strip()) > 15]

def analyze(text, segmento="S1", embargo_ibama=False, lista_suja_mte=False,
            ibama_info="", mte_info="", p_conforme=None) -> Result:
    r = Result()
    for sig, t in TABLES.items():
        present = bool(re.search(t["pat"], text, re.I))
        must = segmento in t["req"]
        r.tables.append((sig, t["nome"], present, must))
        if must and not present:
            pts = MISSING_PENALTY.get(sig, 10)
            r.penalties.append((f"Ausência da Tabela {sig} (obrigatória para {segmento})", pts))
            r.recs.append(f"Incluir a Tabela {sig} ({t['nome']}) conforme Res. BCB 139 e IN BCB 153.")
    has_evidence = bool(re.search(EVIDENCE, text, re.I))
    total_gw = 0
    for _, pat, motivo, pts in GREENWASH:
        hits = [s for s in sentences(text) if re.search(pat, s, re.I)]
        if hits:
            for h in hits[:3]:
                r.greenwash.append((h, motivo))
            if not has_evidence or _ == "oximoro":
                add = min(pts, 15 - total_gw)
                if add > 0:
                    total_gw += add
                    r.penalties.append((f"Greenwashing: {motivo}", add))
    if r.greenwash:
        r.recs.append("Sustentar alegações ambientais com metodologia, certificação externa e dados auditáveis.")
    if len(text) > 1500 and not re.search(NEGATIVE, text, re.I):
        r.recs.append("Revisar possível omissão de informações negativas (multas, embargos, autuações).")
    if embargo_ibama:
        r.penalties.append((f"CNPJ com embargo ambiental ativo (IBAMA) {ibama_info}".strip(), 30))
        r.recs.append("Regularizar o embargo ambiental e apresentar plano de adequação.")
    if lista_suja_mte:
        r.penalties.append((f"CNPJ no cadastro de empregadores do MTE {mte_info}".strip(), 30))
        r.recs.append("Regularizar pendências trabalhistas e revisar a cadeia de fornecedores.")
    if p_conforme is not None and p_conforme < 0.5:
        r.penalties.append((f"Modelo BERT classificou como não conforme (p={p_conforme:.0%})", 10))
    r.score = max(0.0, 100 - sum(p for _, p in r.penalties))
    r.nivel, r.nivel_nome = level(r.score)
    return r

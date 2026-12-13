"""Gera dataset sintético anotado (1=Conforme, 0=Não conforme) a partir de trechos-semente.
Nota: GANs de texto são instáveis com poucos dados; aqui usamos geração por templates + perturbações
(remoção de tabelas, injeção de greenwashing, omissão de negativos). Substitua por seus
relatórios reais anotados (data/reais.csv com colunas text,label) para melhorar o modelo."""
import random, pandas as pd
from pathlib import Path
random.seed(42)
SECOES = {
 "GVR": ["Tabela GVR: o conselho de administração e a diretoria supervisionam os riscos SAC por meio do comitê de riscos e do CRO.",
         "Governança de riscos: a diretoria avalia trimestralmente a exposição a riscos sociais, ambientais e climáticos."],
 "EST": ["Tabela EST: a estratégia considera impactos dos riscos climáticos de transição e físicos nos negócios e no capital.",
         "Estratégia: cenários climáticos orientam a alocação de crédito e o apetite a risco."],
 "GER": ["Tabela GER: processos de identificação, mensuração, monitoramento, reporte e mitigação dos riscos SAC.",
         "Gerenciamento de riscos: a classificação de risco SAC integra a análise de crédito de clientes."],
 "MEM": ["Tabela MEM: indicadores de exposição em carteira e emissões financiadas, verificados por auditoria independente.",
         "Métricas: exposição a setores sensíveis medida conforme GHG Protocol."]}
GW = ["Nossa carteira financia mineração verde e energia limpa.", "Todas as operações são 100% sustentáveis e eco-friendly.",
      "Por iniciativa própria, cumprimos o licenciamento ambiental.", "Somos carbono zero em toda a cadeia."]
NEG = ["Em 2023 recebemos uma multa ambiental, já regularizada.", "Há um processo de embargo em curso sobre um cliente da carteira."]

def make(label):
    keys = list(SECOES)
    if label == 1:
        keep = ["GVR", "EST", "GER"] + random.sample(["MEM"], random.randint(0, 1))
        parts = [random.choice(SECOES[k]) for k in keep]
        if random.random() < .6: parts.append(random.choice(NEG))
    else:
        keep = random.sample(keys, random.randint(1, 3))
        parts = [random.choice(SECOES[k]) for k in keep]
        parts += random.sample(GW, random.randint(0, 3))
        if "EST" in keep and random.random() < .5: parts = [p for p in parts if "EST" not in p]
    random.shuffle(parts)
    return " ".join(parts)

rows = [(make(l), l) for l in [1, 0] * 600]
df = pd.DataFrame(rows, columns=["text", "label"])
real = Path("data/reais.csv")
if real.exists(): df = pd.concat([df, pd.read_csv(real)], ignore_index=True)
Path("data").mkdir(exist_ok=True); df.sample(frac=1, random_state=1).to_csv("data/train.csv", index=False)
print(len(df), "exemplos →data/train.csv")

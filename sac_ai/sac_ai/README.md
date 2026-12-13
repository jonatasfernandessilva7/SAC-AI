# Sistema de Análise de Conformidade SAC (GRSAC)

Fluxo: PDF → texto + CNPJ → cruzamento IBAMA/MTE → regras (tabelas, greenwashing) → BERT (opcional) → score → dashboard + laudo PDF.

Veja o [diagrama do funcionamento e do cálculo de pontuação](DIAGRAMA.md).

## Rodar
```
pip install -r requirements.txt
streamlit run app.py
```
Funciona sem BERT (regras + score). Para ativar o BERT:
```
python train/make_dataset.py   # gera data/train.csv (sintético + data/reais.csv se existir)
python train/train_bert.py     # salva em train/models/bert-sac e imprime acurácia/precision/recall/F1
```
## Dados externos
Substitua `data/embargos_ibama.csv` e `data/lista_suja_mte.csv` pelas bases oficiais (dados abertos IBAMA e Cadastro de Empregadores/MTE), com coluna `cnpj`. Os arquivos de exemplo são fictícios.

## Score
`Score = 100 − Σ penalidades`: EST ausente −20; GVR/GER ausentes −15 (S1/S2 exigem EST e GER); greenwashing até −15; embargo IBAMA −30; lista suja MTE −30; BERT não conforme −10. Níveis: 0–30, 30–50, 50–70, 70–85, 85–100.

## Limites
O dataset sintético por templates valida o pipeline, mas as métricas só são confiáveis com relatórios reais anotados. Texto de PDFs escaneados exige OCR.

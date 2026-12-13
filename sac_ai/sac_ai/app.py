import streamlit as st, plotly.graph_objects as go
from sac import extract, rules, external, model, report

st.set_page_config(page_title="Analisador SAC", page_icon="🌿", layout="wide")
COLORS = ["#c62828", "#ef7d00", "#d9b600", "#6aa84f", "#1e5a2e"]

def gauge(score, nivel):
    steps = [dict(range=r, color=c) for r, c in zip([[0,30],[30,50],[50,70],[70,85],[85,100]], COLORS)]
    f = go.Figure(go.Indicator(mode="gauge+number", value=score, number={"suffix": "/100"},
        gauge=dict(axis=dict(range=[0,100]), bar=dict(color="#16221b", thickness=.25), steps=steps)))
    f.update_layout(height=300, margin=dict(t=30, b=0, l=20, r=20)); return f

st.title("🌿 Sistema de Análise de Conformidade SAC")
st.caption("Riscos Sociais, Ambientais e Climáticos · Res. CMN 4.943/4.945 · Res. BCB 139/151 · IN BCB 153")

with st.sidebar:
    st.header("Entrada")
    up = st.file_uploader("PDF do relatório GRSAC", type="pdf")
    seg = st.selectbox("Segmento da instituição", ["S1","S2","S3","S4","S5"])
    cnpj_manual = st.text_input("CNPJ (se não for detectado)")
    use_bert = st.toggle("Usar modelo BERT", value=model.available(), disabled=not model.available(),
                         help="Requer modelo treinado em models/bert-sac (veja train/)")
    st.divider()
    st.caption("Overrides manuais das consultas externas")
    ov_ib = st.checkbox("Forçar: embargo IBAMA ativo"); ov_mt = st.checkbox("Forçar: lista suja MTE")
    go_btn = st.button("Analisar", type="primary", use_container_width=True, disabled=up is None)

if up is None:
    st.info("Envie o PDF de um relatório GRSAC na barra lateral para iniciar.")
    st.stop()
if not go_btn and "res" not in st.session_state:
    st.stop()

if go_btn:
    with st.status("Analisando…", expanded=True) as stt:
        st.write("1/4 Extraindo texto e CNPJ")
        text = extract.pdf_to_text(up)
        cnpj = extract.find_cnpj(text) or (extract.fmt_cnpj(cnpj_manual) if extract.valid_cnpj(cnpj_manual) else None)
        st.write("2/4 Consultando bases IBAMA / MTE")
        ext = external.lookup(cnpj) if cnpj else {"ibama": (None, "sem CNPJ"), "mte": (None, "sem CNPJ")}
        st.write("3/4 Classificando com BERT" if use_bert else "3/4 BERT desativado")
        p = model.predict_conforme(text) if use_bert else None
        st.write("4/4 Calculando score")
        res = rules.analyze(text, seg, bool(ext["ibama"][0]) or ov_ib, bool(ext["mte"][0]) or ov_mt,
                            ext["ibama"][1], ext["mte"][1], p)
        st.session_state.update(res=res, cnpj=cnpj, ext=ext, p=p, seg=seg, chars=len(text))
        stt.update(label="Análise concluída", state="complete", expanded=False)

res, cnpj, ext, p = (st.session_state[k] for k in ("res","cnpj","ext","p"))
if not cnpj: st.warning("CNPJ não encontrado no PDF. Informe-o na barra lateral e analise de novo para cruzar IBAMA/MTE.")

c1, c2 = st.columns([1, 1.3])
with c1:
    st.plotly_chart(gauge(res.score, res.nivel), use_container_width=True)
    st.subheader(res.nivel_nome)
    st.caption(f"CNPJ: {cnpj or 'não informado'} · Segmento {st.session_state['seg']}")
    if p is not None: st.metric("Prob. de conformidade (BERT)", f"{p:.0%}")
    for k, lab in (("ibama","IBAMA"),("mte","MTE")):
        v, info = ext[k]; st.write(f"**{lab}:** " + ("⚠️ registro encontrado " + info if v else "sem registro" if v is False else f"⚪ {info}"))
with c2:
    t1, t2, t3, t4 = st.tabs(["Penalidades","Tabelas GRSAC","Greenwashing","Recomendações"])
    with t1:
        for d, pts in res.penalties: st.error(f"**−{pts}** · {d}")
        if not res.penalties: st.success("Nenhuma penalidade.")
        st.caption("Score = 100 − Σ penalidades")
    with t2:
        for s, n, ok, must in res.tables:
            st.write(("✅" if ok else "❌" if must else "➖") + f" **{s}** · {n} " + ("(obrigatória)" if must else "(facultativa)"))
    with t3:
        for t, m in res.greenwash: st.warning(f"**{m}**\n\n“{t}”")
        if not res.greenwash: st.success("Nenhum sinal encontrado.")
    with t4:
        nxt = f"Para atingir o Nível {res.nivel+1}:" if res.nivel < 5 else "Mantenha a excelência:"
        st.write(nxt)
        for r in res.recs: st.markdown(f"- {r}")

st.download_button("⬇️ Baixar laudo (PDF)", report.build_pdf(res, cnpj, st.session_state["seg"]),
                   "laudo_sac.pdf", "application/pdf")
st.caption("Ferramenta de apoio à decisão; não substitui a revisão humana.")

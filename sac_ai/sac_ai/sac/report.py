from fpdf import FPDF

def _s(text):
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    return text

def _write_item(pdf, text):
    width = pdf.w - pdf.l_margin - pdf.r_margin
    pdf.multi_cell(width, 5.5, _s(text), ln=1)

def build_pdf(res, cnpj, segmento) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(True, 15)

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, _s("RELATÓRIO DE CONFORMIDADE SAC"), ln=1)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, _s("Documento gerado automaticamente para apoio à análise administrativa"), ln=1)

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, _s("1. Identificação"), ln=1)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, _s(f"CNPJ: {cnpj or 'Não informado'}"), ln=1)
    pdf.cell(0, 6, _s(f"Segmento: {segmento}"), ln=1)

    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, _s("2. Resultado da análise"), ln=1)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, _s(f"Pontuação: {res.score:.1f} de 100"), ln=1)
    pdf.cell(0, 6, _s(f"Classificação: {res.nivel_nome}"), ln=1)

    sections = (
        ("3. Penalidades aplicadas", [f"{p} pontos - {d}" for d, p in res.penalties]),
        ("4. Verificação das tabelas", [f"{s} - {'presente' if ok else 'ausente'}" for s, _, ok, _ in res.tables]),
        ("5. Indícios de greenwashing", [f"{m}: {t[:140]}" for t, m in res.greenwash]),
        ("6. Recomendações", res.recs),
    )
    for title, rows in sections:
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, _s(title), ln=1)
        pdf.set_font("Helvetica", "", 10)
        for r in rows or ["Nenhum registro identificado."]:
            _write_item(pdf, r)

    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(
        pdf.w - pdf.l_margin - pdf.r_margin,
        4,
        _s("Este relatório é uma ferramenta de apoio à decisão e não substitui a revisão humana."),
        ln=1,
    )
    return bytes(pdf.output())

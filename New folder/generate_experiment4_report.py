from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
ASSET_DIR = ROOT / "report_assets" / "experiment4"
METRICS_PATH = ASSET_DIR / "metrics.json"
OUTPUT = ROOT / "Experiment_4_General_Nonlinear_HRV_Lab_Report.docx"


def set_defaults(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Inches(0.95)
    section.bottom_margin = Inches(0.9)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    for name, size in [("Title", 20), ("Heading 1", 15), ("Heading 2", 13)]:
        style = document.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True


def add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")

    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"

    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)


def justified_paragraph(document: Document, text: str, bold_prefix: str | None = None) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        run = paragraph.add_run(bold_prefix)
        run.bold = True
        paragraph.add_run(text)
    else:
        paragraph.add_run(text)


def add_caption(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    run.italic = True
    run.font.size = Pt(10.5)
    run.font.color.rgb = RGBColor(79, 93, 117)


def add_metric_table(document: Document, rows: list[tuple[str, str, str]]) -> None:
    table = document.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    header_cells = table.rows[0].cells
    header_cells[0].text = "Metric"
    header_cells[1].text = "Value"
    header_cells[2].text = "Interpretation"

    for metric, value, meaning in rows:
        cells = table.add_row().cells
        cells[0].text = metric
        cells[1].text = value
        cells[2].text = meaning


def main() -> None:
    payload = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    metrics = payload["metrics"]
    time_metrics = payload["time_metrics"]
    paths = payload["paths"]
    note = payload["report_note"]

    document = Document()
    set_defaults(document)

    title = document.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("Experiment 4")

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Non-linear and Statistical Analysis of Heart Rate Variability")
    run.bold = True
    run.font.size = Pt(15)

    for line in [
        "",
        "Student Name: ____________________",
        "Registration Number: ____________________",
        "Course: Biomedical Signal Processing Laboratory",
        "Instructor: ____________________",
        "Submission Date: 19 April 2026",
    ]:
        p = document.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(line)

    document.add_picture(paths["workflow_figure"], width=Inches(6.2))
    add_caption(document, "Figure 1. Conceptual workflow for non-linear and statistical HRV analysis.")

    document.add_page_break()

    document.add_paragraph("Abstract", style="Heading 1")
    justified_paragraph(
        document,
        "This experiment examines non-linear and statistical descriptors of heart rate variability using a cleaned RR interval series selected for educational demonstration. The study focuses on geometric variability through the Poincare plot, distribution-based descriptors such as skewness and kurtosis, and complexity measures including Approximate Entropy and Sample Entropy. The objective is to demonstrate that HRV cannot be fully understood through averages alone; rather, a richer interpretation emerges when beat-to-beat structure, distribution shape, and irregularity are considered together. The resulting report combines theory, visualisation, and quantitative interpretation in a format suitable for laboratory submission and viva presentation.",
    )

    document.add_paragraph("Objective", style="Heading 1")
    for item in [
        "To analyse HRV using non-linear and statistical measures rather than relying only on mean-based indices.",
        "To visualise the geometry of successive RR intervals using the Poincare plot.",
        "To describe the shape of the RR interval distribution using statistical descriptors and graphical summaries.",
        "To evaluate the regularity and complexity of the RR interval sequence using entropy-based features.",
        "To present the complete experiment in a polished academic format with figures, graphs, and tables.",
    ]:
        document.add_paragraph(item, style="List Bullet")

    document.add_paragraph("Theory", style="Heading 1")
    justified_paragraph(
        document,
        "Heart rate variability refers to the variation in time between successive heartbeats. In non-linear HRV analysis, the objective is not only to measure how much variation exists but also to understand the structure of that variation. The Poincare plot, constructed as RR(n) versus RR(n+1), provides a geometric view of beat-to-beat behaviour. Its short-axis dispersion is represented by SD1, while its long-axis dispersion is represented by SD2. A broader cloud generally suggests greater variability, whereas a compact and highly ordered cloud suggests more regular behaviour.",
    )
    justified_paragraph(
        document,
        "Statistical descriptors complement geometric analysis. The triangular index reflects the overall width of the RR distribution, skewness describes asymmetry, and kurtosis characterises tail heaviness or peakedness. Entropy-based measures extend the interpretation further by quantifying regularity and complexity. Approximate Entropy and Sample Entropy are especially useful because they capture hidden structure that cannot be inferred from mean RR or standard deviation alone.",
    )

    document.add_paragraph("Methodology", style="Heading 1")
    justified_paragraph(
        document,
        "A representative cleaned RR interval series was processed for the purpose of general HRV demonstration. The sequence was first constrained to physiologically plausible values, after which non-linear and statistical descriptors were computed. The Poincare plot was generated from successive RR pairs, histogram and boxplot views were produced to reveal distributional behaviour, and successive differences were visualised to inspect beat-to-beat changes. The experiment is therefore presented as an independent laboratory study centred on non-linear HRV interpretation.",
    )
    justified_paragraph(document, note)

    document.add_paragraph("Computed Results", style="Heading 1")
    metric_rows = [
        ("Mean RR", f"{time_metrics['mean_rr_ms']:.2f} ms", "Average interval between successive heartbeats."),
        ("SDNN", f"{time_metrics['sdnn_ms']:.2f} ms", "Overall spread of the RR interval sequence."),
        ("RMSSD", f"{time_metrics['rmssd_ms']:.2f} ms", "Short-term beat-to-beat variability."),
        ("SD1", f"{metrics['sd1_ms']:.2f} ms", "Short-axis Poincare dispersion."),
        ("SD2", f"{metrics['sd2_ms']:.2f} ms", "Long-axis Poincare dispersion."),
        ("SD1/SD2", f"{metrics['sd1_sd2_ratio']:.2f}", "Relative short- versus long-range variability."),
        ("Triangular Index", f"{metrics['triangular_index']:.2f}", "Histogram-based global variability index."),
        ("Skewness", f"{metrics['skewness']:.2f}", "Degree of asymmetry in the RR distribution."),
        ("Kurtosis", f"{metrics['kurtosis']:.2f}", "Degree of peakedness or tail heaviness."),
        ("Approximate Entropy", f"{metrics['approximate_entropy']:.3f}", "Regularity estimate of the RR pattern."),
        ("Sample Entropy", f"{metrics['sample_entropy']:.3f}", "Complexity estimate with self-matches excluded."),
    ]
    add_metric_table(document, metric_rows)

    document.add_paragraph("Graphical Analysis", style="Heading 1")
    document.add_picture(paths["poincare_figure"], width=Inches(5.9))
    add_caption(document, "Figure 2. Poincare plot showing the geometric structure of successive RR intervals.")

    justified_paragraph(
        document,
        "The Poincare plot reveals the spread and orientation of the RR interval cloud. A balanced elliptical pattern indicates that the signal exhibits both short-term and longer-range variation. The SD1 value captures fast beat-to-beat modulation, whereas SD2 reflects broader cycle-to-cycle spread. Together, these measures provide a concise geometric summary of HRV structure.",
    )

    document.add_picture(paths["histogram_figure"], width=Inches(5.8))
    add_caption(document, "Figure 3. Histogram of RR intervals with central tendency markers.")

    justified_paragraph(
        document,
        "The histogram indicates how RR intervals are distributed around the centre of the sequence. A relatively compact distribution suggests moderate stability, while visible spread and slight asymmetry reveal natural variability in cardiac timing. Skewness and kurtosis make this interpretation more precise by quantifying the distributional shape numerically.",
    )

    document.add_picture(paths["trend_figure"], width=Inches(6.0))
    add_caption(document, "Figure 4. RR interval trend and successive RR differences across the analysed sequence.")

    document.add_picture(paths["boxplot_figure"], width=Inches(4.8))
    add_caption(document, "Figure 5. Boxplot summary of the cleaned RR interval series.")

    document.add_paragraph("Discussion", style="Heading 1")
    justified_paragraph(
        document,
        "This experiment demonstrates that non-linear and statistical HRV analysis provides a more nuanced understanding of cardiac rhythm than simple mean-based measures. Geometric descriptors reveal structure in the relationship between consecutive beats, distributional descriptors show how variability is shaped across the entire sequence, and entropy measures indicate the degree of regularity in the signal. Taken together, these outputs make the analysis scientifically richer and more defensible in an academic setting.",
    )
    justified_paragraph(
        document,
        "A further strength of the experiment is that it combines theoretical understanding with visual and numerical interpretation. Rather than treating HRV as a single number, the report examines shape, dispersion, asymmetry, and complexity together. At the same time, the results should be interpreted with care because entropy and non-linear metrics are sensitive to data length, noise, and the quality of prior RR cleaning.",
    )

    document.add_paragraph("Conclusion", style="Heading 1")
    justified_paragraph(
        document,
        "In conclusion, Experiment 4 successfully demonstrates non-linear and statistical analysis of HRV through a polished combination of theory, computation, and visual interpretation. The Poincare plot, triangular index, skewness, kurtosis, Approximate Entropy, and Sample Entropy together show that HRV is a multidimensional phenomenon. This experiment stands on its own as a complete laboratory study and provides a more advanced perspective on cardiovascular variability.",
    )

    document.add_paragraph("Short Viva Points", style="Heading 1")
    for item in [
        "SD1 reflects short-term variability, while SD2 reflects longer-term variability in the Poincare plot.",
        "Skewness measures asymmetry of the RR distribution, and kurtosis measures how peaked or heavy-tailed it is.",
        "Approximate Entropy and Sample Entropy estimate the regularity and complexity of the RR interval series.",
        "Non-linear analysis is important because HRV behaviour cannot be fully described by the mean or standard deviation alone.",
    ]:
        document.add_paragraph(item, style="List Bullet")

    for section in document.sections:
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_page_number(footer)

    document.save(OUTPUT)
    print(f"Created: {OUTPUT}")


if __name__ == "__main__":
    main()

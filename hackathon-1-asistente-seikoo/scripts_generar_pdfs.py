"""Genera los PDFs de referencia normativa del mini-corpus RAG.

Crea dos guías resumidas (no son el texto oficial de las normas):
  - docs/NOM-036-1-STPS-2018-resumen.pdf
  - docs/NOM-035-STPS-2018-resumen.pdf

Uso:
    python scripts_generar_pdfs.py
"""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

DOCS = Path(__file__).resolve().parent / "docs"

NOM036 = [
    ("NOM-036-1-STPS-2018 — Guía resumida",
     "Factores de riesgo ergonómico. Parte 1: Manejo manual de cargas"),
    ("1. Objetivo",
     "Establecer los elementos para identificar, analizar, prevenir y controlar los "
     "factores de riesgo ergonómico derivados del manejo manual de cargas, a fin de "
     "prevenir alteraciones a la salud de los trabajadores."),
    ("2. Campo de aplicación",
     "Aplica en todos los centros de trabajo del territorio nacional donde se realice "
     "manejo manual de cargas: levantar, bajar, empujar, jalar, transportar y "
     "estibar materiales de forma manual."),
    ("3. Análisis de riesgo",
     "El patrón debe realizar el análisis de los puestos de trabajo donde se manejen "
     "cargas manualmente. La evaluación considera: la masa de la carga, la distancia "
     "horizontal y vertical, la frecuencia y duración de la tarea, el agarre, la "
     "torsión del tronco y las características del trabajador."),
    ("4. Límites de carga recomendados",
     "Como referencia general, la masa máxima recomendada para levantamiento manual "
     "en condiciones ideales es de 25 kg para hombres adultos y de 15 kg para "
     "mujeres adultas. Estos valores se reducen cuando hay torsión, agarre "
     "deficiente, levantamiento por encima de los hombros o alta frecuencia."),
    ("5. Medidas de prevención y control",
     "Priorizar las ayudas mecánicas (carretillas, grúas, transportadores). Cuando "
     "el manejo manual sea inevitable: capacitar en técnica segura de levantamiento, "
     "rotar al personal, limitar la frecuencia, mantener las cargas cerca del cuerpo "
     "y entre la altura de los nudillos y los hombros, y realizar pausas de "
     "recuperación."),
    ("6. Capacitación y vigilancia a la salud",
     "Capacitar a los trabajadores expuestos sobre los riesgos, la técnica de "
     "levantamiento y el uso de ayudas mecánicas. Registrar los resultados del "
     "análisis y dar seguimiento a los casos de trastornos musculoesqueléticos."),
    ("Nota",
     "Guía resumida con fines educativos, elaborada por Seikoo Consultoría. "
     "El texto oficial es la NOM-036-1-STPS-2018 publicada en el Diario Oficial "
     "de la Federación."),
]

NOM035 = [
    ("NOM-035-STPS-2018 — Guía resumida",
     "Factores de riesgo psicosocial en el trabajo. Identificación, análisis "
     "y prevención"),
    ("1. Objetivo",
     "Establecer los elementos para identificar, analizar y prevenir los factores "
     "de riesgo psicosocial, así como para promover un entorno organizacional "
     "favorable en los centros de trabajo."),
    ("2. Campo de aplicación",
     "Aplica en todos los centros de trabajo del territorio nacional, con "
     "obligaciones graduadas según el número de trabajadores: hasta 15, de 16 a "
     "50, y más de 50 trabajadores."),
    ("3. Factores de riesgo psicosocial",
     "Son las condiciones del ambiente laboral que pueden afectar la salud: "
     "cargas de trabajo excesivas, falta de control sobre el trabajo, jornadas "
     "superiores a las previstas, interferencia trabajo-familia, liderazgo "
     "negativo, relaciones negativas y violencia laboral."),
    ("4. Obligaciones del patrón",
     "Establecer y difundir una política de prevención de riesgos psicosociales, "
     "identificar y analizar los factores de riesgo con cuestionarios, adoptar "
     "medidas de prevención y control, practicar exámenes médicos y evaluaciones "
     "psicológicas a los trabajadores expuestos a violencia laboral o a "
     "acontecimientos traumáticos severos, y llevar registros."),
    ("5. Identificación y análisis",
     "La identificación se realiza con los cuestionarios de referencia de la norma "
     "(Guías I, II y III según el tamaño del centro de trabajo). Los resultados "
     "deben analizarse y conservarse, y las medidas adoptadas deben evaluarse."),
    ("6. Entorno organizacional favorable",
     "Promover el sentido de pertenencia, la formación para realizar las tareas, "
     "la definición precisa de responsabilidades, la participación proactiva, la "
     "comunicación, la distribución adecuada de cargas y la evaluación y el "
     "reconocimiento del desempeño."),
    ("Nota",
     "Guía resumida con fines educativos, elaborada por Seikoo Consultoría. "
     "El texto oficial es la NOM-035-STPS-2018 publicada en el Diario Oficial "
     "de la Federación."),
]


def build_pdf(path: Path, sections) -> None:
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Titulo", parent=styles["Title"], fontSize=18,
                                 spaceAfter=4)
    subtitle_style = ParagraphStyle("Subtitulo", parent=styles["Normal"],
                                    fontSize=11, textColor="#555555",
                                    spaceAfter=14)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13,
                        spaceBefore=12, spaceAfter=6)
    body = ParagraphStyle("Cuerpo", parent=styles["Normal"], fontSize=11,
                          leading=15, alignment=4, spaceAfter=6)
    doc = SimpleDocTemplate(str(path), pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm,
                            title=sections[0][0])
    story = [Paragraph(sections[0][0], title_style),
             Paragraph(sections[0][1], subtitle_style)]
    for heading, text in sections[1:]:
        story.append(Paragraph(heading, h2))
        story.append(Paragraph(text, body))
        story.append(Spacer(1, 2))
    doc.build(story)
    print(f"Generado: {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    DOCS.mkdir(parents=True, exist_ok=True)
    build_pdf(DOCS / "NOM-036-1-STPS-2018-resumen.pdf", NOM036)
    build_pdf(DOCS / "NOM-035-STPS-2018-resumen.pdf", NOM035)

"""Genera docs/guia-nom-036-1-seikoo.pdf
Guía breve de la NOM-036-1-STPS-2018 (factores de riesgo ergonómico)
para el Challenge 2 del curso DEV.F "IA Aplicada con Modelos Abiertos".
Ejecutar desde la raíz del proyecto:
    python scripts/crear_guia_pdf.py
"""

from pathlib import Path

from fpdf import FPDF

SALIDA = Path(__file__).resolve().parent.parent / "docs" / "guia-nom-036-1-seikoo.pdf"


class GuiaPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(30, 90, 160)
        self.cell(0, 6, "SEIKOO CONSULTORÍA  |  Seguridad y Salud en el Trabajo", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(30, 90, 160)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"Página {self.page_no()}/{{nb}}", align="C")

    def titulo(self, texto):
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(20, 60, 120)
        self.multi_cell(0, 8, texto)
        self.ln(2)

    def subtitulo(self, texto):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(20, 60, 120)
        self.multi_cell(0, 7, texto)
        self.ln(1)

    def parrafo(self, texto):
        self.set_font("Helvetica", "", 10.5)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, texto)
        self.ln(2)

    def viñeta(self, texto):
        self.set_font("Helvetica", "", 10.5)
        self.set_text_color(30, 30, 30)
        self.set_x(15)
        self.multi_cell(0, 5.5, "-  " + texto)
        self.ln(1)


def main():
    pdf = GuiaPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    pdf.titulo("Guía breve de la NOM-036-1-STPS-2018")
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(30, 30, 30)
    pdf.multi_cell(0, 6, "Factores de riesgo ergonómico en el trabajo: identificación, análisis, prevención y control")
    pdf.ln(2)
    pdf.set_font("Helvetica", "I", 10)
    pdf.multi_cell(0, 5.5, "Seikoo Consultoria - Documento de trabajo para capacitacion interna. Diciembre de 2026.")
    pdf.ln(4)

    pdf.subtitulo("1. Objetivo y alcance")
    pdf.parrafo(
        "La NOM-036-1-STPS-2018 establece los elementos para identificar, analizar, prevenir y controlar "
        "los factores de riesgo ergonómico en los centros de trabajo que puedan alterar la salud de las "
        "personas trabajadoras. Aplica a todos los centros de trabajo del territorio nacional donde existan "
        "puestos con posturas forzadas, movimientos repetitivos o manejo manual de cargas."
    )
    pdf.parrafo(
        "El patrón debe contar con un programa de ergonomía que incluya el análisis de los puestos de trabajo, "
        "la identificación de los factores de riesgo y las medidas de prevención y control correspondientes."
    )

    pdf.subtitulo("2. Factores de riesgo ergonómico")
    pdf.parrafo(
        "Los factores de riesgo ergonómico son aquellos elementos del puesto de trabajo que, por su intensidad, "
        "frecuencia o duración, pueden producir trastornos musculoesqueléticos. Los principales son:"
    )
    pdf.viñeta("Posturas forzadas: posiciones del cuerpo que se apartan de la postura neutral de las articulaciones, "
               "como flexión del tronco mayor a 20 grados, brazos por encima de los hombros o cuclillas prolongadas.")
    pdf.viñeta("Movimientos repetitivos: ciclos de trabajo cortos con la misma secuencia de movimientos, por ejemplo "
               "más de 4 repeticiones por minuto en manos y muñecas durante más de 2 horas continuas.")
    pdf.viñeta("Manejo manual de cargas: levantar, bajar, empujar, jalar o transportar cargas. El límite recomendado "
               "para levantamiento ocasional es de 25 kg en hombres y 15 kg en mujeres; para levantamiento frecuente, "
               "15 kg y 10 kg respectivamente.")
    pdf.viñeta("Esfuerzo físico y vibración: aplicación de fuerza excesiva y exposición a vibración de cuerpo entero "
               "o de mano-brazo, que agravan el riesgo de lesiones.")
    pdf.viñeta("Factores organizacionales: ritmo de trabajo elevado, pausas insuficientes y turnos prolongados, que "
               "aumentan la exposición acumulada a los factores anteriores.")

    pdf.subtitulo("3. Método de evaluación")
    pdf.parrafo(
        "La evaluación se realiza puesto por puesto, en tres etapas. Primero, la identificación: se recorren las "
        "áreas de trabajo y se registran los puestos con posturas forzadas, movimientos repetitivos o manejo manual "
        "de cargas, con fotografías y video como evidencia."
    )
    pdf.parrafo(
        "Segundo, el análisis: se aplican herramientas de evaluación según el factor. Para posturas se usa el método "
        "REBA o RULA; para movimientos repetitivos, el método OCRA o la lista de verificación de la norma; para manejo "
        "manual de cargas, la ecuación de NIOSH o las tablas de la norma. Cada método asigna un nivel de riesgo: "
        "aceptable, moderado, alto o muy alto."
    )
    pdf.parrafo(
        "Tercero, la priorización: los puestos con nivel de riesgo alto o muy alto se atienden primero. El resultado "
        "se documenta en una matriz de riesgo por puesto, con el factor identificado, el nivel de riesgo y la medida "
        "de control propuesta."
    )

    pdf.subtitulo("4. Medidas de prevención y control")
    pdf.parrafo(
        "Las medidas se aplican en orden de jerarquía. Las medidas de ingeniería eliminan o reducen el riesgo en la "
        "fuente: rediseño del puesto, ajuste de alturas de trabajo, ayudas mecánicas para el manejo de cargas y "
        "herramientas ergonómicas."
    )
    pdf.parrafo(
        "Las medidas administrativas reducen la exposición: rotación de puestos, pausas activas de 10 minutos cada "
        "2 horas, y ajuste del ritmo de trabajo. Las medidas de capacitación incluyen la formación de las personas "
        "trabajadoras en posturas correctas y técnicas seguras de levantamiento."
    )
    pdf.parrafo(
        "Finalmente, el equipo de protección personal se usa solo como complemento. El programa de ergonomía debe "
        "revisarse al menos una vez al año y cada vez que cambien los procesos, las herramientas o la organización "
        "del trabajo. La vigilancia a la salud incluye exámenes médicos periódicos y el registro de síntomas "
        "musculoesqueléticos reportados por las personas trabajadoras."
    )

    pdf.subtitulo("5. Responsabilidades")
    pdf.viñeta("Patrón: realizar el análisis de riesgos, implementar las medidas de control, capacitar al personal "
               "y mantener los registros del programa de ergonomía.")
    pdf.viñeta("Personas trabajadoras: participar en la capacitación, usar las ayudas y herramientas proporcionadas, "
               "y reportar síntomas o condiciones de riesgo a su supervisor.")
    pdf.viñeta("Comisión de Seguridad e Higiene: verificar la aplicación de las medidas y dar seguimiento a los "
               "puestos con riesgo alto o muy alto.")

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(SALIDA))
    print(f"PDF generado: {SALIDA} ({SALIDA.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

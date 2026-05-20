import io

import streamlit as st

# Caja negra matemática
from engine import (
    calcular_descuentos_y_vr,
    optimizar_factoring,
    escenario_empirico_liquida_todas,
)


import matplotlib.pyplot as plt
import pandas as pd

# PDF (opcional con mejor formato)
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import inch

    _HAS_REPORTLAB = True
except Exception:
    _HAS_REPORTLAB = False


st.set_page_config(page_title="Optimizador de Factoring - PYMES", layout="wide")

# Helpers de formato

def _money(x: float) -> str:
    return f"${x:,.2f}"


st.title("📊 Optimización de Factoring mediante Programación Lineal")
st.markdown(
    "<span style='color:#000000'>### Proyecto de Matemáticas Financieras - Universidad ECCI</span>",
    unsafe_allow_html=True,
)
st.markdown(
    "<span style='color:#000000'>Desarrollado por: Joan González, Daniel Herrera y Edward Moreno</span>",
    unsafe_allow_html=True,
)
st.markdown("---")

with st.container():
    st.markdown(
        "<span style='color:#000000'>Fintech Edition • Exportación Excel/PDF • Visualización con escala</span>",
        unsafe_allow_html=True,
    )
    st.markdown("---")




# Estilo (suave) para look fintech
st.markdown(
    """
    <style>
      .main { background-color: #0b1220; color: #e8eefc; }
      .stButton button { border-radius: 12px; }

      /* Sidebar con texto blanco */
      section[data-testid='stSidebar'] { background-color: #0f1b33; }
      section[data-testid='stSidebar'] * { color: #ffffff !important; }

      /* Mantener contraste en textos HTML */
      .stMarkdown { color: #ffffff; }
    </style>
    """,
    unsafe_allow_html=True,
)



# 2. PANEL LATERAL: ENTRADA DE RESTRICCIONES
with st.sidebar:
    st.header("🎯 Parámetros del Sistema")

    st.caption("Ajusta la liquidez mínima requerida")
    presupuesto_minimo = st.slider(
        "Presupuesto mínimo requerido (Liquidez L)",
        min_value=0.0,
        max_value=200000000.0,
        value=70000000.0,
        step=1000000.0,
    )

    st.caption(f"Liquidez L: **{_money(presupuesto_minimo)}**")




# 3. DATOS DE LAS FACTURAS (Caso de estudio por defecto)
st.subheader("📝 Facturas Disponibles de la PYME")

datos_iniciales = {
    "Factura": ["F1", "F2", "F3"],
    "Valor Nominal (Vn)": [50000000.0, 30000000.0, 20000000.0],
    "Tasa Descuento Mensual (d)": [2.5, 2.0, 1.8],  # en porcentaje
    "Plazo en Meses (t)": [3, 2, 1],
}

df_facturas = pd.DataFrame(datos_iniciales)

# Permitir al usuario editar las facturas en tiempo real
_df_editado = st.data_editor(df_facturas, num_rows="dynamic")

# =====================================================
# VALIDACIONES EMPRESARIALES DEL SISTEMA
# =====================================================

# Eliminar filas completamente vacías
_df_editado = _df_editado.dropna(how="all")

# Verificar campos incompletos
columnas_obligatorias = [
    "Factura",
    "Valor Nominal (Vn)",
    "Tasa Descuento Mensual (d)",
    "Plazo en Meses (t)"
]

filas_incompletas = _df_editado[
    _df_editado[columnas_obligatorias].isnull().any(axis=1)
]

if not filas_incompletas.empty:

    facturas_error = filas_incompletas["Factura"].fillna("SIN NOMBRE").tolist()

    st.error(
        f"⚠️ Existen facturas con datos incompletos: {facturas_error}. "
        f"Complete todos los campos antes de continuar."
    )

    st.stop()

# Verificar facturas duplicadas
duplicadas = _df_editado[
    _df_editado["Factura"].duplicated()
]

if not duplicadas.empty:

    facturas_dup = duplicadas["Factura"].astype(str).tolist()

    st.error(
        f"❌ Facturas duplicadas detectadas: {facturas_dup}"
    )

    st.stop()

# Verificar valores negativos
if (_df_editado["Valor Nominal (Vn)"] < 0).any():

    st.error(
        "❌ No se permiten valores nominales negativos."
    )

    st.stop()

# Verificar tasas negativas
if (_df_editado["Tasa Descuento Mensual (d)"] < 0).any():

    st.error(
        "❌ No se permiten tasas de descuento negativas."
    )

    st.stop()

# Verificar plazos inválidos
if (_df_editado["Plazo en Meses (t)"] <= 0).any():

    st.error(
        "❌ El plazo en meses debe ser mayor que cero."
    )

    st.stop()

# =====================================================
# PROCESAMIENTO MATEMÁTICO
# =====================================================

_df_editado = calcular_descuentos_y_vr(_df_editado)

# ==========================================
# SEMÁFORO FINANCIERO
# ==========================================

def clasificar_riesgo(tasa):

    if tasa <= 2:
        return "🟢 Bajo Riesgo"

    elif tasa <= 3:
        return "🟡 Riesgo Medio"

    else:
        return "🔴 Alto Riesgo"


_df_editado["Semáforo Financiero"] = _df_editado[
    "Tasa Descuento Mensual (d)"
].apply(clasificar_riesgo)


st.dataframe(
    _df_editado[
        [
            "Factura",
            "Valor Nominal (Vn)",
            "Tasa Descuento Mensual (d)",
            "Plazo en Meses (t)",
            "Descuento ($)",
            "Valor Recibido (VR)",
            "Semáforo Financiero"
        ]
    ]
)

# 5. MOTOR DE OPTIMIZACIÓN (PuLP) - desde engine.py
if st.button("🚀 Ejecutar Optimización Matemática"):

    try:
        result = optimizar_factoring(_df_editado, presupuesto_minimo=presupuesto_minimo)
    except Exception as e:
        st.error(
            "❌ No hay una combinación de facturas que logre cubrir el presupuesto mínimo requerido con los datos ingresados."
        )
    else:
        st.success("✅ ¡Solución Óptima Encontrada con Éxito!")

        total_recibido = result.total_recibido
        total_costo = result.total_costo

        col1, col2, col3 = st.columns(3)
        col1.metric("Liquidez Total Obtenida", f"${total_recibido:,.2f}")
        col2.metric("Costo Financiero Total (Minimizado)", f"${total_costo:,.2f}")
        col3.metric("Presupuesto Mínimo Objetivo", f"${presupuesto_minimo:,.2f}")

        st.markdown("---")
        st.write("### 📌 Plan Estratégico de Liquidación Sugerido:")

        df_plan = result.df_plan
        st.dataframe(df_plan)

        st.write("### ⬇️ Exportar Plan Estratégico")

        # Excel
        excel_buffer = io.BytesIO()
        try:
            with pd.ExcelWriter(excel_buffer, engine="xlsxwriter") as writer:
                df_plan.to_excel(writer, index=False, sheet_name="Plan Estratégico")
        except ModuleNotFoundError:
            excel_buffer = io.BytesIO()
            try:
                with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                    df_plan.to_excel(writer, index=False, sheet_name="Plan Estratégico")
            except ModuleNotFoundError:
                excel_buffer = io.BytesIO()
                with pd.ExcelWriter(excel_buffer) as writer:
                    df_plan.to_excel(writer, index=False, sheet_name="Plan Estratégico")

        excel_bytes = excel_buffer.getvalue()

        st.download_button(
            label="Exportar a Excel (.xlsx)",
            data=excel_bytes,
            file_name="plan_estrategico_factoring.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        # PDF
        pdf_bytes = None
        if _HAS_REPORTLAB:
            pdf_buffer = io.BytesIO()
            c = canvas.Canvas(pdf_buffer, pagesize=letter)
            width, height = letter

            c.setFont("Helvetica-Bold", 14)
            c.drawString(
                1 * inch,
                height - 1 * inch,
                "Plan Estratégico de Liquidación Sugerido",
            )

            # Header
            headers = list(df_plan.columns)
            values = df_plan.values.tolist()

            c.setFont("Helvetica-Bold", 10)
            x_positions = [1 * inch, 2.8 * inch, 4.3 * inch, 5.8 * inch]
            y = height - 1.4 * inch

            for i, h in enumerate(headers):
                if i < len(x_positions):
                    c.drawString(x_positions[i], y, str(h))

            # Rows
            c.setFont("Helvetica", 9)
            y -= 0.25 * inch
            row_height = 0.22 * inch

            for row in values:
                for i in range(len(headers)):
                    if i < len(x_positions):
                        text = str(row[i])
                        c.drawString(x_positions[i], y, text[:28])
                y -= row_height

                if y < 0.9 * inch:
                    c.showPage()
                    c.setFont("Helvetica-Bold", 10)
                    y = height - 1.2 * inch
                    for i, h in enumerate(headers):
                        if i < len(x_positions):
                            c.drawString(x_positions[i], y, str(h))
                    c.setFont("Helvetica", 9)
                    y -= 0.25 * inch

            c.showPage()
            c.save()
            pdf_bytes = pdf_buffer.getvalue()

        if pdf_bytes is None:
            st.info("PDF: instale 'reportlab' para exportar con mejor formato.")
        else:
            st.download_button(
                label="Exportar a PDF (.pdf)",
                data=pdf_bytes,
                file_name="plan_estrategico_factoring.pdf",
                mime="application/pdf",
            )

        # 6. DIAGRAMAS / Visualizaciones
        st.write("### 📊 Validación Visual del Escenario Financiero")

        st.write("#### 📏 Escala de Cumplimiento (Liquidez vs Presupuesto)")
        ratio = total_recibido / presupuesto_minimo if presupuesto_minimo > 0 else 0

        label_rango = ""
        if ratio < 0.8:
            label_rango = "Bajo (faltan recursos)"
        elif ratio < 1.0:
            label_rango = "Cerca (casi cumple)"
        else:
            label_rango = "Cumple (o supera)"

        st.progress(min(1.0, ratio), text=f"{label_rango} — {ratio*100:.1f}%")

        fig_escala, ax_escala = plt.subplots(figsize=(8, 1.6))
        ax_escala.set_xlim(0, 1)
        ax_escala.set_ylim(0, 1)
        ax_escala.set_yticks([])
        ax_escala.set_xticks([0.0, 0.5, 0.8, 1.0])
        ax_escala.set_xticklabels(["0%", "50%", "80%", "100%"])
        ax_escala.set_title("Escala de Cumplimiento")

        ax_escala.axvspan(0.0, 0.8, color="#d9534f", alpha=0.25)
        ax_escala.axvspan(0.8, 1.0, color="#f0ad4e", alpha=0.25)
        ax_escala.axvline(min(1.0, ratio), color="#1f77b4", linewidth=2)

        st.pyplot(fig_escala, clear_figure=True)

        # Comparación Empírico vs Optimizado (costo de decisión)
        total_costo_empirico, total_recibido_empirico = escenario_empirico_liquida_todas(_df_editado)
        sobrecosto_financiero = total_costo_empirico - total_costo

        st.write("---")
        st.write("### 🧮 Escenario Empírico/Intuitivo (liquida todo) vs Optimizado")

        col_emp, col_opt, col_save = st.columns(3)
        col_emp.metric("Costo Empírico", _money(total_costo_empirico))
        col_opt.metric("Costo Optimizado", _money(total_costo))
        col_save.metric("Ahorro Neto", _money(sobrecosto_financiero))

        fig_bar, ax_bar = plt.subplots(figsize=(8, 4))
        categorias_costo = ["Costo Empírico", "Costo Optimizado"]
        valores_costo = [total_costo_empirico, total_costo]
        barras = ax_bar.bar(categorias_costo, valores_costo, color=["#d9534f", "#5bc0de"], width=0.5)
        ax_bar.set_ylabel("Costo Financiero (Descuentos) [$]")
        ax_bar.set_title("Costo de Decisión: Empírico vs Optimizado")

        for b in barras:
            y = b.get_height()
            ax_bar.text(b.get_x() + b.get_width() / 2.0, y, _money(y), ha="center", va="bottom", fontweight="bold")

        st.pyplot(fig_bar)

        # Gráfica existente (escala de cumplimiento)
        fig, ax = plt.subplots(figsize=(8, 4))
        categorias = ["Presupuesto Mínimo Requerido", "Liquidez Óptima Alcanzada"]
        valores = [presupuesto_minimo / 1e6, total_recibido / 1e6]


        colores = ["#A0A0A0", "#1f77b4"]
        bars = ax.bar(categorias, valores, color=colores, width=0.4)
        ax.set_ylabel("Liquidez Disponible ($ Millones)")
        ax.set_title("Presupuesto Mínimo vs. Liquidez Alcanzada")

        for bar in bars:
            yval = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                yval + 0.1,
                f"${yval:.2f}M",
                ha="center",
                va="bottom",
                fontweight="bold",
            )

        st.pyplot(fig)
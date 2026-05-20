# Factoring_Optimizer — Documentación del Proyecto

> App web desarrollada con **Streamlit** para optimizar una estrategia de **factoring** usando **Programación Lineal Entera (PuLP)**.

---

## 1) ¿Qué problema resuelve?
La PYME puede “descontar” (factorear) un subconjunto de facturas para obtener liquidez.

- Cada factura tiene un **valor nominal (Vn)**, una **tasa de descuento mensual (d)** y un **plazo (t)**.
- Si se factura, se paga un **descuento** y se recibe un **valor neto (VR)**.
- El objetivo es encontrar el subconjunto de facturas que:
  - **Cumpla** un **presupuesto mínimo** de liquidez (VR total ≥ presupuesto).
  - **Minimice el costo financiero** (suma de descuentos).

---

## 2) Estructura del proyecto

### `app.py` (Interfaz Streamlit)
Responsable de:
- Mostrar la UI (tema fintech, estilos, inputs, tablas).
- Calcular columnas derivadas (descuento y VR) a través de `engine.py`.
- Ejecutar la optimización al presionar un botón.
- Visualizar resultados con gráficas.
- Exportar el **plan** a **Excel** y **PDF**.

### `engine.py` (Caja negra matemática)
Responsable de:
- Calcular descuentos y VR.
- Resolver el modelo de optimización con PuLP.
- (Caso empírico) Calcular el escenario intuitivo de “liquidar todo”.

---

## 3) Flujo de funcionamiento (paso a paso)

### Paso 1 — Configuración de la página (UI)
- `st.set_page_config(...)` configura la app en modo **wide**.
- Se aplica un estilo oscuro “fintech” con CSS.
- Se renderizan los encabezados del proyecto (título, universidad e integrantes) y un bloque de branding.

### Paso 2 — Parámetro de entrada principal
- En la barra lateral se ajusta el **Presupuesto mínimo requerido (Liquidez L)**.
- Se usa un `st.slider` para modificar el valor sin recargar toda la app.

### Paso 3 — Tabla de facturas
- Se muestra una tabla editable con `st.data_editor` que contiene (por defecto):
  - `Factura`
  - `Valor Nominal (Vn)`
  - `Tasa Descuento Mensual (d)`
  - `Plazo en Meses (t)`

### Paso 4 — Cálculo financiero base (Descuento y VR)
La app llama a `calcular_descuentos_y_vr(df)` para crear:
- **Descuento ($)** = `Vn * (d/100) * t`
- **Valor Recibido (VR)** = `Vn - Descuento ($)`

La tabla resultante se muestra en pantalla.

### Paso 5 — Optimización con PuLP (decisión óptima)
Al presionar **“🚀 Ejecutar Optimización Matemática”**:

1. `optimizar_factoring(df_usuario, presupuesto_minimo)` arma el modelo:
   - Variables binarias: `x_i` = 1 si se factura la factura i, 0 en caso contrario.
2. Función objetivo:
   - **Minimizar** el total de descuentos.
3. Restricción:
   - **VR total** (suma de VR de facturas seleccionadas) debe ser **≥ presupuesto mínimo**.
4. Se resuelve con `PULP_CBC_CMD`.

Se reporta:
- `total_recibido` (liquidez obtenida)
- `total_costo` (costo financiero minimizado)
- el **plan** de facturas seleccionadas (`¿Descontar?`).

### Paso 6 — Escenarios y comparación
La app calcula también un escenario empírico/intuítivo:
- `escenario_empirico_liquida_todas(df)`
  - Si se liquida **todas** las facturas, el costo es la suma total de descuentos y la liquidez la suma total de VR.
- Se calcula y muestra el **ahorro neto**:
  - `sobrecosto_financiero = costo_empirico - costo_optimo`.

### Paso 7 — Diagramas de escala (visual)
Se incluye un módulo visual:
- **Barra de progreso** con rangos:
  - Bajo (<80%)
  - Cerca (80–99%)
  - Cumple (≥100%)
- **Mini-diagrama tipo escala** con marcas (0%, 50%, 80%, 100%).

Adicionalmente, se muestran dos gráficas con Matplotlib:
- Comparación de costo: **Empírico vs Optimizado**.
- Comparación de liquidez: **Presupuesto mínimo vs Liquidez óptima**.

---

## 4) Exportación de resultados

### Excel (.xlsx)
- Se usa `pd.ExcelWriter`.
- Intento preferente: `engine="xlsxwriter"`.
- Fallback si no está instalado:
  - `engine="openpyxl"`
  - Último fallback: engine por defecto de pandas.

### PDF (.pdf)
- La exportación a PDF es **opcional** mediante `reportlab`.
- Si `reportlab` no está disponible:
  - se informa al usuario para que lo instale.

---

## 5) Requisitos sugeridos (dependencias)
- `streamlit`
- `pandas`
- `pulp`
- `matplotlib`
- `reportlab` (opcional para PDF)
- `xlsxwriter` o `openpyxl` (opcional para Excel)

---

## 6) Checklist de estado
- [x] Revisar repositorio y archivo principal `app.py`.
- [x] Mejorar robustez de importaciones/fallbacks para exportación Excel/PDF.
- [x] Agregar diagrama de escala para comparar Liquidez alcanzada vs Presupuesto.
- [ ] Probar ejecución y exportaciones desde Streamlit.

> Nota: si deseas, puedo marcar esta última casilla como completada cuando confirmes que `streamlit run app.py` y los downloads funcionan en tu entorno.


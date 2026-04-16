# 🎂 Calendario de Cumpleaños - Hiberus Colombia

Genera un PDF con 12 páginas (una por mes) con los cumpleaños del equipo, en estilo corporativo Hiberus.

---

## 📁 Estructura del proyecto

```
proyecto_cumpleanos/
│
├── birthday_calendar.py   ← Script principal
├── requirements.txt       ← Librerías necesarias
├── README.md              ← Este archivo
└── Listado_para_cumpleaños_Tech_Colombia-Hiberus_abril_2026.xlsx  ← Tu Excel
```

---

## ⚙️ Instalación

### 1. Tener Python instalado
Descarga Python desde https://www.python.org/downloads/ (versión 3.9 o superior)

### 2. Abrir la terminal en VS Code
`Ctrl + ñ` (Windows) o `Ctrl + \`` (Mac)

### 3. Instalar las librerías
```bash
pip install -r requirements.txt
```

---

## ▶️ Uso

### 1. Pon el Excel en la misma carpeta que el script

### 2. Ejecuta el script
```bash
python birthday_calendar.py
```

### 3. El PDF se genera en la misma carpeta
```
Hiberus_Calendario_Cumpleanos_2026.pdf
```

---

## 🔄 Actualizar para el próximo año

1. Reemplaza el Excel con el nuevo listado del equipo
2. Cambia `EXCEL_PATH` en el script si el nombre del archivo cambió:
   ```python
   EXCEL_PATH = "Listado_nuevo_2027.xlsx"
   ```
3. Cambia `OUTPUT_PATH` si quieres otro nombre de salida:
   ```python
   OUTPUT_PATH = "Hiberus_Calendario_Cumpleanos_2027.pdf"
   ```
4. Vuelve a ejecutar: `python birthday_calendar.py`

---

## 🎨 Personalización

| Qué cambiar           | Dónde está en el script       |
|-----------------------|-------------------------------|
| Colores corporativos  | Sección `Colores corporativos` |
| Texto del footer      | Función `draw_page()` al final |
| Columnas del Excel    | Variables `COL_NOMBRE` y `COL_FECHA` |
| Nombre del mes        | Diccionario `MONTH_NAMES`     |

---

## 📦 Librerías usadas

| Librería     | Para qué sirve                        |
|--------------|---------------------------------------|
| `reportlab`  | Generar el PDF                        |
| `openpyxl`   | Leer el archivo Excel (.xlsx)         |

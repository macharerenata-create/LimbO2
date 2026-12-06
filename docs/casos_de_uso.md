# LimbO₂ — Casos de uso

**Actor principal:** profesional de salud (médico de emergencias, traumatólogo, cirujano
vascular, enfermería).
**Actor secundario (futuro):** sensor óptico de oxigenación tisular.

```
                    ┌──────────────────────── LimbO₂ ────────────────────────┐
                    │  CU-01 Registrarse / iniciar sesión                    │
                    │  CU-02 Registrar paciente                              │
 Profesional  ───── │  CU-03 Ingresar medición de StO₂  ──«include»── CU-04  │
 de salud           │  CU-04 Validar medición y generar alertas              │
                    │  CU-05 Consultar historial y tendencia                 │
                    │  CU-06 Revisar alertas en el panel                     │
                    │  CU-07 Exportar mediciones (CSV)                       │
                    │  CU-08 Gestionar pacientes y mediciones                │
 Sensor óptico ┄┄┄┄ │  CU-09 Adquisición automática (versión futura)         │
                    └────────────────────────────────────────────────────────┘
```

---

### CU-01 Registrarse / iniciar sesión
- **Precondición:** ninguna.
- **Flujo principal:** 1) El usuario abre LimbO₂. 2) Ingresa correo y contraseña. 3) El sistema verifica las credenciales y abre el panel.
- **Alternativos:** sin cuenta → "Create one", llena nombre, rol, correo y contraseña (mín. 8 caracteres). Credenciales incorrectas → "Incorrect email or password". Correo ya registrado → aviso.
- **Postcondición:** sesión activa con token JWT (8 horas, un turno).

### CU-02 Registrar paciente
- **Precondición:** sesión iniciada.
- **Flujo principal:** 1) Patients → "+ Add patient". 2) Ingresa código seudónimo, edad, sexo, extremidad monitoreada y lesión. 3) Guarda. 4) El sistema abre la ficha del paciente.
- **Alternativos:** código repetido → aviso; edad fuera de 0–120 → rechazo.

### CU-03 Ingresar medición de StO₂ *(flujo principal del MVP)*
- **Precondición:** al menos un paciente registrado.
- **Flujo principal:** 1) "+ New measurement". 2) Elige paciente (el sitio se completa con la extremidad monitoreada). 3) Ingresa fecha/hora, StO₂ y, si la tiene, StO₂ de la extremidad sana. 4) Guarda. 5) El sistema ejecuta CU-04 y muestra el resultado con su nivel de alerta.
- **Postcondición:** medición almacenada en PostgreSQL vinculada al paciente y al usuario.

### CU-04 Validar medición y generar alertas
- **Disparador:** CU-03.
- **Flujo:** 1) Verifica rangos 0–100 % y que la fecha no sea futura; si falla, **rechaza** con mensaje claro (ej.: StO₂ = 400). 2) Busca la medición anterior del mismo sitio. 3) Evalúa: extremidad lesionada > 3 puntos bajo la contralateral → **crítica**; caída ≥ 10 puntos → **advertencia**; StO₂ < 50 % → **advertencia**. 4) Guarda el nivel y los mensajes.

### CU-05 Consultar historial y tendencia
- **Flujo principal:** 1) Patients → elige paciente. 2) El sistema muestra el gráfico StO₂ vs. tiempo (con la contralateral y el umbral), los puntos coloreados por alerta y la tabla de registros.
- **Alternativo:** varias zonas medidas → selector de sitio.

### CU-06 Revisar alertas en el panel
- **Flujo principal:** 1) Al iniciar sesión se ve el panel: número de pacientes, mediciones, alertas críticas y advertencias. 2) La lista "Recent alerts" muestra las últimas; al hacer clic abre el paciente.

### CU-07 Exportar mediciones (CSV)
- **Flujo principal:** Ficha del paciente → "Export CSV" → se descarga `LimbO2_<código>_measurements.csv` para análisis o el expediente.

### CU-08 Gestionar pacientes y mediciones
- Borrar una medición mal ingresada o un paciente (con confirmación). La edición de datos del paciente está disponible en la API (`PUT /api/patients/{id}`). Cada usuario solo ve y modifica sus propios pacientes.

### CU-09 Adquisición automática desde el sensor *(fuera del MVP)*
- El sensor óptico enviará la StO₂ directamente a la API; el resto del flujo (CU-04 a CU-07) no cambia.

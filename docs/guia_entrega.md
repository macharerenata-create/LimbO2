# Guía de entrega — LimbO₂ (PROJECT-IIS2026)

Checklist en orden. Marca cada paso al terminarlo.

## 1. Probar en tu computadora
- [ ] Instala Docker Desktop y ejecuta `docker compose up --build` en la carpeta del proyecto.
- [ ] Abre http://localhost:8000 e inicia sesión con `demo@limbo2.app` / `LimbO2-demo`.
- [ ] (Opcional) `cd backend && pip install -r requirements.txt && pytest -v` → todas las pruebas en verde. Toma captura: sirve como evidencia.

## 2. Subir a GitHub
```bash
cd LimbO2
git init
git add .
git commit -m "LimbO2 MVP: auth, patients, StO2 measurements, health alerts, charts"
git branch -M main
git remote add origin https://github.com/<tu-usuario>/LimbO2.git
git push -u origin main
```
- [ ] Repositorio **público** (o da acceso al profesor).
- [ ] Reemplaza `<tu-usuario>` en el README por tu usuario real.

## 3. Desplegar en Render
- [ ] render.com → New → **Blueprint** → elige el repositorio → Apply.
- [ ] Espera a que termine (5–10 min) y copia el enlace `https://limbo2-….onrender.com`.
- [ ] Añade el enlace al inicio del README.

## 4. Prueba con 5 usuarios
- [ ] Sigue `docs/pruebas_usuarios.md`, llena la hoja y aplica al menos 1–2 mejoras.

## 5. Capturas para la presentación (diapositiva "Final Product")
Con la app desplegada y la cuenta demo:
1. Pantalla de inicio de sesión.
2. Panel (Dashboard) con alertas.
3. Lista de pacientes.
4. Formulario de nueva medición mostrando una alerta **Critical** (prueba StO₂ 60, contralateral 70).
5. Historial de P002 con el gráfico.
6. Mensaje de rechazo con StO₂ = 400.

## 6. Video (máx. 3 min) — guion sugerido

| Tiempo | Qué mostrar | Qué decir |
|---|---|---|
| 0:00–0:20 | Portada / problema | "En trauma de extremidades, detectar a tiempo la pérdida de perfusión es crítico. LimbO₂ registra y sigue la oxigenación tisular." |
| 0:20–0:40 | Registro e inicio de sesión | "Cada profesional tiene su cuenta segura." |
| 0:40–1:00 | Registrar paciente | "Usamos códigos seudónimos para proteger la privacidad." |
| 1:00–1:40 | Ingresar 76/70 (normal), luego 400 (rechazo), luego 60/70 (crítica) | "La regla de salud rechaza valores imposibles y alerta cuando la pierna lesionada cae por debajo de la sana." |
| 1:40–2:10 | Historial y gráfico | "El gráfico muestra la tendencia frente a la extremidad sana y el umbral." |
| 2:10–2:25 | Panel de alertas y CSV | "El panel prioriza los pacientes en riesgo; los datos se exportan." |
| 2:25–2:50 | Arquitectura / GitHub / Render | "React, FastAPI y PostgreSQL, desplegado en Render; el código está en GitHub." |
| 2:50–3:00 | Cierre | "Siguiente paso: integrar el sensor óptico." |

Herramientas para grabar: OBS Studio, la grabadora de Windows (Win + Alt + R) o QuickTime en Mac.

## 7. Empaquetar y subir a OneDrive
Una carpeta comprimida con tu **nombre y apellido**, por ejemplo `Nombre_Apellido_PROJECT_BIO_IIS2026.zip`, que contenga:
- [ ] El código fuente (esta carpeta, **sin** `node_modules`, `.venv` ni `*.db`).
- [ ] `LimbO2_Final_Presentation.pptx` (con capturas y enlaces reales).
- [ ] El video (`.mp4`, máx. 3 min).
- [ ] Un archivo `ENLACES.txt` con el link de GitHub y el de Render.

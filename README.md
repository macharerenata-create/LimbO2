# LimbO₂

**Monitoreo de oxigenación tisular para el seguimiento de la perfusión de extremidades.**
Proyecto final — PROJECT-IIS2026 · Universidad Yachay Tec

**App en línea:** https://limbo2-p890.onrender.com

LimbO₂ es una aplicación web para que profesionales de salud de emergencias y trauma
registren mediciones de oxigenación tisular (StO₂, obtenidas por espectroscopía en el
infrarrojo cercano, NIRS) de una extremidad lesionada, vean su evolución en el tiempo y
reciban alertas cuando los valores indican riesgo de compromiso de perfusión
(por ejemplo, síndrome compartimental agudo).

> ⚠️ Prototipo académico. LimbO₂ **complementa, no reemplaza**, la evaluación clínica.
> Use solo códigos seudónimos de pacientes (P001, P002…), nunca nombres ni cédulas.

---

## Funciones del MVP

| Requisito del curso | Cómo lo cumple LimbO₂ |
|---|---|
| 1. Un usuario y un flujo principal de inicio a fin | El profesional inicia sesión → registra un paciente → ingresa una medición → ve la tendencia y las alertas |
| 2. Inicio de sesión real | Registro e inicio de sesión con contraseña cifrada (PBKDF2-SHA256) y token JWT |
| 3. Datos en una base de datos a través de una API | API REST en FastAPI + PostgreSQL (SQLite en desarrollo) |
| 4. Regla de validación de salud | Rechaza valores imposibles y genera alertas de riesgo (ver abajo) |
| 5. Desplegado | Docker + Render (blueprint `render.yaml` incluido) |
| 6. Probado por 5 usuarios | Protocolo y formato en [`docs/pruebas_usuarios.md`](docs/pruebas_usuarios.md) |

Además: panel con resumen y alertas recientes, historial por paciente con gráfico
(Chart.js), comparación con la extremidad contralateral, exportación a CSV y control de
acceso (cada usuario solo ve sus pacientes).

## Reglas de validación de salud

Implementadas en [`backend/app/validation.py`](backend/app/validation.py), con pruebas
unitarias en `backend/tests/test_validation.py`.

**Reglas que rechazan el dato (no se guarda, HTTP 422):**
- StO₂ fuera de 0–100 % (por ejemplo, 400 % o −5 %).
- StO₂ contralateral fuera de 0–100 %.
- Fecha/hora de medición en el futuro.

**Reglas de alerta (se guarda y se marca para el profesional):**

| Nivel | Condición | Fundamento |
|---|---|---|
| 🔴 Crítica | La extremidad lesionada está **más de 3 puntos por debajo** de la contralateral | Pérdida del diferencial hiperémico; amerita vigilancia estrecha por síndrome compartimental (Shuler et al., *Bone Joint J* 2018;100-B(6):787-797) |
| 🟠 Advertencia | Caída de **≥ 10 puntos** respecto a la medición anterior del mismo sitio | Deterioro brusco |
| 🟠 Advertencia | StO₂ **< 50 %** | Umbral ilustrativo, configurable |

Los umbrales son constantes configurables al inicio de `validation.py` y deben
validarse con los asesores clínicos del proyecto.

## Stack tecnológico

| Capa | Tecnología |
|---|---|
| Frontend | React 18, Vite 6, Chart.js 4 (react-chartjs-2), HTML y CSS |
| Backend | Python 3.12, FastAPI 0.115, SQLAlchemy 2.0, PyJWT |
| Base de datos | PostgreSQL 16 (producción y Docker) · SQLite (desarrollo rápido) |
| Pruebas | pytest, TestClient de FastAPI |
| Despliegue | Docker, Docker Compose, Render |
| Control de versiones | Git y GitHub |

## Arquitectura

```
 Profesional de salud (navegador web / tableta)
            │  HTTPS
            ▼
 ┌────────────────────┐   JSON / REST   ┌──────────────────────────┐   SQL   ┌──────────────┐
 │  Frontend (React)  │ ──────────────▶ │  Backend (FastAPI)       │ ──────▶ │ PostgreSQL   │
 │  Login, pacientes, │ ◀────────────── │  Auth JWT · validación   │ ◀────── │ users        │
 │  mediciones,       │                 │  reglas de salud · CSV   │         │ patients     │
 │  gráficos          │                 └──────────────────────────┘         │ measurements │
 └────────────────────┘                          ▲                           └──────────────┘
                                                  ┆ (futuro) señales del sensor óptico
```

En producción un solo servicio (FastAPI) sirve la API en `/api/*` y la app React ya
compilada en `/`.

### Flujo de datos (pipeline)
1. **Entrada:** el profesional ingresa StO₂, sitio, fecha y StO₂ contralateral (opcional).
2. **Validación:** Pydantic valida el formato y `validation.py` las reglas de salud (rechazo).
3. **Procesamiento:** se busca la medición anterior del mismo sitio y se calculan las alertas.
4. **Almacenamiento:** PostgreSQL, vinculado al paciente y al usuario.
5. **Consulta:** solo los pacientes del usuario autenticado, filtrados por sitio.
6. **Visualización:** gráfico de tendencia, tabla, panel de alertas y exportación CSV.

---

## Cómo ejecutarlo

### Opción A — Docker (recomendada, un solo comando)

Requisitos: [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
git clone https://github.com/<tu-usuario>/LimbO2.git
cd LimbO2
docker compose up --build
```

Abrir **http://localhost:8000** · Documentación de la API: **http://localhost:8000/docs**

Cuenta de demostración (datos ficticios): `demo@limbo2.app` / `LimbO2-demo`

### Opción B — Sin Docker (desarrollo)

Requisitos: Python 3.11+ y Node.js 18+.

**Terminal 1 — backend** (usa SQLite, no necesita instalar PostgreSQL):
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed                 # datos de demostración (opcional)
uvicorn app.main:app --reload      # http://localhost:8000/docs
```

**Terminal 2 — frontend:**
```bash
cd frontend
npm install
npm run dev                        # http://localhost:5173
```

### Pruebas automáticas
```bash
cd backend
pytest -v
```
Incluyen las reglas de salud (13 pruebas) y el flujo completo de la API: registro,
inicio de sesión, paciente, medición válida, rechazo de un valor imposible, alerta
crítica, panel, CSV y control de acceso.

## Despliegue en Render

1. Sube el repositorio a GitHub.
2. En [render.com](https://render.com): **New → Blueprint** → elige el repositorio.
3. Render lee `render.yaml`, crea la base PostgreSQL y el servicio web, y genera `SECRET_KEY`.
4. Al terminar, la app queda en `https://limbo2-xxxx.onrender.com`.

> El plan gratuito de Render "duerme" el servicio tras 15 min sin uso; la primera visita
> puede tardar ~1 minuto. La base gratuita de Render expira a los 30 días.

## API principal

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/auth/register` | Crear cuenta |
| POST | `/api/auth/login` | Iniciar sesión (devuelve token) |
| GET | `/api/auth/me` | Usuario actual |
| GET / POST | `/api/patients` | Listar / crear pacientes |
| GET / PUT / DELETE | `/api/patients/{id}` | Ver / editar / borrar paciente |
| GET / POST | `/api/patients/{id}/measurements` | Historial / nueva medición |
| GET | `/api/patients/{id}/measurements/export` | Descargar CSV |
| DELETE | `/api/measurements/{id}` | Borrar medición |
| GET | `/api/dashboard` | Resumen y alertas recientes |

## Estructura

```
LimbO2/
├── backend/
│   ├── app/
│   │   ├── main.py            # app FastAPI, sirve también el frontend
│   │   ├── config.py          # variables de entorno
│   │   ├── database.py        # conexión SQLAlchemy
│   │   ├── models.py          # tablas: users, patients, measurements
│   │   ├── schemas.py         # validación de formato (Pydantic)
│   │   ├── validation.py      # ★ reglas de salud
│   │   ├── security.py        # contraseñas y JWT
│   │   ├── deps.py            # autenticación y control de acceso
│   │   ├── seed.py            # datos ficticios de demostración
│   │   └── routers/           # auth, patients, measurements
│   ├── tests/                 # pytest
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx, api.js, styles.css
│   │   └── components/        # Login, Dashboard, Patients, PatientDetail,
│   │                          # NewMeasurement, TrendChart
│   └── package.json
├── docs/                      # casos de uso, pruebas con usuarios, guía de entrega
├── Dockerfile
├── docker-compose.yml
└── render.yaml
```

## Próximas versiones (fuera del MVP)
- Integración con el sensor óptico (adquisición automática de StO₂).
- Análisis avanzado de tendencias y métricas adicionales.
- Despliegue multicéntrico y roles extendidos (enfermería, residente, especialista).

## Uso de inteligencia artificial
El código se desarrolló con asistencia de IA (Claude, de Anthropic) para generar
código, depurar y redactar documentación; el equipo revisó, probó y ajustó el resultado.
La aplicación **no** usa IA internamente: las alertas son reglas explícitas y verificables.

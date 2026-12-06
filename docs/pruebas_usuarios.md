# LimbO₂ — Prueba con 5 usuarios

Requisito del curso: *"Probado por 5 usuarios y qué cambiaron después"*.

## 1. Participantes (ideal)
Busca perfiles parecidos al usuario real: estudiantes de medicina o enfermería, internos,
médicos, compañeros de Ingeniería Biomédica. Anota solo un código (U1…U5), su perfil y
la fecha; no hace falta su nombre.

## 2. Preparación
- App desplegada en Render (o corriendo con Docker) y abierta en el navegador.
- Cuenta nueva para cada usuario (que se registre él mismo: así pruebas el registro).
- Cronómetro y esta hoja.

## 3. Tareas (no ayudes; observa y anota)
Lee el caso: *"Paciente de 30 años con fractura de tibia izquierda. Debe vigilar la
oxigenación de la pierna afectada."*

| # | Tarea | Éxito si… |
|---|---|---|
| T1 | Crear una cuenta e iniciar sesión | Llega al panel |
| T2 | Registrar al paciente **P010**, 30 años, M, "Left anterior leg" | Aparece en la lista |
| T3 | Ingresar StO₂ = **76 %**, contralateral = **70 %** | Se guarda como *Normal* |
| T4 | Ingresar StO₂ = **400 %** | Ve el mensaje de error y entiende por qué |
| T5 | Ingresar StO₂ = **62 %**, contralateral = **70 %** | Ve la alerta *Critical* y la entiende |
| T6 | Encontrar el gráfico de evolución del paciente | Lo abre y lo interpreta |
| T7 | Descargar el CSV | Obtiene el archivo |

## 4. Preguntas al final (escala 1–5)
1. ¿Qué tan fácil fue registrar una medición?
2. ¿Entendiste las alertas?
3. ¿El gráfico te ayuda a ver si el paciente empeora?
4. ¿Lo usarías en tu práctica (o lo recomendarías)?
5. Pregunta abierta: ¿qué fue lo más confuso? ¿Qué cambiarías?

## 5. Hoja de resultados

| Usuario | Perfil | T1 | T2 | T3 | T4 | T5 | T6 | T7 | Tiempo T3 | P1 | P2 | P3 | P4 | Comentario principal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| U1 | | | | | | | | | | | | | | |
| U2 | | | | | | | | | | | | | | |
| U3 | | | | | | | | | | | | | | |
| U4 | | | | | | | | | | | | | | |
| U5 | | | | | | | | | | | | | | |

(✓ = logró sin ayuda · ~ = con dudas · ✗ = no logró)

## 6. Qué cambiamos después (lo que pide la diapositiva)

| Hallazgo | Usuarios | Cambio realizado | Commit / versión |
|---|---|---|---|
| *Ej.: no sabían qué era "contralateral"* | *U2, U4* | *Etiqueta cambiada a "Uninjured limb (control)"* | *v1.1* |
| | | | |
| | | | |

Consejo: haz los cambios, súbelos a GitHub con un mensaje claro
(`git commit -m "UX: clarify contralateral field after user tests"`) y toma capturas
de "antes" y "después" para la presentación.

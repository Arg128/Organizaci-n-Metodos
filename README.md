# Caja Arequipa — Orquestación Inteligente del Ciclo de Crédito MYPE

> Automatización end-to-end de la **originación**, **cobranza preventiva** y **control interno BSC** de créditos MYPE, orquestada con **Camunda 8 (BPMN + DMN + Forms)**, **RPA en Python** y **Google Workspace**.

<p align="center">
  <img alt="Camunda 8" src="https://img.shields.io/badge/Camunda-8.9-FF5D0D?logo=camunda&logoColor=white" />
  <img alt="BPMN" src="https://img.shields.io/badge/BPMN-2.0-1B8BCB" />
  <img alt="DMN" src="https://img.shields.io/badge/DMN-1.3-2E7D32" />
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" />
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white" />
</p>

---

## Visión general

Este repositorio contiene el **proyecto final de Organización y Métodos**: el modelado, la automatización y el monitoreo del **ciclo de vida de un crédito MYPE** bajo el marco del **Balanced Scorecard (BSC)**.

El sistema combina tres capas complementarias:

| Capa | Tecnología | Rol |
| :--- | :--- | :--- |
| **Orquestación** | Camunda 8 / Zeebe | Modela y ejecuta los procesos de negocio (BPMN) |
| **Decisión** | DMN | Evalúa los umbrales del semáforo BSC de forma determinista |
| **Automatización** | RPA en Python + conectores | Escribe resultados en Google Sheets/Docs, envía correos y dispara acciones |

El resultado es un flujo **trazable, medible y auditable**, que reemplaza tareas manuales por compuertas automáticas y notificaciones en tiempo real.

---

## Arquitectura

```text
┌────────────────────┐     Message_SolicitudMYPE     ┌─────────────────────────────┐
│  Cliente MYPE      │ ───────────────────────────▶ │  Camunda 8 (Zeebe Engine)   │
│  App / Asesor      │                              │  BPMN · DMN · Forms         │
└────────────────────┘                              └──────────────┬──────────────┘
                                                                   │
          ┌────────────────────────────────────────────────────────┼─────────────────────┐
          ▼                            ▼                           ▼                     ▼
 ┌─────────────────┐        ┌──────────────────┐        ┌──────────────────┐   ┌──────────────────┐
 │  RPA Python     │        │  Google Sheets   │        │  Google Gemini   │   │  SMTP / Mailpit  │
 │  pyzeebe worker │        │  Connector       │        │  (IA conductual) │   │  Alertas email   │
 │  rpa-expediente │        │  Matriz BSC      │        │  Cobranza        │   │  SOC / Cliente   │
 └─────────────────┘        └──────────────────┘        └──────────────────┘   └──────────────────┘
```

---

## Procesos de negocio

El proyecto implementa tres procesos BPMN desplegables e independientes.

### 01 · Originación y Desembolso Digital MYPE

**Archivos:** `Originacion_Credito_Final.bpmn`, `originacion_credito.form`, `SEMAFORO.dmn`

1. **Solicitud en App Móvil** — inicia por el mensaje `Message_SolicitudMYPE`.
2. **Capturar y Verificar Expediente 100% Digital** — tarea humana con formulario `originacionCredito` (captura `codigo_kpi`, `mes_actual`, `valor_kpi`, `valor_inductor`, `estado_semaforo`, `accion_correctiva`).
3. **Validar Identidad 2FA y Cumplimiento SBS** — verificación de seguridad y listas de cumplimiento.
4. **Preevaluación Automática con Machine Learning** — scoring del expediente.
5. **Evaluar Políticas de Admisión y Semáforo** — regla de negocio que invoca la decisión DMN `Decision_Semaforo_BSC`.
6. **Registrar Indicadores BSC en Google Sheets** — escribe la matriz mensual (`M8:M18`, etc.) según `mes_indice`.
7. **Compuerta de semáforo**:
   - `VERDE` → **Desembolso automático** → notificación de éxito.
   - `AMBAR / ROJO` → **Comité de Riesgos** → aprueba (desembolso) o rechaza (correo de rechazo).
8. **Control de SLA** — *boundary timer* `PT12H` no interrumpible que alerta al Jefe de Operaciones si el desembolso supera las 12 horas.

> Seguridad: si el 2FA es inválido o el cliente está en lista negra, el proceso deriva a una **alerta SOC** y rechaza la solicitud.

### 02 · Cobranza Preventiva MYPE

**Archivos:** `Cobranza_Final.bpmn`, `BSC/GESTIÓN DE COBRANZA PREVENTIVA MYPE.bpmn`

1. **Crédito con 1–29 días de atraso** — se activa por *timer* diario (`R/P1D`).
2. **Segmentar Riesgo Conductual (IA)** — usa el conector de **Google Gemini**.
3. **Enviar Alertas Omnicanal** — SMS / WhatsApp / App (correo SMTP como canal de prueba).
4. **Esperar hasta el Día 15** y evaluar **¿Pagó?**
   - Pagó → **Registrar Recuperación** (actualiza Google Sheets).
   - No pagó → **Gestión Telefónica y Acuerdo de Pago**.
5. **Límite Día 29** → **Compuerta de Pago (meta P2 ≥ 75%)**:
   - Regularizó → **Registrar Recuperación** → *Crédito Regularizado*.
   - No regularizó → **Traspaso a Cartera Vencida** → *Mora ≥ 30 días*.

### 03 · Gestión Interna y Seguridad

**Archivos:** `Gestion_Interna_y_Seguridad.bpmn`

Se ejecuta en **ciclo mensual** (`R/P30D`) y lanza tres frentes en paralelo:

| Frente | KPI | Flujo |
| :--- | :--- | :--- |
| **Gestión Humana** | I1 | Evaluación digital de asesores → ¿≥ 85%? → certificado o plan de refuerzo por correo |
| **Células Ágiles / SQUAD** | I2 | Control de sprint → reporte de clima y adopción ágil |
| **Ciberseguridad y SOC** | P3 | Auditoría SBS → informe de cumplimiento; *boundary timer* `PT4H` alerta al CISO si el incidente no se cierra |

Los tres frentes se consolidan en un **join paralelo** al cierre del ciclo.

---

## Modelo BSC y semáforo (DMN)

La decisión `Decision_Semaforo_BSC` (`SEMAFORO.dmn`) agrega cuatro sub-decisiones con política `FIRST` y una regla global:

| Indicador | Variable | VERDE | AMBAR | ROJO |
| :--- | :--- | :--- | :--- | :--- |
| **P1** Horas de ciclo | `horas_ciclo` | ≤ 12 | 12 – 48 | ≥ 48 |
| **F2** Morosidad | `tasa_morosidad` | ≤ 4.5% | 4.5% – 6% | ≥ 6% |
| **F1** Rentabilidad | `roe_actual` | ≥ 16% | 12% – 16% | ≤ 12% |
| **C2** Satisfacción | `nps_actual` | ≥ 80% | 60% – 80% | ≤ 60% |

**Agregación global**

- Cualquier indicador en **ROJO** → estado global **ROJO** (bloqueo / revisión gerencial).
- Todos en **VERDE** → estado global **VERDE** (ejecución automática).
- Cualquier combinación intermedia → estado global **AMBAR** (escalar a Comité).

---

## Automatización RPA e integraciones

| Componente | Tipo de tarea / ID | Función |
| :--- | :--- | :--- |
| `rpa.py` | `rpa-expediente-gdocs` | Escribe el KPI en las hojas **Metas** y **Matriz** y registra el expediente en **Google Docs** |
| `rpa.py` | `ejecutar-desembolso-core` | Ejecuta el desembolso en el core |
| `Cobranza_Final.bpmn` | `registrar-recuperacion-core` | Registra el porcentaje recuperado en Google Sheets |
| `Cobranza_Final.bpmn` | `traspaso-cartera-vencida-core` | Traslada el crédito a cartera vencida (provisiones SBS) |
| `Cobranza_Final.bpmn` | `io.camunda:google-gemini:1` | Segmentación conductual con IA |
| Varios | `io.camunda:email:1` | Correos SMTP vía **Mailpit** (`localhost:1025`) |

### Conectores y credenciales

- **Google Sheets / Docs:** requieren un *Service Account* en `credenciales_google.json`.
- **IDs de hojas y documento:** se leen desde `Links.txt`.

```text
# Links.txt
Excel
https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit
Docs
https://docs.google.com/document/d/<DOCUMENT_ID>/edit
```

---

## Vista de operación

El proyecto se monitorea desde la consola de **Camunda 8** (Operate y Tasklist).

### Camunda Operate — seguimiento de instancias

Vista de monitoreo donde se inspecciona el estado de cada instancia, el avance por actividades y la ejecución de los procesos de originación, cobranza y gestión interna.

![Vista de Camunda Operate](./images/Camunda_operate_view.jpeg)

### Camunda Tasklist — bandeja de tareas humanas

Vista de la bandeja de tareas donde los usuarios completan el **expediente digital**, evalúan las **excepciones del Comité de Riesgos** y realizan los controles internos.

![Vista de Camunda Tasklist](./images/Camunda_task_list_view.jpeg)

---

## Estructura del repositorio

```text
Projecto_Final/
├── Originacion_Credito_Final.bpmn      # Proceso 01 (versión final)
├── Cobranza_Final.bpmn                 # Proceso 02
├── Gestion_Interna_y_Seguridad.bpmn    # Proceso 03
├── SEMAFORO.dmn                        # Decisión del semáforo BSC
├── originacion_credito.form            # Formulario del expediente digital
├── rpa.py                              # Worker RPA (Google Sheets + Docs)
├── ScriptdeSobrecarga.py               # Prueba de carga (30 solicitudes concurrentes)
├── scriptRechazoV1.py                  # Pruebas de fraude y rechazo de comité
├── ScriptTimer.py                      # Simulación de timers (adelanto de reloj)
├── docker-compose.yml                  # Mailpit (SMTP de pruebas)
├── requirements.txt                    # Dependencias de Python
├── Links.txt                           # IDs de Google Sheets / Docs
├── images/                             # Capturas de Operate y Tasklist
├── BSC/                                # Versiones y artefactos del BSC
├── article/                            # Documento académico (LaTeX / IEEE)
├── assets/                             # Bibliografía e imágenes del artículo
└── template.tex                        # Plantilla del artículo
```

> Los archivos `Originacion_Credito*.bpmn`, `Cobranza.bpmn`, `cobranza2.bpmn`, etc. son **iteraciones** del modelado; las versiones `*_Final.bpmn` son las definitivas.

---

## Puesta en marcha

### Requisitos

- **Docker** y Docker Compose
- **Camunda 8** (Zeebe en `localhost:26500`, REST en `localhost:8080/v2`)
- **Python 3.11+**

### 1. Levantar el servidor de correo de pruebas

```bash
docker compose up -d
```

Mailpit queda disponible en `http://localhost:8025` (interfaz) y `localhost:1025` (SMTP).

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar credenciales

1. Coloca el JSON del *Service Account* en `credenciales_google.json`.
2. Verifica que `Links.txt` apunte al Google Sheets y Google Docs correctos.

### 4. Desplegar los modelos

Desde **Camunda Modeler** (o la API de despliegue) publica:

- `Originacion_Credito_Final.bpmn`
- `Cobranza_Final.bpmn`
- `Gestion_Interna_y_Seguridad.bpmn`
- `SEMAFORO.dmn`

### 5. Iniciar el worker RPA

```bash
python rpa.py
```

El worker se suscribe a la tarea `rpa-expediente-gdocs` y actualiza Google Sheets/Docs.

### 6. Lanzar instancias

Inicia una solicitud desde la **App/Asesor** o usa los scripts de prueba de la siguiente sección.

---

## Pruebas y simulación

| Script | Descripción |
| :--- | :--- |
| `ScriptdeSobrecarga.py` | Publica **30 solicitudes simultáneas** con diferentes montos y semáforos para medir la concurrencia del motor. |
| `scriptRechazoV1.py` | Simula **fraude/2FA inválido** (alerta SOC) y **rechazo en Comité de Riesgos**. |
| `ScriptTimer.py` | Inicia el proceso de Gestión Interna y **adelanta el reloj** de Camunda 4h 01m para disparar la alerta SOC sin cancelar la auditoría. |

Ejecución:

```bash
python ScriptdeSobrecarga.py
python scriptRechazoV1.py
python ScriptTimer.py
```

---

## Documento académico

El análisis teórico que acompaña al proyecto se encuentra en `article/main.tex` (formato IEEE) e incluye:

- Revisión sistemática bajo **PRISMA 2020** y enfoque **PICO**.
- Definición de KPIs y marcos de referencia (**TQM / PDCA**, **ISO 9001:2015**, directrices OCDE).
- Bibliografía consolidada en `assets/bibliography/REFERENCES_ALPHA.bib`.

Compilación:

```bash
cd article
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

---

## Seguridad y buenas prácticas

- **Nunca** subas `credenciales_google.json` al repositorio (ya está en `.gitignore`).
- Usa variables de entorno o un *vault* para secretos en producción.
- Las credenciales SMTP del `docker-compose.yml` son **solo para pruebas locales** con Mailpit.

---

## Autores

- Anthony Moises Condori Choccata
- Angel Julio Retamozo Calatayud
- Daniel Adriano Gonzales Trelles
- Randal Steve Mejia Chuctaya

**Universidad Nacional de San Agustín de Arequipa — Arequipa, Perú**

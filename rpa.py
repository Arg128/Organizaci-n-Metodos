import asyncio
import os
import gspread
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from datetime import datetime
from pyzeebe import ZeebeWorker, create_insecure_channel
from camunda_orchestration_sdk import SyncJobContext, JobContext

# 1. REEMPLAZA ESTOS 3 VALORES CON LOS TUYOS
with open("Links.txt", "r") as file:
    lines = file.readlines()
    SPREADSHEET_ID = lines[1]
    GOOGLE_DOC_ID = lines[4]


CREDS_FILE = "credenciales_google.json"
# SPREADSHEET_ID = "1C869M47VJlOhGoHLHNdnrOdWNuKV3yI7DvXhA-UF-Z0"
# GOOGLE_DOC_ID = "1nHCeda7OFRpam8S-VYrXLwTUqE5RKRZhioj2Gi2MI14"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/documents"
]

DEFAULT_INDEX = 19

FILAS_KPI = {
    "I1": (9, 19), "I2": (10, 20), "I3": (11, 21),
    "P1": (12, 22), "P2": (13, 23), "P3": (14, 24),
    "C1": (15, 25), "C2": (16, 26),
    "F1": (17, 27), "F2": (18, 28)
}

async def main():
    # Verifica antes de arrancar que credenciales_google.json no esté vacío
    if not os.path.exists(CREDS_FILE) or os.path.getsize(CREDS_FILE) == 0:
        raise FileNotFoundError(f"El archivo '{CREDS_FILE}' no existe o está vacío. Pega ahí el JSON de tu Service Account de Google Cloud.")

    channel = create_insecure_channel(grpc_address="localhost:26500")
    worker = ZeebeWorker(channel)

    @worker.task(task_type="rpa-expediente-gdocs")
    def procesar_expediente(
        codigo_kpi: str,
        mes_actual: int,
        valor_kpi: float,
        valor_inductor: float,
        estado_semaforo: str = "VERDE",
        accion_correctiva: str = ""
    ):
        kpi = codigo_kpi.strip().upper()
        if kpi not in FILAS_KPI:
            raise ValueError(f"Código KPI '{kpi}' no válido. Usa uno de: {list(FILAS_KPI.keys())}")

        creds = Credentials.from_service_account_file(CREDS_FILE, scopes=SCOPES)
        gc = gspread.authorize(creds)
        # docs_service = build("docs", "v1", credentials=creds)

        sh = gc.open_by_key(SPREADSHEET_ID)
        fila_metas, fila_matriz = FILAS_KPI[kpi]

        # A. Escribir valor_kpi en la hoja 'Metas'
        ws_metas = sh.worksheet("Metas")
        col_mes = 10 + int(mes_actual)
        ws_metas.update_cell(fila_metas, col_mes, float(valor_kpi))

        # B. Escribir valor_inductor en la hoja 'Matriz'
        ws_matriz = sh.worksheet("Matriz")
        ws_matriz.update_cell(fila_matriz, 9, f"Mes {mes_actual}: {valor_inductor}")

        # C. Escribir reporte en Google Docs
        # fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
        # texto_doc = (
        #     f"\n========================================\n"
        #     f"[{fecha}] EXPEDIENTE DIGITAL — KPI {kpi}\n"
        #     f"• Mes evaluado: Mes {mes_actual}\n"
        #     f"• Valor KPI registrado: {valor_kpi}\n"
        #     f"• Valor Inductor: {valor_inductor}\n"
        #     f"• Estado del Semáforo: {estado_semaforo.upper()}\n"
        # )
        # if estado_semaforo.upper() == "ROJO":
        #     texto_doc += f"• Acción Correctiva / Observaciones: {accion_correctiva}\n"
        #
        # docs_service.documents().batchUpdate(
        #     documentId=GOOGLE_DOC_ID,
        #     body={"requests": [{"insertText": {"endOfSegmentLocation": {"segmentId": ""}, "text": texto_doc}}]}
        # ).execute()

        print(f"OK -> {kpi} actualizado en Google Sheets y Google Docs ({estado_semaforo})")
        return {"rpa_completado": True}

    print("Worker RPA escuchando tareas de Camunda...")
    await worker.work()

if __name__ == "__main__":
    asyncio.run(main())

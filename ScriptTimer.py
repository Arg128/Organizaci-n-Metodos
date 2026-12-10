import asyncio
import requests
from pyzeebe import ZeebeClient, create_insecure_channel

ZEEBE_GRPC = "localhost:26500"
ZEEBE_REST = "http://localhost:8080/v2"

async def main():
    client = ZeebeClient(create_insecure_channel(grpc_address=ZEEBE_GRPC))

    # Inicia Proceso 03 (Gestión Interna) y deja abierta la tarea de Auditoría SOC
    instancia = await client.run_process("Process_03_Gestion_Interna", {})
    print(f"Instancia P03 iniciada: {instancia}")
    await asyncio.sleep(2)

    # Adelanta el reloj de Camunda 4 horas + 1 minuto (en milisegundos)
    cuatro_horas_ms = (4 * 60 + 1) * 60 * 1000
    resp = requests.post(f"{ZEEBE_REST}/clock/add", json={"offsetMilli": cuatro_horas_ms})
    
    if resp.status_code in (200, 204):
        print("Reloj adelantado 4h 01m. Se debe haber disparado 'Task_EmailAlertaSOC_P3' sin cancelar 'Task_AuditoriaSOC_P3'.")
    else:
        print(f"Nota: Verifica que el endpoint /clock/add esté habilitado en tu docker-compose (Status: {resp.status_code}).")

if __name__ == "__main__":
    asyncio.run(main())
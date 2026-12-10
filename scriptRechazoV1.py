import asyncio
import time
import requests
from pyzeebe import ZeebeClient, create_insecure_channel

ZEEBE_GRPC = "localhost:26500"
ZEEBE_REST = "http://localhost:8080/v2"

def completar_tarea(element_id: str, variables: dict):
    res = requests.post(f"{ZEEBE_REST}/user-tasks/search", json={"filter": {"elementId": element_id, "state": "CREATED"}})
    items = res.json().get("items", []) if res.status_code == 200 else []
    if items:
        requests.post(f"{ZEEBE_REST}/user-tasks/{items[0]['userTaskKey']}/completion", json={"variables": variables})

async def main():
    client = ZeebeClient(create_insecure_channel(grpc_address=ZEEBE_GRPC))

    # ESCENARIO A: Falla 2FA / Cliente en lista negra SBS -> Debe ir a Alerta SOC (Event_1wa1mq8)
    print("1. Probando bloqueo por seguridad 2FA / SBS...")
    await client.publish_message(
        name="Message_SolicitudMYPE",
        correlation_key=f"FRAUDE-{int(time.time())}",
        variables={"dni": "00000000", "codigo_2fa": "000", "monto": 5000}
    )
    await asyncio.sleep(2)
    completar_tarea("expediente", {})

    # ESCENARIO B: Semáforo ROJO -> Va a Comité de Riesgos -> Comité Rechaza (EndEvent_Rechazado)
    print("2. Probando rechazo en Comité de Riesgos...")
    await client.publish_message(
        name="Message_SolicitudMYPE",
        correlation_key=f"RECHAZO-{int(time.time())}",
        variables={
            "dni": "45678912", "codigo_2fa": "123456", "monto": 90000, "mes_indice": 1,
            "resultadoBSC": {"estado_semaforo": "ROJO"},
            "resultado_I1": 80, "resultado_I2": 4, "resultado_I3": 70,
            "horas_ciclo": 15, "resultado_P2": 70, "resultado_P3": 90,
            "resultado_C1": 80, "nps_actual": 75, "roe_actual": 14, "tasa_morosidad": 6.2
        }
    )
    await asyncio.sleep(2)
    completar_tarea("expediente", {})
    await asyncio.sleep(2)
    completar_tarea("Task_ComiteRiesgos", {"comiteAprueba": False})
    print("Pruebas de rechazo completadas. Verifica en Operate que terminen en los eventos de rechazo.")

if __name__ == "__main__":
    asyncio.run(main())
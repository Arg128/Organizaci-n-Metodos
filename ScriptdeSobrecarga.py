import asyncio
import time
from pyzeebe import ZeebeClient, create_insecure_channel

ZEEBE_GRPC = "localhost:26500"
TOTAL_SOLICITUDES = 30

async def lanzar_solicitud(client: ZeebeClient, indice: int):
    await client.publish_message(
        name="Message_SolicitudMYPE",
        correlation_key=f"CARGA-{indice}-{int(time.time())}",
        variables={
            "dni": f"456789{indice:02d}",
            "codigo_2fa": "123456",
            "monto": 5000 + (indice * 500),
            "mes_indice": 1,
            "resultadoBSC": {"estado_semaforo": "VERDE" if indice % 2 == 0 else "AMBAR"},
            "resultado_I1": 90, "resultado_I2": 4.8, "resultado_I3": 85,
            "horas_ciclo": 6, "resultado_P2": 80, "resultado_P3": 98,
            "resultado_C1": 90, "nps_actual": 85, "roe_actual": 18, "tasa_morosidad": 3.5
        }
    )

async def main():
    client = ZeebeClient(create_insecure_channel(grpc_address=ZEEBE_GRPC))
    inicio = time.time()
    
    tareas = [lanzar_solicitud(client, i) for i in range(TOTAL_SOLICITUDES)]
    await asyncio.gather(*tareas)
    
    duracion = round(time.time() - inicio, 2)
    print(f"Se enviaron {TOTAL_SOLICITUDES} solicitudes simultáneas en {duracion} segundos.")

if __name__ == "__main__":
    asyncio.run(main())
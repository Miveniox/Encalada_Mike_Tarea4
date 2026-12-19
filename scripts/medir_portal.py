"""Control operativo para validar disponibilidad, funcionalidad y rendimiento del portal."""
import argparse
import json
import math
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


UMBRAL_TASA_ERRORES_PCT = 1.0
UMBRAL_LATENCIA_P90_MS = 500.0
MINIMO_SOLICITUDES = 20


def evaluar_portal(
    url,
    version_esperada,
    limite_esperado=5,
    solicitudes=20,
    entorno_esperado="test",
    timeout=3.0,
):
    """Ejecuta solicitudes alternando /salud y /pedidos/limite y retorna métricas reales."""
    if solicitudes < MINIMO_SOLICITUDES:
        raise ValueError(
            f"El número de solicitudes debe ser al menos {MINIMO_SOLICITUDES}."
        )

    base_url = url.rstrip("/")
    latencias = []
    solicitudes_por_ruta = {"/salud": 0, "/pedidos/limite": 0}
    errores_por_ruta = {"/salud": 0, "/pedidos/limite": 0}
    limites_observados = set()

    for i in range(solicitudes):
        ruta = "/salud" if i % 2 == 0 else "/pedidos/limite"
        solicitudes_por_ruta[ruta] += 1
        inicio = time.perf_counter()

        try:
            with urlopen(base_url + ruta, timeout=timeout) as respuesta:
                codigo = respuesta.status
                datos = json.load(respuesta)

                if codigo != 200:
                    raise ValueError(f"HTTP inesperado: {codigo}")

                if datos.get("version") != version_esperada:
                    raise ValueError(
                        f"Versión inesperada: {datos.get('version')} != {version_esperada}"
                    )

                if datos.get("entorno") != entorno_esperado:
                    raise ValueError(
                        f"Entorno inesperado: {datos.get('entorno')} != {entorno_esperado}"
                    )

                if ruta == "/salud":
                    if datos.get("estado") != "activo":
                        raise ValueError(
                            f"Estado inesperado en /salud: {datos.get('estado')}"
                        )
                else:
                    limite_actual = datos.get("limite_pedidos")
                    if limite_actual is not None:
                        limites_observados.add(limite_actual)
                    if limite_actual != limite_esperado:
                        raise ValueError(
                            f"Límite inesperado en /pedidos/limite: "
                            f"{limite_actual} != {limite_esperado}"
                        )

        except (HTTPError, URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
            errores_por_ruta[ruta] += 1
            print(f"Error en {ruta} (solicitud #{i + 1}): {exc}", file=sys.stderr)

        latencias.append((time.perf_counter() - inicio) * 1000.0)

    latencias.sort()
    p90 = latencias[math.ceil(len(latencias) * 0.9) - 1]
    errores_total = sum(errores_por_ruta.values())
    tasa_errores = (errores_total / len(latencias)) * 100.0

    aceptada = (
        tasa_errores <= UMBRAL_TASA_ERRORES_PCT
        and p90 <= UMBRAL_LATENCIA_P90_MS
    )

    return {
        "url": base_url,
        "version_esperada": version_esperada,
        "entorno_esperado": entorno_esperado,
        "limite_esperado": limite_esperado,
        "limites_observados": sorted(limites_observados),
        "solicitudes": len(latencias),
        "solicitudes_por_ruta": solicitudes_por_ruta,
        "errores": errores_total,
        "errores_por_ruta": errores_por_ruta,
        "tasa_errores_pct": round(tasa_errores, 2),
        "latencia_p90_ms": round(p90, 2),
        "umbral_tasa_errores_pct": UMBRAL_TASA_ERRORES_PCT,
        "umbral_latencia_p90_ms": UMBRAL_LATENCIA_P90_MS,
        "decision": "ACEPTADA" if aceptada else "RECHAZADA",
    }


def main():
    parser = argparse.ArgumentParser(
        description="Control operativo del portal de pedidos (/salud y /pedidos/limite)."
    )
    parser.add_argument("--url", required=True, help="URL base del portal")
    parser.add_argument("--version", required=True, help="Versión esperada de la aplicación")
    parser.add_argument(
        "--limite-esperado",
        type=int,
        default=5,
        help="Límite de pedidos esperado en /pedidos/limite (por defecto: 5)",
    )
    parser.add_argument(
        "--solicitudes",
        type=int,
        default=20,
        help="Total de solicitudes a realizar (mínimo: 20)",
    )
    parser.add_argument(
        "--entorno",
        default="test",
        help="Entorno esperado en las respuestas JSON (por defecto: test)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=3.0,
        help="Timeout por solicitud en segundos (por defecto: 3.0)",
    )
    args = parser.parse_args()

    resultado = evaluar_portal(
        url=args.url,
        version_esperada=args.version,
        limite_esperado=args.limite_esperado,
        solicitudes=args.solicitudes,
        entorno_esperado=args.entorno,
        timeout=args.timeout,
    )

    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    sys.exit(0 if resultado["decision"] == "ACEPTADA" else 1)


if __name__ == "__main__":
    main()

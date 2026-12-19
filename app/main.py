"""Aplicación didáctica: portal sencillo de pedidos, sin dependencias externas."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
APP_VERSION = "2.0"
LIMITE_PEDIDOS_PREDETERMINADO = 20


def estado_por_tiempo(milisegundos):
    """Decide si el tiempo de respuesta es aceptable para este ejemplo."""
    if milisegundos < 0:
        raise ValueError("El tiempo no puede ser negativo")
    return "saludable" if milisegundos <= 500 else "revisar"


def modo_mantenimiento_activo():
    """Indica si el modo mantenimiento está habilitado por variable de entorno."""
    return os.environ.get("MAINTENANCE_MODE", "").strip().lower() == "true"


def obtener_limite_pedidos():
    """Devuelve el límite de pedidos desde LIMITE_PEDIDOS o el valor predeterminado."""
    valor = os.environ.get("LIMITE_PEDIDOS", "").strip()
    if valor:
        return int(valor)
    return LIMITE_PEDIDOS_PREDETERMINADO


class Manejador(BaseHTTPRequestHandler):
    def _enviar_json(self, codigo_http, respuesta):
        datos = json.dumps(respuesta).encode("utf-8")
        self.send_response(codigo_http)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        if self.path == "/pedidos/limite":
            respuesta = {
                "aplicacion": "portal-pedidos",
                "version": APP_VERSION,
                "entorno": os.environ.get("APP_ENV", "local"),
                "limite_pedidos": obtener_limite_pedidos(),
            }
            self._enviar_json(200, respuesta)
            return

        if self.path not in ("/", "/salud"):
            self.send_error(404, "Ruta no encontrada")
            return
        en_mantenimiento = self.path == "/salud" and modo_mantenimiento_activo()
        codigo_http = 503 if en_mantenimiento else 200
        estado = "mantenimiento" if en_mantenimiento else "activo"
        respuesta = {
            "aplicacion": "portal-pedidos",
            "estado": estado,
            "version": APP_VERSION,
            "entorno": os.environ.get("APP_ENV", "local")
        }
        self._enviar_json(codigo_http, respuesta)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))
    print(f"Portal de ejemplo disponible en http://localhost:{puerto}")
    HTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()

import http.client
import json
import os
import threading
import unittest
from http.server import HTTPServer
from unittest.mock import patch

from app.main import (
    APP_VERSION,
    LIMITE_PEDIDOS_PREDETERMINADO,
    Manejador,
    estado_por_tiempo,
)


class PruebasEstado(unittest.TestCase):
    def test_respuesta_rapida(self):
        self.assertEqual(estado_por_tiempo(200), "saludable")

    def test_limite_aceptable(self):
        self.assertEqual(estado_por_tiempo(500), "saludable")

    def test_respuesta_lenta(self):
        self.assertEqual(estado_por_tiempo(750), "revisar")

    def test_rechaza_tiempo_negativo(self):
        with self.assertRaises(ValueError):
            estado_por_tiempo(-1)

    def test_supera_limite_aceptable(self):
        self.assertEqual(
            estado_por_tiempo(501),
            "revisar"
        )


class PruebasSalud(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = HTTPServer(("127.0.0.1", 0), Manejador)
        cls.puerto = cls.servidor.server_port
        cls.hilo = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.hilo.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _consultar_ruta(self, ruta):
        conexion = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=5)
        try:
            conexion.request("GET", ruta)
            respuesta = conexion.getresponse()
            datos = json.loads(respuesta.read().decode("utf-8"))
            return respuesta.status, datos
        finally:
            conexion.close()

    def test_salud_maintenance_false(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "false"}):
            codigo, datos = self._consultar_ruta("/salud")
        self.assertEqual(codigo, 200)
        self.assertEqual(datos["estado"], "activo")

    def test_salud_maintenance_no_definida(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("MAINTENANCE_MODE", None)
            codigo, datos = self._consultar_ruta("/salud")
        self.assertEqual(codigo, 200)
        self.assertEqual(datos["estado"], "activo")

    def test_salud_maintenance_true(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "true"}):
            codigo, datos = self._consultar_ruta("/salud")
        self.assertEqual(codigo, 503)
        self.assertEqual(datos["estado"], "mantenimiento")

    def test_pedidos_limite_predeterminado(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("LIMITE_PEDIDOS", None)
            codigo, datos = self._consultar_ruta("/pedidos/limite")
        self.assertEqual(codigo, 200)
        self.assertEqual(datos["version"], APP_VERSION)
        self.assertEqual(datos["limite_pedidos"], LIMITE_PEDIDOS_PREDETERMINADO)

    def test_pedidos_limite_desde_variable_entorno(self):
        with patch.dict(os.environ, {"LIMITE_PEDIDOS": "5"}):
            codigo, datos = self._consultar_ruta("/pedidos/limite")
        self.assertEqual(codigo, 200)
        self.assertEqual(datos["version"], APP_VERSION)
        self.assertEqual(datos["limite_pedidos"], 5)


if __name__ == "__main__":
    unittest.main()

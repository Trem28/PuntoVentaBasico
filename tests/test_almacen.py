"""Pruebas de inventario y cobro sin abrir la ventana gráfica."""

import json
from pathlib import Path
import tempfile
import unittest

from punto_venta.almacen import Almacen


class PruebasAlmacen(unittest.TestCase):
    def setUp(self):
        self.carpeta_temporal = tempfile.TemporaryDirectory()
        self.archivo = Path(self.carpeta_temporal.name) / "tienda.json"
        self.almacen = Almacen(self.archivo)

    def tearDown(self):
        self.carpeta_temporal.cleanup()

    def test_venta_actualiza_inventario_y_se_guarda(self):
        venta = self.almacen.registrar_venta(
            [{"id": 1, "cantidad": 2}, {"id": 3, "cantidad": 1}],
            50,
        )

        self.assertEqual(venta["total"], 42.5)
        self.assertEqual(venta["cambio"], 7.5)
        self.assertEqual(self.almacen.listar_productos()[0]["stock"], 18)
        datos_guardados = json.loads(self.archivo.read_text(encoding="utf-8"))
        self.assertEqual(len(datos_guardados["ventas"]), 1)

    def test_pago_insuficiente_no_cambia_inventario(self):
        with self.assertRaisesRegex(ValueError, "no alcanza"):
            self.almacen.registrar_venta([{"id": 1, "cantidad": 2}], 1)

        self.assertEqual(self.almacen.listar_productos()[0]["stock"], 20)
        self.assertEqual(self.almacen.datos["ventas"], [])

    def test_stock_insuficiente_no_guarda_venta(self):
        with self.assertRaisesRegex(ValueError, "No hay suficiente stock"):
            self.almacen.registrar_venta([{"id": 5, "cantidad": 100}], 5000)

        self.assertEqual(self.almacen.listar_productos()[4]["stock"], 8)
        self.assertEqual(self.almacen.datos["ventas"], [])

    def test_carrito_vacio_no_se_cobra(self):
        with self.assertRaisesRegex(ValueError, "Agrega al menos un producto"):
            self.almacen.registrar_venta([], 100)


if __name__ == "__main__":
    unittest.main()

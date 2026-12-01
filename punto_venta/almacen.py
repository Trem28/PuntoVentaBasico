"""Lógica del inventario y registro de ventas."""

from copy import deepcopy
from datetime import datetime
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path


PRODUCTOS_INICIALES = [
    {"id": 1, "nombre": "Agua", "precio": 12.0, "stock": 20},
    {"id": 2, "nombre": "Café", "precio": 25.0, "stock": 15},
    {"id": 3, "nombre": "Galletas", "precio": 18.5, "stock": 12},
    {"id": 4, "nombre": "Jugo", "precio": 22.0, "stock": 10},
    {"id": 5, "nombre": "Sándwich", "precio": 45.0, "stock": 8},
]


class Almacen:
    """Lee y guarda el inventario y las ventas en un archivo JSON."""

    def __init__(self, ruta_archivo):
        self.ruta_archivo = Path(ruta_archivo)

        if self.ruta_archivo.exists():
            self.datos = self._leer_archivo()
        else:
            # Un archivo nuevo comienza con productos de ejemplo y sin ventas.
            self.datos = {"productos": PRODUCTOS_INICIALES, "ventas": []}
            self._guardar(self.datos)

        self._validar_estructura(self.datos)

    def listar_productos(self):
        """Devuelve una copia para que la interfaz no cambie el inventario."""
        return deepcopy(self.datos["productos"])

    def registrar_venta(self, productos_solicitados, dinero_recibido):
        """Valida, cobra y descuenta una venta completa."""
        cantidades = {}
        for producto in productos_solicitados:
            identificador = producto.get("id")
            cantidad = producto.get("cantidad")
            if not isinstance(identificador, int) or not isinstance(cantidad, int):
                raise ValueError("El producto y la cantidad deben ser válidos.")
            if cantidad <= 0:
                raise ValueError("La cantidad de cada producto debe ser mayor que cero.")
            cantidades[identificador] = cantidades.get(identificador, 0) + cantidad

        productos_por_id = {producto["id"]: producto for producto in self.datos["productos"]}
        detalle = []
        total = Decimal("0.00")

        # Comprobamos todas las existencias y el pago antes de modificar datos.
        # Así, una venta inválida no deja el inventario parcialmente actualizado.
        for identificador, cantidad in cantidades.items():
            producto = productos_por_id.get(identificador)
            if producto is None:
                raise ValueError("Uno de los productos ya no está en el inventario.")
            if cantidad > producto["stock"]:
                raise ValueError(f"No hay suficiente stock de {producto['nombre']}.")

            precio = self._convertir_a_decimal(producto["precio"])
            importe = precio * cantidad
            total += importe
            detalle.append(
                {
                    "id": identificador,
                    "nombre": producto["nombre"],
                    "cantidad": cantidad,
                    "precio": float(precio),
                    "importe": float(importe),
                }
            )

        if not detalle:
            raise ValueError("Agrega al menos un producto antes de cobrar.")

        recibido = self._convertir_a_decimal(dinero_recibido)
        if recibido < total:
            raise ValueError("El dinero recibido no alcanza para pagar la venta.")

        venta = {
            "id": self._siguiente_id_venta(),
            "fecha": datetime.now().astimezone().isoformat(timespec="seconds"),
            "productos": detalle,
            "total": float(total),
            "recibido": float(recibido),
            "cambio": float(recibido - total),
        }

        # Trabajamos sobre una copia y la guardamos antes de reemplazar el estado
        # actual para evitar cambios en memoria si falla la escritura del archivo.
        nuevos_datos = deepcopy(self.datos)
        for identificador, cantidad in cantidades.items():
            for producto in nuevos_datos["productos"]:
                if producto["id"] == identificador:
                    producto["stock"] -= cantidad
                    break
        nuevos_datos["ventas"].append(venta)
        self._guardar(nuevos_datos)
        self.datos = nuevos_datos
        return deepcopy(venta)

    def _leer_archivo(self):
        try:
            with self.ruta_archivo.open("r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except (OSError, json.JSONDecodeError) as error:
            raise ValueError(f"No se pudo leer el archivo de inventario: {error}") from error
        return datos

    def _guardar(self, datos):
        self.ruta_archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo_temporal = self.ruta_archivo.with_name(self.ruta_archivo.name + ".tmp")

        try:
            with archivo_temporal.open("w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=2)
                archivo.write("\n")
            # El reemplazo evita dejar un archivo JSON a medio escribir si el
            # programa se cierra durante el guardado.
            archivo_temporal.replace(self.ruta_archivo)
        except OSError:
            if archivo_temporal.exists():
                archivo_temporal.unlink()
            raise

    @staticmethod
    def _convertir_a_decimal(valor):
        try:
            numero = Decimal(str(valor))
        except (InvalidOperation, ValueError) as error:
            raise ValueError("El precio y el pago deben ser números válidos.") from error
        if not numero.is_finite() or numero < 0:
            raise ValueError("El precio y el pago deben ser números válidos.")
        return numero

    @staticmethod
    def _validar_estructura(datos):
        if not isinstance(datos, dict):
            raise ValueError("El archivo de inventario no tiene un formato válido.")
        productos = datos.get("productos")
        ventas = datos.get("ventas")
        if not isinstance(productos, list) or not isinstance(ventas, list):
            raise ValueError("El archivo debe contener listas de productos y ventas.")
        for producto in productos:
            if (
                not isinstance(producto, dict)
                or not isinstance(producto.get("id"), int)
                or not isinstance(producto.get("nombre"), str)
                or not isinstance(producto.get("stock"), int)
                or producto["stock"] < 0
            ):
                raise ValueError("Hay un producto con datos inválidos en el inventario.")
            Almacen._convertir_a_decimal(producto.get("precio"))

    def _siguiente_id_venta(self):
        # El siguiente número se calcula con el mayor ID guardado para no
        # reutilizar identificadores aunque se borre una venta del archivo.
        return max((venta.get("id", 0) for venta in self.datos["ventas"]), default=0) + 1

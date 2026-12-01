# Punto de venta básico

Aplicación de escritorio hecha con Python y Tkinter para agregar productos al carrito, cobrar en efectivo y guardar las ventas y existencias.

## Requisitos

- Python 3.10 o posterior.
- Tkinter, que normalmente viene incluido con Python.

No se necesitan instalar paquetes adicionales.

## Cómo iniciar

Desde la carpeta del proyecto, ejecuta:

```powershell
python main.py
```

También puedes abrir el proyecto en PyCharm y ejecutar `main.py`.

## Cómo usar

1. Selecciona un producto y presiona **Agregar al carrito**. También puedes hacer doble clic en el producto.
2. Indica cuántas unidades quieres agregar.
3. Si lo necesitas, selecciona un artículo del carrito y presiona **Quitar 1 unidad** o **Vaciar carrito**.
4. Presiona **Cobrar venta** e indica el efectivo recibido. La aplicación muestra el cambio y actualiza las existencias.

Los productos de ejemplo se guardan en `data/tienda.json`. Ese mismo archivo conserva el inventario actualizado y el historial de ventas; puedes respaldarlo copiándolo.

## Ejecutar las pruebas

```powershell
python -m unittest discover -v
```

## Estructura

```text
data/
  tienda.json          # Productos, existencias e historial de ventas
punto_venta/
  almacen.py           # Lectura, escritura e inventario de las ventas
  interfaz.py          # Ventana y acciones del usuario
tests/
  test_almacen.py      # Pruebas de inventario y cobro
main.py                # Inicio de la aplicación
```

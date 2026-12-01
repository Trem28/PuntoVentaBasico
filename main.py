"""Punto de entrada de la aplicación de punto de venta."""

from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from punto_venta.almacen import Almacen
from punto_venta.interfaz import PuntoDeVenta


def main():
    # Guardamos los datos junto al programa para que las ventas se conserven
    # aunque se inicie la aplicación desde otra carpeta.
    archivo_datos = Path(__file__).resolve().parent / "data" / "tienda.json"

    try:
        almacen = Almacen(archivo_datos)
    except (OSError, ValueError) as error:
        # Si los datos no se pueden leer, avisamos en lugar de iniciar con
        # un inventario vacío que podría hacer perder información.
        ventana = tk.Tk()
        ventana.withdraw()
        messagebox.showerror("No se pudo iniciar", str(error))
        ventana.destroy()
        return

    ventana = tk.Tk()
    PuntoDeVenta(ventana, almacen)
    ventana.mainloop()


if __name__ == "__main__":
    main()

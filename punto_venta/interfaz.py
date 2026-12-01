"""Ventana de caja y acciones del usuario."""

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk


class PuntoDeVenta:
    """Construye la pantalla y conecta los botones con el inventario."""

    def __init__(self, ventana, almacen):
        self.ventana = ventana
        self.almacen = almacen
        self.carrito = {}
        self.ventana.title("Punto de venta básico")
        self.ventana.geometry("900x560")
        self.ventana.minsize(760, 480)

        self._crear_interfaz()
        self._actualizar_productos()
        self._actualizar_carrito()

    def _crear_interfaz(self):
        contenedor = ttk.Frame(self.ventana, padding=16)
        contenedor.pack(fill="both", expand=True)
        contenedor.columnconfigure(0, weight=1)
        contenedor.columnconfigure(1, weight=1)
        contenedor.rowconfigure(1, weight=1)

        ttk.Label(
            contenedor, text="Punto de venta", font=("Segoe UI", 20, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        ttk.Label(contenedor, text="Productos disponibles").grid(
            row=1, column=0, sticky="nw", pady=(0, 6)
        )
        ttk.Label(contenedor, text="Carrito de compra").grid(
            row=1, column=1, sticky="nw", padx=(16, 0), pady=(0, 6)
        )

        self.tabla_productos = ttk.Treeview(
            contenedor,
            columns=("nombre", "precio", "stock"),
            show="headings",
            selectmode="browse",
            height=14,
        )
        self.tabla_productos.heading("nombre", text="Producto")
        self.tabla_productos.heading("precio", text="Precio")
        self.tabla_productos.heading("stock", text="Existencias")
        self.tabla_productos.column("nombre", width=150)
        self.tabla_productos.column("precio", width=90, anchor="e")
        self.tabla_productos.column("stock", width=90, anchor="center")
        self.tabla_productos.grid(row=2, column=0, sticky="nsew")
        self.tabla_productos.bind("<Double-1>", lambda evento: self._agregar_producto())

        panel_carrito = ttk.Frame(contenedor)
        panel_carrito.grid(row=2, column=1, sticky="nsew", padx=(16, 0))
        panel_carrito.rowconfigure(0, weight=1)
        panel_carrito.columnconfigure(0, weight=1)

        self.tabla_carrito = ttk.Treeview(
            panel_carrito,
            columns=("nombre", "cantidad", "importe"),
            show="headings",
            selectmode="browse",
            height=14,
        )
        self.tabla_carrito.heading("nombre", text="Producto")
        self.tabla_carrito.heading("cantidad", text="Cant.")
        self.tabla_carrito.heading("importe", text="Importe")
        self.tabla_carrito.column("nombre", width=145)
        self.tabla_carrito.column("cantidad", width=55, anchor="center")
        self.tabla_carrito.column("importe", width=95, anchor="e")
        self.tabla_carrito.grid(row=0, column=0, sticky="nsew")

        botones_productos = ttk.Frame(contenedor)
        botones_productos.grid(row=3, column=0, sticky="w", pady=(8, 0))
        ttk.Button(
            botones_productos, text="Agregar al carrito", command=self._agregar_producto
        ).pack(side="left")

        botones_carrito = ttk.Frame(panel_carrito)
        botones_carrito.grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Button(
            botones_carrito, text="Quitar 1 unidad", command=self._quitar_unidad
        ).pack(side="left")
        ttk.Button(
            botones_carrito, text="Vaciar carrito", command=self._vaciar_carrito
        ).pack(side="left", padx=(8, 0))

        pie = ttk.Frame(contenedor)
        pie.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(20, 0))
        pie.columnconfigure(0, weight=1)
        self.etiqueta_total = ttk.Label(pie, text="Total: $0.00", font=("Segoe UI", 16, "bold"))
        self.etiqueta_total.grid(row=0, column=0, sticky="w")
        ttk.Button(pie, text="Cobrar venta", command=self._cobrar_venta).grid(
            row=0, column=1, sticky="e"
        )

    def _actualizar_productos(self):
        # Se vuelve a leer el stock después de cada venta para mostrar siempre
        # las existencias más recientes.
        for elemento in self.tabla_productos.get_children():
            self.tabla_productos.delete(elemento)
        for producto in self.almacen.listar_productos():
            self.tabla_productos.insert(
                "",
                "end",
                iid=str(producto["id"]),
                values=(
                    producto["nombre"],
                    self._dinero(producto["precio"]),
                    producto["stock"],
                ),
            )

    def _actualizar_carrito(self):
        for elemento in self.tabla_carrito.get_children():
            self.tabla_carrito.delete(elemento)

        productos = {producto["id"]: producto for producto in self.almacen.listar_productos()}
        total = 0.0
        for identificador, cantidad in self.carrito.items():
            producto = productos[identificador]
            importe = producto["precio"] * cantidad
            total += importe
            self.tabla_carrito.insert(
                "",
                "end",
                iid=str(identificador),
                values=(producto["nombre"], cantidad, self._dinero(importe)),
            )
        self.etiqueta_total.configure(text=f"Total: {self._dinero(total)}")

    def _agregar_producto(self):
        seleccion = self.tabla_productos.selection()
        if not seleccion:
            messagebox.showinfo("Selecciona un producto", "Elige un producto de la lista.")
            return

        identificador = int(seleccion[0])
        producto = next(
            producto
            for producto in self.almacen.listar_productos()
            if producto["id"] == identificador
        )
        disponible = producto["stock"] - self.carrito.get(identificador, 0)
        if disponible <= 0:
            messagebox.showwarning("Sin existencias", "No quedan más unidades disponibles.")
            return

        cantidad = simpledialog.askinteger(
            "Agregar al carrito",
            f"¿Cuántas unidades de {producto['nombre']} deseas agregar?",
            initialvalue=1,
            minvalue=1,
            maxvalue=disponible,
            parent=self.ventana,
        )
        if cantidad is None:
            return

        self.carrito[identificador] = self.carrito.get(identificador, 0) + cantidad
        self._actualizar_carrito()

    def _quitar_unidad(self):
        seleccion = self.tabla_carrito.selection()
        if not seleccion:
            messagebox.showinfo("Selecciona un producto", "Elige un producto del carrito.")
            return

        identificador = int(seleccion[0])
        self.carrito[identificador] -= 1
        if self.carrito[identificador] == 0:
            del self.carrito[identificador]
        self._actualizar_carrito()

    def _vaciar_carrito(self):
        self.carrito.clear()
        self._actualizar_carrito()

    def _cobrar_venta(self):
        if not self.carrito:
            messagebox.showinfo("Carrito vacío", "Agrega productos antes de cobrar.")
            return

        total = sum(
            producto["precio"] * cantidad
            for producto in self.almacen.listar_productos()
            for identificador, cantidad in self.carrito.items()
            if producto["id"] == identificador
        )
        recibido = simpledialog.askfloat(
            "Cobrar venta",
            f"Total: {self._dinero(total)}\n¿Cuánto dinero recibiste?",
            minvalue=0,
            parent=self.ventana,
        )
        if recibido is None:
            return

        try:
            venta = self.almacen.registrar_venta(
                [
                    {"id": identificador, "cantidad": cantidad}
                    for identificador, cantidad in self.carrito.items()
                ],
                recibido,
            )
        except (OSError, ValueError) as error:
            messagebox.showerror("No se pudo completar la venta", str(error))
            return

        # Limpiamos la compra solo después de confirmar que quedó guardada.
        self.carrito.clear()
        self._actualizar_productos()
        self._actualizar_carrito()
        messagebox.showinfo(
            f"Venta #{venta['id']} completada",
            f"Total: {self._dinero(venta['total'])}\n"
            f"Recibido: {self._dinero(venta['recibido'])}\n"
            f"Cambio: {self._dinero(venta['cambio'])}",
        )

    @staticmethod
    def _dinero(cantidad):
        return f"${cantidad:,.2f}"

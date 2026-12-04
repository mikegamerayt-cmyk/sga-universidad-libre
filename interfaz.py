"""Interfaz gráfica del SGA (extra) hecha con Tkinter.

Usa los MISMOS gestores y la MISMA base de datos que main.py;
solo cambia la forma de mostrar las cosas (ventanas en vez de consola).
Ejecutar:  python interfaz.py
"""

import tkinter as tk
from tkinter import messagebox, ttk

from main import crear_gestores
from modelos.curso import Curso
from modelos.docente import Docente
from modelos.estudiante import Estudiante

AZUL = "#12263A"
AZUL_2 = "#1C3550"
PAPEL = "#F6F5F0"
VERDE = "#2E7D5B"
AMBAR = "#E0A82E"
FUENTE = ("Segoe UI", 11)


def seguro(funcion):
    """Decorador: muestra los errores en una ventanita en vez de cerrar el programa."""

    def envoltura(*args):
        try:
            funcion(*args)
        except (ValueError, TypeError) as error:
            messagebox.showerror("Dato inválido", str(error))
        except ConnectionError as error:
            messagebox.showerror("Base de datos", str(error))

    return envoltura


class InterfazSGA(tk.Tk):
    """Ventana principal con menú lateral y una pantalla por opción."""

    def __init__(self):
        super().__init__()
        self.title("SGA | Sistema de Gestión Académica - Universidad Libre")
        self.geometry("1280x740")
        self.configure(bg=PAPEL)
        self.est, self.doc, self.cur = crear_gestores()
        self.__estilos()
        self.__menu_lateral()
        self.contenido = tk.Frame(self, bg=PAPEL)
        self.contenido.pack(side="left", fill="both", expand=True, padx=24, pady=20)
        self.pantalla_actual = self.pantalla_estudiantes
        self.pantalla_estudiantes()

    # ------------------------------------------------------------ apariencia
    def __estilos(self):
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure("Treeview", font=FUENTE, rowheight=28, background="white")
        estilo.configure(
            "Treeview.Heading", font=("Segoe UI", 11, "bold"), background=AZUL, foreground="white"
        )
        estilo.map("Treeview", background=[("selected", VERDE)])
        estilo.configure("TCombobox", padding=4)

    def __menu_lateral(self):
        lateral = tk.Frame(self, bg=AZUL, width=230)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        tk.Label(lateral, text="SGA", font=("Segoe UI", 30, "bold"), fg=AMBAR, bg=AZUL).pack(
            pady=(30, 0)
        )
        tk.Label(
            lateral, text="Sistema de Gestión\nAcadémica", font=FUENTE, fg="#BFCAD6", bg=AZUL
        ).pack(pady=(0, 30))
        opciones = [
            ("Estudiantes", self.pantalla_estudiantes),
            ("Cursos y docentes", self.pantalla_cursos),
            ("Matrículas y notas", self.pantalla_matriculas),
            ("Reportes", self.pantalla_reportes),
        ]
        for texto, accion in opciones:
            tk.Button(
                lateral,
                text=texto,
                command=accion,
                font=("Segoe UI", 12),
                fg="white",
                bg=AZUL_2,
                activebackground=VERDE,
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=20,
                pady=10,
                cursor="hand2",
            ).pack(fill="x", padx=14, pady=4)
        tk.Button(
            lateral,
            text="↻  Recargar datos",
            command=self.recargar,
            font=("Segoe UI", 11, "bold"),
            fg=AZUL,
            bg=AMBAR,
            activebackground=VERDE,
            relief="flat",
            pady=8,
            cursor="hand2",
        ).pack(fill="x", padx=14, pady=(24, 4))
        estado = "Conectado a MySQL" if self.__hay_bd() else "Sin base de datos (memoria)"
        tk.Label(lateral, text=estado, font=("Segoe UI", 9), fg="#7FD1AE", bg=AZUL).pack(
            side="bottom", pady=16
        )

    @seguro
    def recargar(self):
        """Vuelve a leer todo desde MySQL (por si se cambió algo en Workbench)."""
        self.est, self.doc, self.cur = crear_gestores()
        self.pantalla_actual()

    @staticmethod
    def __hay_bd():
        try:
            # pylint: disable=import-outside-toplevel
            from database.conexion import obtener_conexion

            obtener_conexion().close()
            return True
        except (ConnectionError, ImportError):
            return False

    # ------------------------------------------------------------ ayudas
    def __limpiar(self, titulo):
        self.pantalla_actual = {
            "Estudiantes": self.pantalla_estudiantes,
            "Cursos y docentes": self.pantalla_cursos,
            "Matrículas y notas": self.pantalla_matriculas,
            "Reportes": self.pantalla_reportes,
        }[titulo]
        for hijo in self.contenido.winfo_children():
            hijo.destroy()
        tk.Label(
            self.contenido, text=titulo, font=("Segoe UI", 22, "bold"), fg=AZUL, bg=PAPEL
        ).pack(anchor="w", pady=(0, 12))

    def __formulario(self, titulo, campos):
        """Crea un recuadro con etiquetas y cajas de texto; retorna (marco, dict de entradas)."""
        marco = tk.LabelFrame(
            self.contenido,
            text=titulo,
            font=("Segoe UI", 11, "bold"),
            fg=VERDE,
            bg=PAPEL,
            padx=12,
            pady=8,
        )
        marco.pack(fill="x", pady=6)
        entradas = {}
        for i, campo in enumerate(campos):
            tk.Label(marco, text=campo, font=FUENTE, bg=PAPEL).grid(
                row=i // 3, column=(i % 3) * 2, sticky="w", padx=4, pady=4
            )
            caja = tk.Entry(marco, font=FUENTE, width=18)
            caja.grid(row=i // 3, column=(i % 3) * 2 + 1, padx=4, pady=4)
            entradas[campo] = caja
        return marco, entradas

    @staticmethod
    def __boton(padre, texto, accion, color=VERDE, **grid):
        boton = tk.Button(
            padre,
            text=texto,
            command=accion,
            font=("Segoe UI", 11, "bold"),
            fg="white",
            bg=color,
            relief="flat",
            padx=14,
            pady=4,
            cursor="hand2",
        )
        boton.grid(**grid)
        return boton

    def __tabla(self, columnas, alto=10):
        tabla = ttk.Treeview(self.contenido, columns=columnas, show="headings", height=alto)
        for col in columnas:
            tabla.heading(col, text=col)
            tabla.column(col, width=140, anchor="w")
        tabla.pack(fill="both", expand=True, pady=8)
        return tabla

    @staticmethod
    def __leer(entradas):
        return {campo: caja.get().strip() for campo, caja in entradas.items()}

    # ------------------------------------------------------------ 1. estudiantes
    def pantalla_estudiantes(self):
        """Registrar, ver y eliminar estudiantes."""
        self.__limpiar("Estudiantes")
        campos = ["Identificación", "Nombre", "Email", "Código", "Programa"]
        marco, self.ent_est = self.__formulario("Nuevo estudiante", campos)
        self.__boton(marco, "Registrar", self.registrar_estudiante, row=1, column=4, columnspan=2)
        self.tabla_est = self.__tabla(["ID", "Nombre", "Email", "Código", "Programa", "Promedio"])
        acciones = tk.Frame(self.contenido, bg=PAPEL)
        acciones.pack(anchor="w")
        self.__boton(
            acciones, "Eliminar seleccionado", self.eliminar_estudiante, "#B23A48", row=0, column=0
        )
        self.refrescar_estudiantes()

    def refrescar_estudiantes(self):
        """Vuelve a llenar la tabla con los estudiantes del gestor."""
        self.tabla_est.delete(*self.tabla_est.get_children())
        for e in self.est.listar():
            self.tabla_est.insert(
                "",
                "end",
                values=(
                    e.get_id(),
                    e.get_nombre(),
                    e.get_email(),
                    e.get_codigo(),
                    e.get_programa(),
                    f"{e.get_promedio():.2f}",
                ),
            )

    @seguro
    def registrar_estudiante(self):
        """Crea el Estudiante (los setters validan) y lo registra en el gestor."""
        d = self.__leer(self.ent_est)
        estudiante = Estudiante(
            d["Identificación"], d["Nombre"], d["Email"], d["Código"], d["Programa"]
        )
        self.est.registrar(estudiante)
        for caja in self.ent_est.values():
            caja.delete(0, "end")
        self.refrescar_estudiantes()
        messagebox.showinfo("Listo", f"Estudiante {estudiante.get_nombre()} registrado")

    @seguro
    def eliminar_estudiante(self):
        """Elimina al estudiante seleccionado en la tabla."""
        seleccion = self.tabla_est.selection()
        if not seleccion:
            raise ValueError("Seleccione un estudiante de la tabla")
        id_est = str(self.tabla_est.item(seleccion[0])["values"][0])
        if messagebox.askyesno("Confirmar", f"¿Eliminar al estudiante {id_est} y sus matrículas?"):
            self.est.eliminar(id_est)
            self.cur.quitar_matriculas_de(id_est)
            self.refrescar_estudiantes()

    # ------------------------------------------------------------ 2. cursos
    def pantalla_cursos(self):
        """Crear cursos, registrar docentes y asignarlos."""
        self.__limpiar("Cursos y docentes")
        marco_c, self.ent_cur = self.__formulario(
            "Nuevo curso", ["Código", "Nombre", "Créditos", "Cupo"]
        )
        self.__boton(marco_c, "Crear curso", self.crear_curso, row=1, column=4, columnspan=2)
        marco_d, self.ent_doc = self.__formulario(
            "Nuevo docente", ["Identificación", "Nombre", "Email", "Especialidad", "Título"]
        )
        self.__boton(
            marco_d, "Registrar docente", self.registrar_docente, row=1, column=4, columnspan=2
        )
        asignar = tk.LabelFrame(
            self.contenido,
            text="Asignar docente a curso",
            font=("Segoe UI", 11, "bold"),
            fg=VERDE,
            bg=PAPEL,
            padx=12,
            pady=8,
        )
        asignar.pack(fill="x", pady=6)
        self.combo_doc = ttk.Combobox(asignar, state="readonly", width=30, font=FUENTE)
        self.combo_cur_asig = ttk.Combobox(asignar, state="readonly", width=30, font=FUENTE)
        self.combo_doc.grid(row=0, column=0, padx=4)
        self.combo_cur_asig.grid(row=0, column=1, padx=4)
        self.__boton(asignar, "Asignar", self.asignar_docente, row=0, column=2, padx=8)
        self.tabla_cur = self.__tabla(
            ["Código", "Nombre", "Créditos", "Cupo", "Inscritos", "Docente"], 7
        )
        self.refrescar_cursos()

    def refrescar_cursos(self):
        """Actualiza la tabla de cursos y las listas desplegables."""
        self.tabla_cur.delete(*self.tabla_cur.get_children())
        for c in self.cur.listar_cursos():
            docente = c.get_docente().get_nombre() if c.get_docente() else "Sin asignar"
            inscritos = len(self.cur.inscritos(c.get_codigo()))
            self.tabla_cur.insert(
                "",
                "end",
                values=(
                    c.get_codigo(),
                    c.get_nombre(),
                    c.get_creditos(),
                    c.get_cupo_maximo(),
                    inscritos,
                    docente,
                ),
            )
        self.combo_doc["values"] = [f"{d.get_id()} - {d.get_nombre()}" for d in self.doc.listar()]
        self.combo_cur_asig["values"] = [
            f"{c.get_codigo()} - {c.get_nombre()}" for c in self.cur.listar_cursos()
        ]

    @seguro
    def crear_curso(self):
        """Crea el curso con los datos del formulario."""
        d = self.__leer(self.ent_cur)
        curso = Curso(d["Código"], d["Nombre"], d["Créditos"] or 3, d["Cupo"] or 30)
        self.cur.crear_curso(curso)
        self.refrescar_cursos()
        messagebox.showinfo("Listo", f"Curso {curso.get_codigo()} creado")

    @seguro
    def registrar_docente(self):
        """Registra el docente con los datos del formulario."""
        d = self.__leer(self.ent_doc)
        docente = Docente(
            d["Identificación"], d["Nombre"], d["Email"], d["Especialidad"], d["Título"]
        )
        self.doc.registrar(docente)
        self.refrescar_cursos()
        messagebox.showinfo("Listo", f"Docente {docente.get_nombre()} registrado")

    @seguro
    def asignar_docente(self):
        """Asociación Curso — Docente."""
        if not self.combo_doc.get() or not self.combo_cur_asig.get():
            raise ValueError("Elija un docente y un curso")
        docente = self.doc.buscar(self.combo_doc.get().split(" - ")[0])
        self.cur.asignar_docente(self.combo_cur_asig.get().split(" - ")[0], docente)
        self.refrescar_cursos()

    # ------------------------------------------------------------ 3. matrículas
    def pantalla_matriculas(self):
        """Matricular y registrar notas."""
        self.__limpiar("Matrículas y notas")
        marco = tk.LabelFrame(
            self.contenido,
            text="Matricular y calificar",
            font=("Segoe UI", 11, "bold"),
            fg=VERDE,
            bg=PAPEL,
            padx=12,
            pady=8,
        )
        marco.pack(fill="x", pady=6)
        tk.Label(marco, text="Estudiante", font=FUENTE, bg=PAPEL).grid(row=0, column=0, sticky="w")
        tk.Label(marco, text="Curso", font=FUENTE, bg=PAPEL).grid(row=0, column=2, sticky="w")
        self.combo_est = ttk.Combobox(marco, state="readonly", width=24, font=FUENTE)
        self.combo_cur = ttk.Combobox(marco, state="readonly", width=24, font=FUENTE)
        self.combo_est.grid(row=0, column=1, padx=4, pady=4)
        self.combo_cur.grid(row=0, column=3, padx=4, pady=4)
        self.__boton(marco, "Matricular", self.matricular, row=0, column=4, padx=8)
        tk.Label(marco, text="Actividad", font=FUENTE, bg=PAPEL).grid(row=1, column=0, sticky="w")
        tk.Label(marco, text="Nota (0.0 - 5.0)", font=FUENTE, bg=PAPEL).grid(
            row=1, column=2, sticky="w"
        )
        self.ent_act = tk.Entry(marco, font=FUENTE, width=26)
        self.ent_nota = tk.Entry(marco, font=FUENTE, width=26)
        self.ent_act.grid(row=1, column=1, padx=4, pady=4)
        self.ent_nota.grid(row=1, column=3, padx=4, pady=4)
        self.__boton(marco, "Registrar nota", self.calificar, AMBAR, row=1, column=4, padx=8)
        self.tabla_mat = self.__tabla(["Estudiante", "Curso", "Notas", "Promedio", "Estado"])
        self.refrescar_matriculas()

    def refrescar_matriculas(self):
        """Actualiza la tabla de matrículas y las listas desplegables."""
        self.combo_est["values"] = [f"{e.get_id()} - {e.get_nombre()}" for e in self.est.listar()]
        self.combo_cur["values"] = [
            f"{c.get_codigo()} - {c.get_nombre()}" for c in self.cur.listar_cursos()
        ]
        self.tabla_mat.delete(*self.tabla_mat.get_children())
        for e in self.est.listar():
            for m in self.cur.matriculas_de(e.get_id()):
                notas = ", ".join(c.mostrar_info() for c in m.get_calificaciones()) or "Sin notas"
                estado = m.estado() if hasattr(m, "estado") else ""
                self.tabla_mat.insert(
                    "",
                    "end",
                    values=(
                        e.get_nombre(),
                        m.get_codigo_curso(),
                        notas,
                        f"{m.promedio():.2f}",
                        estado,
                    ),
                )

    def __elegidos(self):
        if not self.combo_est.get() or not self.combo_cur.get():
            raise ValueError("Elija un estudiante y un curso")
        return self.combo_est.get().split(" - ")[0], self.combo_cur.get().split(" - ")[0]

    @seguro
    def matricular(self):
        """Matricula al estudiante elegido en el curso elegido."""
        id_est, codigo = self.__elegidos()
        self.cur.matricular(self.est.buscar(id_est), codigo)
        self.refrescar_matriculas()

    @seguro
    def calificar(self):
        """Registra una nota; la Calificacion valida que esté entre 0.0 y 5.0."""
        id_est, codigo = self.__elegidos()
        nota = self.ent_nota.get().strip().replace(",", ".")
        self.cur.registrar_calificacion(id_est, codigo, self.ent_act.get(), nota)
        self.ent_act.delete(0, "end")
        self.ent_nota.delete(0, "end")
        self.refrescar_matriculas()

    # ------------------------------------------------------------ 4. reportes
    def pantalla_reportes(self):
        """POLIMORFISMO: el mismo mostrar_info() en docentes y estudiantes."""
        self.__limpiar("Reportes")
        tk.Label(
            self.contenido,
            text="Comunidad universitaria (polimorfismo con mostrar_info)",
            font=("Segoe UI", 12, "bold"),
            fg=VERDE,
            bg=PAPEL,
        ).pack(anchor="w")
        texto = tk.Text(self.contenido, font=("Consolas", 10), bg=AZUL, fg="#E6EDF3", height=22)
        texto.pack(fill="both", expand=True, pady=8)
        personas = self.doc.listar() + self.est.listar()
        texto.insert("end", f"Total miembros: {len(personas)}\n\n")
        for persona in personas:
            texto.insert("end", f"({persona.get_rol()}) {persona.mostrar_info()}\n\n")
        texto.configure(state="disabled")


if __name__ == "__main__":
    InterfazSGA().mainloop()

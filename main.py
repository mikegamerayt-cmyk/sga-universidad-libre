"""SGA - Sistema de Gestión Académica | Universidad Libre.

Punto de entrada del programa: menú de consola conectado a MySQL.
Ejecutar desde la carpeta del proyecto:  python main.py
"""

from modelos.curso import Curso
from modelos.docente import Docente
from modelos.estudiante import Estudiante
from servicios.gestor_cursos import GestorCursos
from servicios.gestor_docentes import GestorDocentes
from servicios.gestor_estudiantes import GestorEstudiantes

LINEA = "=" * 60


# ================================================================ entradas
def leer_texto(mensaje: str, obligatorio: bool = True) -> str:
    """Pide un texto; si es obligatorio no deja pasar vacíos."""
    while True:
        valor = input(mensaje).strip()
        if valor or not obligatorio:
            return valor
        print("  ⚠ Este campo es obligatorio.")


def leer_numero(mensaje: str, tipo=float, defecto=None):
    """Pide un número (int o float) sin dejar que el programa se caiga."""
    while True:
        valor = input(mensaje).strip()
        if not valor and defecto is not None:
            return defecto
        try:
            return tipo(valor.replace(",", "."))
        except ValueError:
            print("  ⚠ Debe ingresar un número válido.")


def pausar() -> None:
    """Espera un Enter para que el usuario alcance a leer."""
    input("\nPresione Enter para continuar...")


# ================================================================ arranque
def crear_gestores():
    """Intenta conectarse a MySQL; si no se puede, trabaja en memoria."""
    try:
        # pylint: disable=import-outside-toplevel
        from database.conexion import obtener_conexion
        from servicios.curso_repositorio import CursoRepositorio
        from servicios.docente_repositorio import DocenteRepositorio
        from servicios.estudiante_repositorio import EstudianteRepositorio
        from servicios.matricula_repositorio import MatriculaRepositorio

        obtener_conexion().close()
    except (ConnectionError, ImportError) as error:
        print(f"⚠ {error}\n⚠ Se trabajará SIN base de datos (los datos no se guardan).")
        return GestorEstudiantes(), GestorDocentes(), GestorCursos()
    estudiantes = GestorEstudiantes(EstudianteRepositorio())
    docentes = GestorDocentes(DocenteRepositorio())
    cursos = GestorCursos(CursoRepositorio(), MatriculaRepositorio())
    estudiantes.cargar()
    docentes.cargar()
    cursos.cargar(docentes.por_id(), estudiantes.por_id())
    print(f"✔ Conectado a MySQL. Estudiantes cargados: {estudiantes.cantidad()}")
    return estudiantes, docentes, cursos


class MenuSGA:  # pylint: disable=too-many-public-methods
    """Menú principal. Cada opción llama a los gestores, nunca a SQL.

    Tiene un método por cada opción del menú (por eso son varios, pero cortos).
    """

    def __init__(self, gestor_est, gestor_doc, gestor_cur):
        self.__est = gestor_est
        self.__doc = gestor_doc
        self.__cur = gestor_cur

    # ------------------------------------------------------------ bucle
    def ejecutar(self) -> None:
        """Bucle while True con las 5 opciones del enunciado."""
        opciones = {
            "1": self.menu_estudiantes,
            "2": self.menu_cursos,
            "3": self.menu_matriculas,
            "4": self.menu_reportes,
        }
        while True:
            print(f"\n{LINEA}\n   SGA - SISTEMA DE GESTIÓN ACADÉMICA | U. LIBRE\n{LINEA}")
            print(
                "1. Estudiantes\n2. Cursos y docentes\n3. Matrículas y notas"
                "\n4. Reportes\n5. Salir"
            )
            opcion = input("Seleccione una opción: ").strip()
            if opcion == "5":
                print("¡Hasta pronto!")
                break
            if opcion in opciones:
                self.__ejecutar_seguro(opciones[opcion])
            else:
                print("  ⚠ Opción inválida, intente de nuevo.")

    def __ejecutar_seguro(self, accion) -> None:
        """Atrapa los errores para que el menú nunca se caiga."""
        try:
            accion()
        except (ValueError, TypeError) as error:
            print(f"  ✖ Error de datos: {error}")
        except ConnectionError as error:
            print(f"  ✖ Error de base de datos: {error}")
        except KeyboardInterrupt:
            print("\n  Operación cancelada.")

    def __submenu(self, titulo: str, opciones: list) -> None:
        """Muestra un submenú [(texto, función)] y ejecuta la elegida."""
        print(f"\n--- {titulo} ---")
        for i, (texto, _) in enumerate(opciones, start=1):
            print(f"{i}. {texto}")
        print("0. Volver")
        eleccion = input("Opción: ").strip()
        if eleccion == "0":
            return
        if eleccion.isdigit() and 1 <= int(eleccion) <= len(opciones):
            self.__ejecutar_seguro(opciones[int(eleccion) - 1][1])
            pausar()
        else:
            print("  ⚠ Opción inválida.")

    # ------------------------------------------------------------ 1. estudiantes
    def menu_estudiantes(self) -> None:
        """Submenú de estudiantes."""
        self.__submenu(
            "ESTUDIANTES",
            [
                ("Registrar estudiante", self.registrar_estudiante),
                ("Listar estudiantes", self.listar_estudiantes),
                ("Buscar estudiante", self.buscar_estudiante),
                ("Eliminar estudiante", self.eliminar_estudiante),
            ],
        )

    def registrar_estudiante(self) -> None:
        """Pide los datos y registra el estudiante."""
        estudiante = Estudiante(
            leer_texto("Identificación: "),
            leer_texto("Nombre: "),
            leer_texto("Email: "),
            leer_texto("Código estudiantil: "),
            leer_texto("Programa: ", obligatorio=False),
        )
        self.__est.registrar(estudiante)
        print(f"  ✔ Registrado: {estudiante.mostrar_info()}")

    def listar_estudiantes(self) -> None:
        """Muestra todos los estudiantes."""
        lista = self.__est.listar()
        if not lista:
            print("  No hay estudiantes registrados.")
        for estudiante in lista:
            print(" ", estudiante.mostrar_info())

    def buscar_estudiante(self) -> None:
        """Busca por identificación."""
        estudiante = self.__est.buscar(leer_texto("Identificación: "))
        print(" ", estudiante.mostrar_info() if estudiante else "No encontrado.")

    def eliminar_estudiante(self) -> None:
        """Elimina al estudiante y sus matrículas."""
        id_est = leer_texto("Identificación a eliminar: ")
        if self.__est.eliminar(id_est):
            self.__cur.quitar_matriculas_de(id_est)
            print("  ✔ Estudiante eliminado (con sus matrículas).")
        else:
            print("  No existe ese estudiante.")

    # ------------------------------------------------------------ 2. cursos
    def menu_cursos(self) -> None:
        """Submenú de cursos y docentes."""
        self.__submenu(
            "CURSOS Y DOCENTES",
            [
                ("Crear curso", self.crear_curso),
                ("Listar cursos", self.listar_cursos),
                ("Registrar docente", self.registrar_docente),
                ("Listar docentes", self.listar_docentes),
                ("Asignar docente a curso", self.asignar_docente),
                ("Eliminar docente", self.eliminar_docente),
            ],
        )

    def crear_curso(self) -> None:
        """Pide los datos y crea el curso."""
        curso = Curso(
            leer_texto("Código del curso: "),
            leer_texto("Nombre: "),
            leer_numero("Créditos [3]: ", int, 3),
            leer_numero("Cupo máximo [30]: ", int, 30),
        )
        self.__cur.crear_curso(curso)
        print(f"  ✔ Creado: {curso.mostrar_info()}")

    def listar_cursos(self) -> None:
        """Muestra los cursos con sus inscritos."""
        cursos = self.__cur.listar_cursos()
        if not cursos:
            print("  No hay cursos registrados.")
        for curso in cursos:
            inscritos = len(self.__cur.inscritos(curso.get_codigo()))
            print(f"  {curso.mostrar_info()} | Inscritos: {inscritos}")

    def registrar_docente(self) -> None:
        """Pide los datos y registra el docente."""
        docente = Docente(
            leer_texto("Identificación: "),
            leer_texto("Nombre: "),
            leer_texto("Email: "),
            leer_texto("Especialidad: "),
            leer_texto("Título: ", obligatorio=False),
        )
        self.__doc.registrar(docente)
        print(f"  ✔ Registrado: {docente.mostrar_info()}")

    def listar_docentes(self) -> None:
        """Muestra los docentes."""
        docentes = self.__doc.listar()
        if not docentes:
            print("  No hay docentes registrados.")
        for docente in docentes:
            print(" ", docente.mostrar_info())

    def asignar_docente(self) -> None:
        """Asociación Curso — Docente."""
        docente = self.__doc.buscar(leer_texto("Identificación del docente: "))
        if docente is None:
            raise ValueError("No existe ese docente")
        curso = self.__cur.asignar_docente(leer_texto("Código del curso: "), docente)
        print(f"  ✔ {curso.mostrar_info()}")

    def eliminar_docente(self) -> None:
        """El curso sigue existiendo aunque se elimine el docente."""
        if self.__doc.eliminar(leer_texto("Identificación del docente: ")):
            print("  ✔ Docente eliminado. Sus cursos quedaron sin docente asignado.")
        else:
            print("  No existe ese docente.")

    # ------------------------------------------------------------ 3. matrículas
    def menu_matriculas(self) -> None:
        """Submenú de matrículas y notas."""
        self.__submenu(
            "MATRÍCULAS Y NOTAS",
            [
                ("Matricular estudiante", self.matricular),
                ("Registrar calificación", self.calificar),
                ("Cancelar matrícula", self.cancelar),
            ],
        )

    def matricular(self) -> None:
        """Matricula un estudiante en un curso."""
        estudiante = self.__est.buscar(leer_texto("Identificación del estudiante: "))
        if estudiante is None:
            raise ValueError("No existe ese estudiante")
        matricula = self.__cur.matricular(estudiante, leer_texto("Código del curso: "))
        print(f"  ✔ {matricula.mostrar_info()}")

    def calificar(self) -> None:
        """Registra una nota (0.0 a 5.0)."""
        id_est = leer_texto("Identificación del estudiante: ")
        codigo = leer_texto("Código del curso: ")
        cal = self.__cur.registrar_calificacion(
            id_est, codigo, leer_texto("Actividad: "), leer_numero("Nota (0.0 - 5.0): ")
        )
        print(f"  ✔ Nota registrada: {cal.mostrar_info()}")

    def cancelar(self) -> None:
        """Cancela la matrícula y borra sus notas (composición)."""
        if self.__cur.cancelar_matricula(
            leer_texto("Identificación del estudiante: "), leer_texto("Código del curso: ")
        ):
            print("  ✔ Matrícula cancelada (sus notas también se eliminaron).")
        else:
            print("  No existe esa matrícula.")

    # ------------------------------------------------------------ 4. reportes
    def menu_reportes(self) -> None:
        """Submenú de reportes."""
        self.__submenu(
            "REPORTES",
            [
                ("Comunidad universitaria (polimorfismo)", self.reporte_personas),
                ("Boletín de un estudiante", self.reporte_boletin),
                ("Listado de un curso", self.reporte_curso),
            ],
        )

    def reporte_personas(self) -> None:
        """POLIMORFISMO: la misma llamada mostrar_info() en Estudiantes y Docentes."""
        personas = self.__doc.listar() + self.__est.listar()
        print(f"  Total miembros: {len(personas)}")
        for persona in personas:
            print(f"  ({persona.get_rol()}) {persona.mostrar_info()}")

    def reporte_boletin(self) -> None:
        """Notas y promedio de un estudiante."""
        estudiante = self.__est.buscar(leer_texto("Identificación del estudiante: "))
        if estudiante is None:
            raise ValueError("No existe ese estudiante")
        print(f"\n  {estudiante.mostrar_info()}")
        for matricula in self.__cur.matriculas_de(estudiante.get_id()):
            print(f"   - {matricula.mostrar_info()}")

    def reporte_curso(self) -> None:
        """Estudiantes inscritos en un curso con su promedio en el curso."""
        curso = self.__cur.buscar_curso(leer_texto("Código del curso: "))
        if curso is None:
            raise ValueError("No existe ese curso")
        inscritos = self.__cur.inscritos(curso.get_codigo())
        print(f"\n  {curso.mostrar_info()}")
        print(f"  Inscritos: {len(inscritos)}/{curso.get_cupo_maximo()}")
        for matricula in inscritos:
            est = matricula.get_estudiante()
            print(f"   - {est.get_nombre():<30} Promedio curso: {matricula.promedio():.2f}")


def main() -> None:
    """Arranca el sistema."""
    print(LINEA)
    MenuSGA(*crear_gestores()).ejecutar()


if __name__ == "__main__":
    main()

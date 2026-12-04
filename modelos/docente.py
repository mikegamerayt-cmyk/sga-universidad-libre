"""Clase Docente (HERENCIA de Persona + ASOCIACIÓN 1 → * con Curso)."""

from modelos.persona import Persona


class Docente(Persona):
    """Docente de la universidad. Un docente puede dictar muchos cursos."""

    def __init__(self, id_persona, nombre, email, especialidad, titulo=""):
        # pylint: disable=too-many-arguments,too-many-positional-arguments
        super().__init__(id_persona, nombre, email)
        self.__especialidad = None
        self.__titulo = ""
        self.__cursos = []  # asociación: el docente conoce los cursos que dicta
        self.set_especialidad(especialidad)
        self.set_titulo(titulo)

    def get_especialidad(self) -> str:
        """Retorna la especialidad."""
        return self.__especialidad

    def get_titulo(self) -> str:
        """Retorna el título académico."""
        return self.__titulo

    def get_cursos(self) -> list:
        """Retorna una COPIA de la lista para no romper el encapsulamiento."""
        return list(self.__cursos)

    def set_especialidad(self, especialidad: str) -> None:
        """La especialidad es obligatoria."""
        if not especialidad or not especialidad.strip():
            raise ValueError("La especialidad no puede estar vacía")
        self.__especialidad = especialidad.strip()

    def set_titulo(self, titulo: str) -> None:
        """El título es opcional."""
        self.__titulo = (titulo or "").strip()

    def agregar_curso(self, curso) -> None:
        """Lo llama Curso.asignar_docente(); evita cursos repetidos."""
        if curso not in self.__cursos:
            self.__cursos.append(curso)

    def quitar_curso(self, curso) -> None:
        """Se usa cuando el curso cambia de docente."""
        if curso in self.__cursos:
            self.__cursos.remove(curso)

    def get_rol(self) -> str:
        return "Docente"

    def mostrar_info(self) -> str:
        titulo = self.__titulo or "Sin título registrado"
        return (
            f"[DOCENTE] {self.datos_basicos()} | Especialidad: {self.__especialidad}"
            f" | Título: {titulo} | Cursos que dicta: {len(self.__cursos)}"
        )

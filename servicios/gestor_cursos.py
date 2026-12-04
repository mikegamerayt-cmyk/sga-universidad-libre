"""GestorCursos: administra los cursos y las matrículas (ASOCIACIÓN con Curso)."""

from modelos.curso import Curso
from modelos.docente import Docente
from modelos.estudiante import Estudiante
from modelos.matricula import Matricula


class GestorCursos:
    """Crea cursos, asigna docentes, matricula estudiantes y registra notas."""

    def __init__(self, repo_cursos=None, repo_matriculas=None):
        self.__cursos = []
        self.__matriculas = []
        self.__repo_cursos = repo_cursos
        self.__repo_matriculas = repo_matriculas

    # ------------------------------------------------------------ carga
    def cargar(self, docentes_por_id: dict, estudiantes_por_id: dict) -> None:
        """Reconstruye cursos y matrículas desde MySQL."""
        if self.__repo_cursos is not None:
            self.__cursos = self.__repo_cursos.listar_todos(docentes_por_id)
        if self.__repo_matriculas is not None:
            cursos = {c.get_codigo(): c for c in self.__cursos}
            self.__matriculas = self.__repo_matriculas.listar_todas(estudiantes_por_id, cursos)
        for estudiante in estudiantes_por_id.values():
            self.actualizar_promedio(estudiante)

    # ------------------------------------------------------------ cursos
    def crear_curso(self, curso: Curso) -> None:
        """Registra un curso con código único."""
        if not isinstance(curso, Curso):
            raise TypeError("Solo se pueden crear objetos Curso")
        if self.buscar_curso(curso.get_codigo()) is not None:
            raise ValueError(f"Ya existe un curso con código {curso.get_codigo()}")
        if self.__repo_cursos is not None:
            self.__repo_cursos.guardar(curso)
        self.__cursos.append(curso)

    def buscar_curso(self, codigo: str):
        """Retorna el curso o None."""
        codigo = str(codigo).strip().upper()
        return next((c for c in self.__cursos if c.get_codigo() == codigo), None)

    def listar_cursos(self) -> list:
        """Copia de la lista de cursos ordenada por código."""
        return sorted(self.__cursos, key=lambda c: c.get_codigo())

    def asignar_docente(self, codigo: str, docente: Docente) -> Curso:
        """Asocia un docente a un curso existente."""
        curso = self.__curso_obligatorio(codigo)
        curso.asignar_docente(docente)
        if self.__repo_cursos is not None:
            self.__repo_cursos.actualizar_docente(curso)
        return curso

    # ------------------------------------------------------------ matrículas
    def matricular(self, estudiante: Estudiante, codigo: str) -> Matricula:
        """Matricula al estudiante validando duplicados y cupo."""
        curso = self.__curso_obligatorio(codigo)
        if self.buscar_matricula(estudiante.get_id(), curso.get_codigo()) is not None:
            raise ValueError(
                f"{estudiante.get_nombre()} ya está matriculado " f"en {curso.get_codigo()}"
            )
        if len(self.inscritos(curso.get_codigo())) >= curso.get_cupo_maximo():
            raise ValueError(f"El curso {curso.get_codigo()} no tiene cupo disponible")
        matricula = Matricula(estudiante, curso)
        if self.__repo_matriculas is not None:
            self.__repo_matriculas.guardar(matricula)
        self.__matriculas.append(matricula)
        return matricula

    def buscar_matricula(self, id_estudiante: str, codigo: str):
        """Retorna la matrícula de ese estudiante en ese curso, o None."""
        codigo = str(codigo).strip().upper()
        for mat in self.__matriculas:
            if mat.get_estudiante().get_id() == id_estudiante and mat.get_codigo_curso() == codigo:
                return mat
        return None

    def inscritos(self, codigo: str) -> list:
        """Matrículas de un curso."""
        codigo = str(codigo).strip().upper()
        return [m for m in self.__matriculas if m.get_codigo_curso() == codigo]

    def matriculas_de(self, id_estudiante: str) -> list:
        """Matrículas de un estudiante."""
        return [m for m in self.__matriculas if m.get_estudiante().get_id() == id_estudiante]

    def cancelar_matricula(self, id_estudiante: str, codigo: str) -> bool:
        """Borra la matrícula y, por composición, sus calificaciones."""
        matricula = self.buscar_matricula(id_estudiante, codigo)
        if matricula is None:
            return False
        if self.__repo_matriculas is not None and matricula.get_id() is not None:
            self.__repo_matriculas.eliminar(matricula.get_id())
        self.__matriculas.remove(matricula)
        self.actualizar_promedio(matricula.get_estudiante())
        return True

    def quitar_matriculas_de(self, id_estudiante: str) -> None:
        """Se usa cuando se elimina un estudiante (la BD ya lo hace el repositorio)."""
        self.__matriculas = [
            m for m in self.__matriculas if m.get_estudiante().get_id() != id_estudiante
        ]

    # ------------------------------------------------------------ notas
    def registrar_calificacion(self, id_estudiante, codigo, actividad, nota):
        """Agrega una nota a la matrícula y recalcula el promedio del estudiante."""
        matricula = self.buscar_matricula(id_estudiante, codigo)
        if matricula is None:
            raise ValueError("El estudiante no está matriculado en ese curso")
        calificacion = matricula.agregar_calificacion(actividad, nota)
        if self.__repo_matriculas is not None:
            self.__repo_matriculas.guardar_calificacion(matricula, calificacion)
        self.actualizar_promedio(matricula.get_estudiante())
        return calificacion

    def actualizar_promedio(self, estudiante: Estudiante) -> float:
        """Promedio general ponderado por créditos (solo cursos con notas)."""
        con_notas = [m for m in self.matriculas_de(estudiante.get_id()) if m.get_calificaciones()]
        creditos = sum(m.get_curso().get_creditos() for m in con_notas)
        if creditos == 0:
            estudiante.set_promedio(0.0)
        else:
            suma = sum(m.promedio() * m.get_curso().get_creditos() for m in con_notas)
            estudiante.set_promedio(suma / creditos)
        return estudiante.get_promedio()

    # ------------------------------------------------------------ privados
    def __curso_obligatorio(self, codigo: str) -> Curso:
        """Busca el curso y lanza error si no existe."""
        curso = self.buscar_curso(codigo)
        if curso is None:
            raise ValueError(f"No existe un curso con código {codigo}")
        return curso

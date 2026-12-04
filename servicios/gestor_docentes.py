"""GestorDocentes: administra los docentes (agregación, igual que los estudiantes)."""

from modelos.docente import Docente


class GestorDocentes:
    """Lista de docentes disponibles para asignar a los cursos."""

    def __init__(self, repositorio=None):
        self.__docentes = []
        self.__repositorio = repositorio

    def cargar(self) -> None:
        """Trae los docentes guardados en la base de datos."""
        if self.__repositorio is not None:
            self.__docentes = self.__repositorio.listar_todos()

    def registrar(self, docente: Docente) -> None:
        """Agrega un docente nuevo."""
        if not isinstance(docente, Docente):
            raise TypeError("Solo se pueden registrar objetos Docente")
        if self.buscar(docente.get_id()) is not None:
            raise ValueError(f"Ya existe un docente con ID {docente.get_id()}")
        if self.__repositorio is not None:
            self.__repositorio.guardar(docente)
        self.__docentes.append(docente)

    def buscar(self, id_docente: str):
        """Retorna el docente o None."""
        id_docente = str(id_docente).strip()
        return next((d for d in self.__docentes if d.get_id() == id_docente), None)

    def listar(self) -> list:
        """Copia de la lista ordenada por nombre."""
        return sorted(self.__docentes, key=lambda d: d.get_nombre())

    def eliminar(self, id_docente: str) -> bool:
        """Elimina al docente; sus cursos siguen existiendo sin docente (asociación)."""
        docente = self.buscar(id_docente)
        if docente is None:
            return False
        if self.__repositorio is not None:
            self.__repositorio.eliminar(docente.get_id())
        for curso in docente.get_cursos():
            curso.quitar_docente()
        self.__docentes.remove(docente)
        return True

    def por_id(self) -> dict:
        """Diccionario {id: Docente}."""
        return {d.get_id(): d for d in self.__docentes}

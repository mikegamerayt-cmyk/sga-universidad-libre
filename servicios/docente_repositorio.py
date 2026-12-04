"""Repositorio de docentes."""

from database.conexion import obtener_conexion
from modelos.docente import Docente


class DocenteRepositorio:
    """CRUD de la tabla docentes."""

    def guardar(self, doc: Docente) -> None:
        """Inserta un docente nuevo."""
        sql = (
            "INSERT INTO docentes (id, nombre, email, especialidad, titulo) "
            "VALUES (%s, %s, %s, %s, %s)"
        )
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(
                    sql,
                    (
                        doc.get_id(),
                        doc.get_nombre(),
                        doc.get_email(),
                        doc.get_especialidad(),
                        doc.get_titulo(),
                    ),
                )
            con.commit()

    def listar_todos(self) -> list:
        """Todos los docentes ordenados por nombre."""
        sql = "SELECT id, nombre, email, especialidad, titulo FROM docentes ORDER BY nombre"
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql)
                filas = cur.fetchall()
        return [Docente(*fila) for fila in filas]

    def eliminar(self, id_doc: str) -> None:
        """ASOCIACIÓN: los cursos quedan sin docente pero NO se borran."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute("UPDATE cursos SET docente_id = NULL WHERE docente_id = %s", (id_doc,))
                cur.execute("DELETE FROM docentes WHERE id = %s", (id_doc,))
            con.commit()

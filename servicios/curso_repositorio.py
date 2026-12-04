"""Repositorio de cursos."""

from database.conexion import obtener_conexion
from modelos.curso import Curso


class CursoRepositorio:
    """CRUD de la tabla cursos."""

    def guardar(self, curso: Curso) -> None:
        """Inserta un curso nuevo (con o sin docente)."""
        sql = (
            "INSERT INTO cursos (codigo, nombre, creditos, cupo_maximo, docente_id) "
            "VALUES (%s, %s, %s, %s, %s)"
        )
        docente = curso.get_docente()
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(
                    sql,
                    (
                        curso.get_codigo(),
                        curso.get_nombre(),
                        curso.get_creditos(),
                        curso.get_cupo_maximo(),
                        docente.get_id() if docente else None,
                    ),
                )
            con.commit()

    def actualizar_docente(self, curso: Curso) -> None:
        """Guarda el docente que se le asignó al curso."""
        docente = curso.get_docente()
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(
                    "UPDATE cursos SET docente_id = %s WHERE codigo = %s",
                    (docente.get_id() if docente else None, curso.get_codigo()),
                )
            con.commit()

    def listar_todos(self, docentes_por_id: dict) -> list:
        """Reconstruye los cursos y les vuelve a asignar su docente."""
        sql = (
            "SELECT codigo, nombre, creditos, cupo_maximo, docente_id "
            "FROM cursos ORDER BY codigo"
        )
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql)
                filas = cur.fetchall()
        cursos = []
        for codigo, nombre, creditos, cupo, docente_id in filas:
            curso = Curso(codigo, nombre, creditos, cupo)
            if docente_id in docentes_por_id:
                curso.asignar_docente(docentes_por_id[docente_id])
            cursos.append(curso)
        return cursos

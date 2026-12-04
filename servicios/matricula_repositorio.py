"""Repositorio de matrículas y sus calificaciones."""

from database.conexion import obtener_conexion
from modelos.calificacion import Calificacion
from modelos.matricula import Matricula


class MatriculaRepositorio:
    """CRUD de las tablas matriculas y calificaciones."""

    def guardar(self, mat: Matricula) -> None:
        """Inserta la matrícula y le pone el id que generó MySQL."""
        sql = "INSERT INTO matriculas (estudiante_id, curso_codigo) VALUES (%s, %s)"
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql, (mat.get_estudiante().get_id(), mat.get_codigo_curso()))
                mat.set_id(cur.lastrowid)
            con.commit()

    def guardar_calificacion(self, mat: Matricula, cal: Calificacion) -> None:
        """Inserta una nota de la matrícula."""
        sql = "INSERT INTO calificaciones (matricula_id, actividad, nota) VALUES (%s, %s, %s)"
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql, (mat.get_id(), cal.get_actividad(), cal.get_nota()))
            con.commit()

    def eliminar(self, id_matricula: int) -> None:
        """COMPOSICIÓN: por el ON DELETE CASCADE también se borran sus notas."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute("DELETE FROM matriculas WHERE id = %s", (id_matricula,))
            con.commit()

    def listar_todas(self, estudiantes_por_id: dict, cursos_por_codigo: dict) -> list:
        """Reconstruye las matrículas con sus calificaciones."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute("SELECT id, estudiante_id, curso_codigo FROM matriculas ORDER BY id")
                filas = cur.fetchall()
                cur.execute("SELECT matricula_id, actividad, nota FROM calificaciones ORDER BY id")
                notas = cur.fetchall()
        matriculas = {}
        for id_mat, id_est, cod_curso in filas:
            if id_est in estudiantes_por_id and cod_curso in cursos_por_codigo:
                matriculas[id_mat] = Matricula(
                    estudiantes_por_id[id_est], cursos_por_codigo[cod_curso], id_mat
                )
        for id_mat, actividad, nota in notas:
            if id_mat in matriculas:
                matriculas[id_mat].agregar_calificacion(actividad, float(nota))
        return list(matriculas.values())

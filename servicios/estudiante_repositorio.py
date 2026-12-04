"""Repositorio de estudiantes: el ÚNICO lugar donde Estudiante toca SQL."""

from database.conexion import obtener_conexion
from modelos.estudiante import Estudiante

COLUMNAS = "id, nombre, email, codigo, programa"


class EstudianteRepositorio:
    """CRUD de la tabla estudiantes."""

    def guardar(self, est: Estudiante) -> None:
        """Inserta un estudiante nuevo."""
        sql = f"INSERT INTO estudiantes ({COLUMNAS}) VALUES (%s, %s, %s, %s, %s)"
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(
                    sql,
                    (
                        est.get_id(),
                        est.get_nombre(),
                        est.get_email(),
                        est.get_codigo(),
                        est.get_programa(),
                    ),
                )
            con.commit()

    def buscar_por_id(self, id_est: str) -> Estudiante | None:
        """Retorna el estudiante o None si no existe."""
        sql = f"SELECT {COLUMNAS} FROM estudiantes WHERE id = %s"
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql, (id_est,))
                fila = cur.fetchone()
        return Estudiante(*fila) if fila else None

    def listar_todos(self) -> list:
        """Todos los estudiantes ordenados por nombre."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(f"SELECT {COLUMNAS} FROM estudiantes ORDER BY nombre")
                filas = cur.fetchall()
        return [Estudiante(*fila) for fila in filas]

    def eliminar(self, id_est: str) -> None:
        """Borra primero sus matrículas (y por CASCADE sus notas) y luego al estudiante."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute("DELETE FROM matriculas WHERE estudiante_id = %s", (id_est,))
                cur.execute("DELETE FROM estudiantes WHERE id = %s", (id_est,))
            con.commit()

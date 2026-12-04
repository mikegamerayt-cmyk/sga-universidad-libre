"""Pruebas unitarias del SGA.  Ejecutar desde la raíz:  pytest pruebas/ -v

No necesitan MySQL: los gestores se crean sin repositorio (modo memoria).
"""

# Los fixtures de pytest se reciben con el mismo nombre de la función (así funciona pytest)
# pylint: disable=redefined-outer-name

import pytest

from modelos.persona import Persona
from modelos.estudiante import Estudiante
from modelos.docente import Docente
from modelos.curso import Curso
from modelos.calificacion import Calificacion
from modelos.matricula import Matricula
from servicios.gestor_estudiantes import GestorEstudiantes
from servicios.gestor_docentes import GestorDocentes
from servicios.gestor_cursos import GestorCursos


# ------------------------------------------------------------------ fixtures
@pytest.fixture
def estudiante():
    """Estudiante de ejemplo."""
    return Estudiante("EST001", "Ana Ruiz", "ana@correo.com", "ING-SIS-01", "Ing. de Sistemas")


@pytest.fixture
def docente():
    """Docente de ejemplo."""
    return Docente("DOC001", "Dr. Lopez", "lopez@correo.com", "POO", "Magíster")


@pytest.fixture
def gestor_cursos():
    """Gestor con un curso de cupo 2 ya creado."""
    gestor = GestorCursos()
    gestor.crear_curso(Curso("IS-101", "Programación I", 3, 2))
    return gestor


# ------------------------------------------------------------------ abstracción
def test_persona_es_abstracta():
    """Persona no se puede instanciar."""
    with pytest.raises(TypeError):
        Persona("1", "Nadie", "nadie@correo.com")  # pylint: disable=abstract-class-instantiated


# ------------------------------------------------------------------ herencia / encapsulamiento
def test_estudiante_valido(estudiante):
    """Herencia: nombre e id vienen de Persona."""
    assert estudiante.get_nombre() == "Ana Ruiz"
    assert isinstance(estudiante, Persona)


def test_nombre_vacio_lanza_error(estudiante):
    """El setter de Persona no acepta nombres vacíos."""
    with pytest.raises(ValueError):
        estudiante.set_nombre("   ")


def test_email_invalido_lanza_error():
    """El email necesita @ y dominio."""
    with pytest.raises(ValueError):
        Estudiante("EST002", "Luis", "luis-correo.com", "ING-02")


def test_atributo_privado_no_accesible(estudiante):
    """Encapsulamiento: __nombre no se ve desde afuera."""
    with pytest.raises(AttributeError):
        print(estudiante.__nombre)  # pylint: disable=protected-access


# ------------------------------------------------------------------ polimorfismo
def test_mostrar_info_polimorfismo(estudiante, docente):
    """Mismo método, resultado distinto según la clase."""
    assert estudiante.mostrar_info() != docente.mostrar_info()
    assert "[ESTUDIANTE]" in estudiante.mostrar_info()
    assert "[DOCENTE]" in docente.mostrar_info()


# ------------------------------------------------------------------ calificación
def test_calificacion_invalida():
    """Nota fuera de rango -> ValueError."""
    with pytest.raises(ValueError):
        Calificacion("Parcial", 6.0)


@pytest.mark.parametrize("nota", [-0.1, 5.1, "abc"])
def test_calificacion_casos_de_error(nota):
    """Varios valores inválidos."""
    with pytest.raises(ValueError):
        Calificacion("Taller", nota)


# ------------------------------------------------------------------ composición
def test_promedio_correcto(estudiante):
    """Promedio simple de la matrícula."""
    mat = Matricula(estudiante, "IS-101")
    mat.agregar_calificacion("Parcial", 4.0)
    mat.agregar_calificacion("Final", 5.0)
    assert mat.promedio() == 4.5


def test_calificaciones_no_se_modifican_desde_afuera(estudiante):
    """Composición: la lista interna está protegida."""
    mat = Matricula(estudiante, "IS-101")
    mat.agregar_calificacion("Parcial", 3.5)
    copia = list(mat.get_calificaciones())
    copia.append(Calificacion("Trampa", 5.0))  # se modifica la copia, no la original
    assert len(mat.get_calificaciones()) == 1
    assert isinstance(mat.get_calificaciones(), tuple)


# ------------------------------------------------------------------ asociación
def test_asignar_docente_asociacion(docente):
    """Curso conoce a su docente y el docente conoce sus cursos (1 → *)."""
    poo = Curso("IS-101", "Programación I")
    bd = Curso("IS-202", "Bases de Datos")
    poo.asignar_docente(docente)
    bd.asignar_docente(docente)
    assert poo.get_docente() is docente
    assert len(docente.get_cursos()) == 2


def test_eliminar_docente_no_elimina_curso(docente):
    """Asociación: si se va el docente, el curso sigue existiendo."""
    gestor_doc = GestorDocentes()
    gestor_doc.registrar(docente)
    curso = Curso("IS-101", "Programación I")
    curso.asignar_docente(docente)
    gestor_doc.eliminar("DOC001")
    assert curso.get_docente() is None
    assert curso.get_nombre() == "Programación I"


# ------------------------------------------------------------------ agregación / gestores
def test_gestor_no_permite_duplicados(estudiante):
    """Agregación: el gestor agrupa estudiantes sin repetir id."""
    gestor = GestorEstudiantes()
    gestor.registrar(estudiante)
    with pytest.raises(ValueError):
        gestor.registrar(Estudiante("EST001", "Otra", "otra@correo.com", "X-1"))
    assert gestor.cantidad() == 1


def test_matricula_respeta_cupo(gestor_cursos):
    """El curso tiene cupo 2: el tercero no entra."""
    for i in range(2):
        gestor_cursos.matricular(
            Estudiante(f"E{i}", f"Est {i}", f"e{i}@correo.com", f"C{i}"), "IS-101"
        )
    with pytest.raises(ValueError):
        gestor_cursos.matricular(Estudiante("E9", "Est 9", "e9@correo.com", "C9"), "IS-101")


def test_promedio_general_ponderado(estudiante):
    """El promedio del estudiante se pondera por créditos."""
    gestor = GestorCursos()
    gestor.crear_curso(Curso("A", "Curso A", 4))
    gestor.crear_curso(Curso("B", "Curso B", 2))
    gestor.matricular(estudiante, "A")
    gestor.matricular(estudiante, "B")
    gestor.registrar_calificacion("EST001", "A", "Final", 5.0)
    gestor.registrar_calificacion("EST001", "B", "Final", 2.0)
    assert estudiante.get_promedio() == 4.0  # (5*4 + 2*2) / 6

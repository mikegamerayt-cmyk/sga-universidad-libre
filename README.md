# SGA — Sistema de Gestión Académica

Proyecto Final Integrador · **Programación I** · Ingeniería de Sistemas · Universidad Libre, Seccional Pereira
Docente: Diana Carolina Romero Cárdenas · Periodo 2026

Programa de consola en Python que registra y consulta **estudiantes, docentes, cursos, matrículas y calificaciones**, con persistencia en **MySQL** (base de datos `sga_universidad`).

## Integrantes

| Integrante | Módulos a cargo |
|---|---|
| Sara Rodríguez | Gestores (`servicios/gestor_*.py`), `main.py` (menú), README |
| Michael Fernando Cifuente Franco | `Persona`, `Estudiante`, `Docente` |
| Valeria Ramírez | `Calificacion`, `Curso`, `Matricula`, pruebas con pytest |
| Juan José Agudelo | Diagrama UML, MySQL (`database/`), repositorios |

## Estructura

```
sga-universidad-libre/
├── modelos/                  # Clases de dominio (no conocen SQL)
│   ├── persona.py            # Clase abstracta base
│   ├── estudiante.py         # Hereda de Persona
│   ├── docente.py            # Hereda de Persona
│   ├── curso.py              # Asociación con Docente
│   ├── matricula.py          # Une Estudiante y Curso; composición con Calificacion
│   └── calificacion.py       # Nota 0.0 – 5.0 con validación
├── servicios/                # Lógica + patrón repositorio
│   ├── gestor_estudiantes.py # Agregación de estudiantes
│   ├── gestor_docentes.py
│   ├── gestor_cursos.py      # Cursos, matrículas y notas
│   ├── estudiante_repositorio.py
│   ├── docente_repositorio.py
│   ├── curso_repositorio.py
│   └── matricula_repositorio.py
├── database/
│   ├── sga_universidad.sql   # Script para crear la BD
│   └── conexion.py           # obtener_conexion()
├── pruebas/
│   └── test_sistema.py       # 17 pruebas con pytest
├── diagramas/
│   ├── diagrama_clases.puml  # Fuente PlantUML (editable)
│   └── diagrama_clases.png
├── main.py                   # Menú principal
├── requirements.txt
└── pytest.ini
```

## Cómo se aplicó la POO

| Pilar / relación | Dónde |
|---|---|
| **Abstracción** | `Persona(ABC)` con `get_rol()` y `mostrar_info()` abstractos: no se puede instanciar |
| **Encapsulamiento** | Todos los atributos son privados (`self.__nombre`) con getters y setters que validan y lanzan `ValueError` |
| **Herencia** | `Estudiante(Persona)` y `Docente(Persona)` llaman a `super().__init__()` |
| **Polimorfismo** | `mostrar_info()` da un resultado distinto en cada clase (ver *Reportes → Comunidad universitaria*) |
| **Asociación** | `Curso — Docente` (0..1 → \*): si se elimina el docente, el curso sigue existiendo |
| **Agregación** | `GestorEstudiantes ◇— Estudiante`: el gestor agrupa estudiantes que existen sin él |
| **Composición** | `Matricula ◆— Calificacion`: la matrícula crea sus notas y se borran con ella (`ON DELETE CASCADE` en MySQL) |
| **Muchos a muchos** | `Estudiante ↔ Curso` mediante `Matricula` |

## Instalación

Requisitos: **Python 3.10+**, **MySQL Community Server** y **MySQL Workbench**.

```bash
# 1. Clonar el repositorio
git clone https://github.com/USUARIO/sga-universidad-libre.git
cd sga-universidad-libre

# 2. (Opcional) entorno virtual
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / Mac

# 3. Dependencias
pip install -r requirements.txt
```

4. Abrir **MySQL Workbench** → *File → Open SQL Script* → `database/sga_universidad.sql` → ejecutar (⚡).

5. Configurar la clave de MySQL. **La clave no está en el código** (por eso no se sube a GitHub); se lee de variables de entorno:

| Variable | Por defecto | Uso |
|---|---|---|
| `SGA_HOST` | `localhost` | Servidor |
| `SGA_PUERTO` | `3306` | Puerto |
| `SGA_USUARIO` | `root` | Usuario |
| `SGA_CLAVE` | *(vacía)* | Contraseña — **secreta** |
| `SGA_BD` | `sga_universidad` | Base de datos |

```powershell
# PowerShell (solo dura mientras la terminal esté abierta)
$env:SGA_CLAVE = "tu_clave_de_mysql"
```

## Uso

```bash
python main.py
```

```
============================================================
   SGA - SISTEMA DE GESTIÓN ACADÉMICA | U. LIBRE
============================================================
1. Estudiantes
2. Cursos y docentes
3. Matrículas y notas
4. Reportes
5. Salir
```

Flujo recomendado para la demostración: **2 → Registrar docente → Crear curso → Asignar docente**, luego **1 → Registrar estudiante**, **3 → Matricular → Registrar calificación**, y **4 → Reportes**.

Si MySQL no está disponible, el programa avisa y sigue funcionando **en memoria** (los datos no se guardan). El menú nunca se cae con entradas inválidas (`try/except` en cada opción).

## Pruebas y calidad

```bash
pytest pruebas/ -v              # 17 pruebas, todas pasan
pylint modelos/ servicios/      # 10.00/10
```

Las pruebas no necesitan MySQL: los gestores se crean sin repositorio. Incluyen casos de error con `pytest.raises` (nota 6.0, email inválido, nombre vacío, curso sin cupo, estudiante duplicado, instanciar `Persona`).

**Mejoras hechas gracias a Pylint** (primera corrida: 9.71/10): se partieron líneas de más de 100 caracteres en `main.py` y `gestor_cursos.py`, y se cambió una prueba que llamaba `.append()` sobre una tupla.

## Diagrama UML

![Diagrama de clases](diagramas/diagrama_clases.png)

Para editarlo: instalar la extensión **PlantUML** en VS Code, abrir `diagramas/diagrama_clases.puml` y previsualizar con `Alt + D`.

## Herramientas

Python 3 · VS Code · Git · GitHub · MySQL + Workbench · mysql-connector-python · pytest · Pylint · Black · PlantUML

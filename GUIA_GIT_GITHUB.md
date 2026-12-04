# Guía Git y GitHub del equipo — SGA

Esta guía es para trabajar el repositorio **entre los 3** desde el día 1. La profe revisa el historial (commits desde el inicio, mensajes descriptivos, quién hizo qué con GitLens), así que **cada quien hace sus commits desde su propia cuenta**, en el orden del plan de la sección 5.

> Convención de mensajes: verbo en presente + qué cambió. Ej.: `Agrega clase Estudiante con encapsulamiento`, `Corrige validación de nota en Calificacion`. Nada de `cambios`, `avance`, `asdf`.

---

## 1. Configuración (cada integrante, una sola vez)

```bash
git --version                                   # verificar que Git está instalado
git config --global user.name  "Michael Fernando Cifuente Franco"
git config --global user.email "el_correo_de_tu_cuenta_de_github@..."
git config --global init.defaultBranch main
git config --global core.autocrlf true          # solo en Windows (evita líos con saltos de línea)
git config --list                               # revisar
```

⚠ El `user.email` debe ser **el mismo de la cuenta de GitHub**; si no, los commits no aparecen a nombre de uno en GitHub.

En VS Code instalen **GitLens** y **Python** (Microsoft).

## 2. Crear el repositorio (solo Michael)

1. En GitHub: **New repository** → nombre `sga-universidad-libre` → *Public* → **sin** README ni .gitignore (ya los tenemos).
2. **Settings → Collaborators → Add people** → agregar a los otros 2 integrantes (deben aceptar la invitación del correo).
3. En la terminal de VS Code, dentro de la carpeta del proyecto:

```bash
git init
git add .gitignore README.md requirements.txt pytest.ini pyproject.toml
git commit -m "Crea estructura inicial del proyecto con README y .gitignore"
git branch -M main
git remote add origin https://github.com/USUARIO/sga-universidad-libre.git
git push -u origin main
```

## 3. Unirse al repositorio (integrantes 2 y 3)

```bash
git clone https://github.com/USUARIO/sga-universidad-libre.git
cd sga-universidad-libre
code .
```

## 4. Flujo de trabajo: una rama por tarea + Pull Request

Así nadie pisa el código del otro y queda evidencia de revisión en equipo.

```bash
# 0) Siempre empezar actualizado
git switch main
git pull origin main

# 1) Crear rama para la tarea
git switch -c feature/clase-curso

# 2) Trabajar y hacer commits pequeños (cada vez que algo funciona)
git status
git add modelos/curso.py
git commit -m "Agrega clase Curso con encapsulamiento y asignar_docente()"

# 3) Subir la rama
git push -u origin feature/clase-curso
```

4. En GitHub aparece **Compare & pull request** → escribir qué se hizo → **Reviewers**: otro integrante.
5. El otro revisa (**Files changed** → comentar o *Approve*) y hace **Merge pull request** → **Delete branch**.
6. Todos actualizan:

```bash
git switch main
git pull origin main
git branch -d feature/clase-curso     # borrar la rama local que ya se unió
```

> Si se complica, también vale el flujo simple del enunciado (todos en `main`): `git pull origin main` → `git add` → `git commit` → `git push origin main`. Lo importante es **hacer pull antes de push**.

## 5. Plan de commits (mínimo 10; aquí van 17)

| Día | Quién | Rama | Archivos | Mensaje del commit |
|---|---|---|---|---|
| 2 | Michael | `main` | `.gitignore`, `README.md`, `requirements.txt`, `pytest.ini`, `pyproject.toml`, `__init__.py` | `Crea estructura inicial del proyecto con README y .gitignore` |
| 2 | Integrante 3 | `docs/uml` | `diagramas/diagrama_clases.puml`, `.png` | `Agrega diagrama de clases UML del SGA (hecho el día 1)` |
| 2 | Michael | `feature/persona` | `modelos/persona.py` | `Agrega clase abstracta Persona con encapsulamiento` |
| 2 | Michael | `feature/persona` | `modelos/estudiante.py` | `Agrega clase Estudiante que hereda de Persona` |
| 2 | Michael | `feature/persona` | `modelos/docente.py` | `Agrega clase Docente con lista de cursos` |
| 3 | Integrante 2 | `feature/curso-matricula` | `modelos/calificacion.py` | `Agrega Calificacion con validación de nota 0.0 a 5.0` |
| 3 | Integrante 2 | `feature/curso-matricula` | `modelos/curso.py` | `Agrega Curso con asociación a Docente` |
| 3 | Integrante 2 | `feature/curso-matricula` | `modelos/matricula.py` | `Agrega Matricula con composición de calificaciones y promedio()` |
| 4 | Integrante 3 | `feature/mysql` | `database/sga_universidad.sql`, `database/conexion.py` | `Agrega script SQL y conexión a MySQL por variables de entorno` |
| 4 | Integrante 3 | `feature/mysql` | `servicios/*_repositorio.py` | `Agrega repositorios MySQL de estudiantes, docentes, cursos y matrículas` |
| 4 | Integrante 3 | `feature/gestores` | `servicios/gestor_*.py` | `Agrega gestores de estudiantes, docentes y cursos` |
| 5 | Michael | `feature/menu` | `main.py` | `Agrega menú principal con las 5 opciones` |
| 5 | Michael | `feature/menu` | `main.py` | `Agrega manejo de excepciones en las entradas del menú` |
| 6 | Integrante 2 | `feature/pruebas` | `pruebas/test_sistema.py` | `Agrega 17 pruebas unitarias con pytest` |
| 6 | Integrante 3 | `fix/pylint` | archivos señalados por Pylint | `Corrige advertencias de Pylint (líneas largas)` |
| 7 | Michael | `docs/readme` | `README.md` | `Completa README con instalación, uso y capturas` |
| 7 | Todos | `main` | — | `git tag v1.0` (ver sección 8) |

Tip: en el día 5 se puede subir primero el menú sin `try/except` y después agregarlo; así el historial muestra la mejora real.

## 6. Conflictos (cuando dos tocan la misma línea)

Al hacer `git pull` o un merge, Git avisa `CONFLICT`. El archivo queda así:

```
<<<<<<< HEAD
        print("1. Estudiantes")
=======
        print("1. Gestión de estudiantes")
>>>>>>> feature/menu
```

1. En VS Code salen botones: **Accept Current / Accept Incoming / Accept Both** → elegir, o editar a mano y borrar las marcas `<<<<<<<`, `=======`, `>>>>>>>`.
2. Probar que todo sigue funcionando: `pytest pruebas/ -v`.
3. Terminar:

```bash
git add main.py
git commit -m "Resuelve conflicto en el menú principal"
git push
```

## 7. Problemas típicos y cómo se arreglan

| Problema | Solución |
|---|---|
| `! [rejected] main -> main (fetch first)` | Alguien subió antes: `git pull origin main` y luego `git push origin main` |
| Mensaje de commit mal escrito (aún **sin** push) | `git commit --amend -m "Mensaje correcto"` |
| Hice `git add` de algo que no era | `git restore --staged archivo` |
| Quiero ver qué cambié antes del commit | `git diff` (o la pestaña *Source Control* de VS Code) |
| Se subió `__pycache__/` antes del `.gitignore` | `git rm -r --cached __pycache__` → commit |
| Se subió una contraseña | Cambiar la clave en MySQL **ya** (queda en el historial) y quitarla del código. Por eso usamos `SGA_CLAVE` |
| Pide usuario/clave al hacer push | GitHub ya no acepta la contraseña: iniciar sesión con el navegador (Git Credential Manager) o usar un *Personal access token* |

## 8. Cierre del proyecto (día 7)

```bash
git switch main
git pull origin main
pytest pruebas/ -v                   # todo en verde
pylint modelos/ servicios/           # > 7.0
git log --oneline --graph --all      # captura para la diapositiva 13 y el escrito
git shortlog -sn                     # commits por integrante
git tag -a v1.0 -m "Entrega final del SGA"
git push origin v1.0
```

En GitHub: **Releases → Draft a new release → v1.0** (queda el .zip descargable de esa versión).

**ZIP para la entrega:** clic derecho en la carpeta del proyecto → *Comprimir*. Antes, borrar `__pycache__/`, `.pytest_cache/` y `venv/` para que no pese.

## 9. Lista rápida de la rúbrica (GitHub 10 %)

- [ ] Repo público con el nombre `sga-universidad-libre` y los 3 como colaboradores
- [ ] Mínimo 10 commits con mensajes descriptivos, repartidos entre los 3 y en varios días
- [ ] Estructura de carpetas igual a la del enunciado
- [ ] `database/sga_universidad.sql` dentro del repo
- [ ] Sin contraseñas en el código ni `__pycache__/` subido
- [ ] README con descripción, integrantes e instrucciones (+ capturas del menú)
- [ ] Link del repo compartido con la profe

"""Clase base abstracta Persona (ABSTRACCIÓN + ENCAPSULAMIENTO)."""

from abc import ABC, abstractmethod


class Persona(ABC):
    """Representa a cualquier miembro de la universidad.

    No se puede instanciar directamente: solo sirve como base
    para Estudiante y Docente.
    """

    def __init__(self, id_persona: str, nombre: str, email: str):
        # Se usan los setters para que la validación se aplique desde el inicio
        self.__id_persona = None
        self.__nombre = None
        self.__email = None
        self.set_id(id_persona)
        self.set_nombre(nombre)
        self.set_email(email)

    # ---------- getters ----------
    def get_id(self) -> str:
        """Retorna la identificación."""
        return self.__id_persona

    def get_nombre(self) -> str:
        """Retorna el nombre completo."""
        return self.__nombre

    def get_email(self) -> str:
        """Retorna el correo."""
        return self.__email

    # ---------- setters con validación ----------
    def set_id(self, id_persona: str) -> None:
        """Valida que la identificación no esté vacía."""
        if not id_persona or not str(id_persona).strip():
            raise ValueError("La identificación no puede estar vacía")
        self.__id_persona = str(id_persona).strip()

    def set_nombre(self, nombre: str) -> None:
        """Valida que el nombre no esté vacío."""
        if not nombre or not nombre.strip():
            raise ValueError("El nombre no puede estar vacío")
        self.__nombre = nombre.strip()

    def set_email(self, email: str) -> None:
        """Valida que el correo tenga un formato mínimo (algo@algo.algo)."""
        if not email or "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError(f"Correo inválido: {email}")
        self.__email = email.strip().lower()

    # ---------- métodos abstractos ----------
    @abstractmethod
    def get_rol(self) -> str:
        """Cada hija dice qué rol cumple en la universidad."""

    @abstractmethod
    def mostrar_info(self) -> str:
        """POLIMORFISMO: cada hija muestra su información a su manera."""

    def datos_basicos(self) -> str:
        """Parte común que reutilizan las clases hijas."""
        return f"{self.__nombre} | ID: {self.__id_persona} | {self.__email}"

    def __str__(self) -> str:
        return self.mostrar_info()

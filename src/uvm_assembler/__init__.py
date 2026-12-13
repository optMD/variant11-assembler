"""Assembler for educational virtual machine variant 11."""

from .assembler import AssemblyError, assemble
from .encoding import encode_program

__all__ = ["AssemblyError", "assemble", "encode_program"]

"""Põe o contrato, o motor e os ajudantes no caminho do Python.

O motor testado é o do aluno (student-engine). Para testar outro, aponte a variável
MOTOR para a pasta que tem o pacote baralho:  MOTOR=../outra-pasta python -m pytest
"""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MOTOR = Path(os.environ.get("MOTOR", RAIZ / "student-engine")).resolve()
for pasta in (RAIZ / "tests", MOTOR, RAIZ / "contracts"):
    if str(pasta) not in sys.path:
        sys.path.insert(0, str(pasta))

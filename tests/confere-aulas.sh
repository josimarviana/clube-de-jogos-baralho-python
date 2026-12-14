#!/usr/bin/env bash
# Roda os testes de algumas aulas e falha se algum não passar.
# Uso: bash tests/confere-aulas.sh [NN NN ...]
#   Sem números, usa as aulas listadas em aulas-feitas.txt (uma por linha).
#   O motor testado vem de MOTOR (padrão: student-engine).
set -u
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
if [ $# -gt 0 ]; then aulas="$*"; else aulas="$(grep -Eo '^[0-9]+' "$RAIZ/aulas-feitas.txt" 2>/dev/null)"; fi
[ -n "$aulas" ] || { echo "Nenhuma aula marcada como feita em aulas-feitas.txt."; exit 0; }
pastas=()
for n in $aulas; do
  NN=$(printf '%02d' "$((10#$n))")
  [ -d "$RAIZ/tests/aula$NN" ] || { echo "aula $NN: não há testes"; continue; }
  pastas+=("tests/aula$NN")
done
[ ${#pastas[@]} -gt 0 ] || exit 0
cd "$RAIZ" && python3 -m pytest "${pastas[@]}"

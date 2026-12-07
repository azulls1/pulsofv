#!/usr/bin/env bash
# Rechaza que lo versionado nombre herramientas de asistencia con IA. Una sola lógica para scripts/verificar.sh,
# el gancho de pre-commit y el CI.
#   bash scripts/menciones_prohibidas.sh            revisa todo lo versionado (git ls-files)
#   bash scripts/menciones_prohibidas.sh --staged   revisa solo lo preparado para el commit
# Sale con 1 y lista archivo:línea si encuentra algo. Los corchetes de la expresión impiden que este archivo se encuentre a sí mismo.
set -o pipefail
cd "$(git rev-parse --show-toplevel)" || exit 2

PATRON='cl[a]ude|anthr[o]pic|cod[e]x|open[a]i|anatom[y]|diagram-desig[n]'
# Únicos archivos que pueden nombrar al asistente: registran con cuál se instalaron Spec Kit y BMad, y de ellos sale el comando
# de restauración (docs/METODO.md). Se comparan con la ruta exacta.
EXCEPCIONES=(.specify/init-options.json _bmad/_config/manifest.yaml)

# (sin `mapfile`: el bash 3.2 de macOS no lo trae)
archivos=()
if [ "${1:-}" = "--staged" ]; then
  while IFS= read -r -d '' f; do archivos+=("$f"); done < <(git diff --cached --name-only --diff-filter=ACMR -z)
else
  while IFS= read -r -d '' f; do archivos+=("$f"); done < <(git ls-files --cached --others --exclude-standard -z)
fi

hallazgos=0
for f in "${archivos[@]}"; do
  [ -f "$f" ] || continue
  for e in "${EXCEPCIONES[@]}"; do [ "$f" = "$e" ] && continue 2; done
  if [ "${1:-}" = "--staged" ]; then
    origen=(git show ":$f")
  else
    origen=(cat -- "$f")
  fi
  # El nombre del servicio de Azure y la URL oficial de su referencia académica están permitidos.
  # Se reportan solo las líneas, nunca contenido que pudiera contener datos sensibles.
  if LC_ALL=C grep -Iq . < <("${origen[@]}"); then
    salida=$("${origen[@]}" | LC_ALL=C sed -E 's/Azure Open[A]I//g; s#https://learn\.microsoft\.com/azure/ai-services/open[a]i/how-to/structured-outputs##g'       | LC_ALL=C grep -n -i -E "$PATRON" | cut -d: -f1)
    if [ -n "$salida" ]; then
      while IFS= read -r linea; do printf '%s:%s
' "$f" "$linea"; done <<<"$salida"
      hallazgos=$((hallazgos + 1))
    fi
  fi
done

if [ "$hallazgos" -gt 0 ]; then
  echo "✗ menciones prohibidas en $hallazgos archivo(s): las herramientas de asistencia no se nombran en lo versionado." >&2
  exit 1
fi
echo "✓ sin menciones prohibidas (${#archivos[@]} archivos revisados)"

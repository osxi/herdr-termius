_herdr_termius_attach="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)/attach.py"

_herdr_termius_attaches() {
  [ -t 1 ] && [ -z "${HERDR_ENV:-}" ] && [ -r "$_herdr_termius_attach" ] || return 1
  case "${1:-}" in
    "" | --session | --session=* | --handoff) return 0 ;;
    session) [ "${2:-}" = attach ] ;;
    *) return 1 ;;
  esac
}

herdr() {
  local python result
  if _herdr_termius_attaches "$@" &&
    python="$(python3 -c 'import sys; print(sys.executable)' 2>/dev/null)" && [ -x "$python" ]; then
    PYTHONCOERCECLOCALE=0 "$python" "$_herdr_termius_attach" before "$@"
    result=$?
    PYTHONCOERCECLOCALE=0 "$python" "$_herdr_termius_attach" after "$@"
    return "$result"
  fi
  command herdr "$@"
}

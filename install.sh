#!/usr/bin/env bash

show_help() {
  cat <<'EOF'
Install hin-wx-ext and/or doi-Dogr-wx into the XKB configuration.
Each layout can be installed and removed independently.

  ./install.sh [options]   (default: both layouts)

Options:
  --hin-wx-ext     select only the Hindi (Wx, extended) layout
  --doi-dogr-wx    select only the Dogri (Dogra, phonetic) layout
  --user           user install: $XKB_CONFIG_ROOT or ~/.xkb (default)
  --system         system install: /usr/share/X11/xkb (sudo), or under
                    $DESTDIR when DESTDIR is set (packaging staging)
  --uninstall      remove the selected layout(s) (default: both)
  --dry-run        print what would happen, change nothing

With no layout flag, both layouts are selected. Layouts can be added
one at a time: installing hin-wx-ext first and doi-Dogr-wx later works.

Environment (mainly for testing and distro packaging):
  XKB_ROOT     xkb tree to read/patch for --system (default /usr/share/X11/xkb)
  DESTDIR      prefix prepended for --system packaging builds; with DESTDIR
                set, no sudo is used (files land under $DESTDIR$XKB_ROOT)
  XKB_FALLBACK extra -I dir for validation compile (default /usr/share/X11/xkb)
  SUDO         sudo command for --system (default: sudo)

Everything is idempotent: re-running skips work already done, and edited
EOF
}
# files get a .bak backup next to them before the first change in a run.
set -euo pipefail

SCRIPT_DIR="$(dirname "$(readlink -f "$0")")"
abs_path() { case "$1" in /* | "") printf '%s' "$1" ;; *) printf '%s/%s' "$PWD" "$1" ;; esac }
[ -n "${DESTDIR:-}" ] && DESTDIR="$(abs_path "$DESTDIR")"
[ -n "${XKB_CONFIG_ROOT:-}" ] && XKB_CONFIG_ROOT="$(abs_path "$XKB_CONFIG_ROOT")"
[ -n "${XKB_ROOT:-}" ] && XKB_ROOT="$(abs_path "$XKB_ROOT")"
cd "$SCRIPT_DIR"

BEGIN_MARK="# >>> hin-wx-ext-keyboard BEGIN (added by install.sh)"
END_MARK="# <<< hin-wx-ext-keyboard END"
ALL_LAYOUTS=(hin-wx-ext doi-Dogr-wx)

snippet_for() { echo "linux/$1.xkb"; }
xml_snippet_for() { echo "linux/$1.evdev.xml.snippet"; }
lst_for() { echo "linux/$1.evdev.lst.lines"; }

SCOPE="user"
ACTION="install"
DRY=0
WANT_HIN=0
WANT_DOI=0
for arg in "$@"; do
  case "$arg" in
  --user) SCOPE="user" ;;
  --system) SCOPE="system" ;;
  --uninstall) ACTION="uninstall" ;;
  --dry-run) DRY=1 ;;
  --hin-wx-ext) WANT_HIN=1 ;;
  --doi-dogr-wx) WANT_DOI=1 ;;
  -h | --help)
    show_help
    exit 0
    ;;
  *)
    echo "unknown argument: $arg (try --help)" >&2
    exit 2
    ;;
  esac
done
SELECTED=()
# (default: both when neither layout flag was given)
if [ "$WANT_HIN" = 0 ] && [ "$WANT_DOI" = 0 ]; then
  WANT_HIN=1
  WANT_DOI=1
fi
[ "$WANT_HIN" = 1 ] && SELECTED+=(hin-wx-ext)
[ "$WANT_DOI" = 1 ] && SELECTED+=(doi-Dogr-wx)

XKB_ROOT="${XKB_ROOT:-/usr/share/X11/xkb}"
DESTDIR="${DESTDIR:-}"
SUDO="${SUDO:-}"
if [ "$SCOPE" = "system" ] && [ -z "$DESTDIR" ] && [ "$(id -u)" -ne 0 ] && [ -z "$SUDO" ]; then
  SUDO="sudo"
fi
run() {
  if [ "$DRY" = 1 ]; then
    printf 'dry-run:'
    printf ' %q' "$@"
    printf '\n'
  else "$@"; fi
}
wrun() { # run, optionally via $SUDO (word-splitting of $SUDO is intended)
  if [ -n "$SUDO" ]; then run $SUDO "$@"; else run "$@"; fi
}
backup_once() {
  local f="$1"
  if [ -n "$DESTDIR" ]; then return 0; fi
  if [ -f "$f" ] && [ ! -f "$f.bak" ] && [ "$DRY" = 0 ]; then
    wrun cp -a "$f" "$f.bak"
    echo "backup: $f.bak"
  fi
}

if [ "$SCOPE" = "user" ]; then
  if [ -z "${XKB_CONFIG_ROOT:-}" ] && [ -z "${HOME:-}" ]; then
    echo "error: HOME is not set and XKB_CONFIG_ROOT is not set" >&2
    exit 1
  fi
  DEST_ROOT="${XKB_CONFIG_ROOT:-$HOME/.xkb}"
else
  DEST_ROOT="${DESTDIR}${XKB_ROOT}"
fi
CFG_ROOT="$DEST_ROOT"
SRC_ROOT="$XKB_ROOT"
SYMBOLS="$DEST_ROOT/symbols/in"
RULES_XML="$DEST_ROOT/rules/evdev.xml"
RULES_LST="$DEST_ROOT/rules/evdev.lst"
SRC_SYMBOLS="$SRC_ROOT/symbols/in"
SRC_XML="$SRC_ROOT/rules/evdev.xml"
SRC_LST="$SRC_ROOT/rules/evdev.lst"

# --- file patchers: always edit a temp copy, then install it back -------

patch_rules_xml() { # $1 = target, rest = snippet files (selected layouts)
  local target="$1"
  shift
  local tmp
  tmp="$(mktemp)"
  run cp "$target" "$tmp"
  if ! python3 - "$tmp" "$@" <<'PY'
import re, sys, pathlib
path = pathlib.Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
missing = []
for snip in sys.argv[2:]:
    snippet_text = re.sub(r"<!--.*?-->", "", pathlib.Path(snip).read_text(encoding="utf-8"), flags=re.S)
    for b in re.findall(r"<variant>.*?</variant>", snippet_text, flags=re.S):
        m = re.search(r"<name>([^<]+)</name>", b)
        if m and f"<name>{m.group(1)}</name>" not in text:
            missing.append(b)
if not missing:
    print(f"already present: {path}"); raise SystemExit(0)
anchor = -1
i = text.find("<name>hin-kagapa</name>")
if i >= 0:
    j = text.find("</variant>", i)
    if j >= 0:
        anchor = j + len("</variant>")
if anchor < 0:
    k = text.find("<name>in</name>")
    if k >= 0:
        anchor = text.find("</layoutList>", k)
if anchor < 0:
    print(f"error: cannot find the 'in' layout insertion point in {path}", file=sys.stderr)
    raise SystemExit(1)
path.write_text(text[:anchor] + "\n" + "\n".join(missing) + text[anchor:], encoding="utf-8")
print(f"patched: {path}")
PY
  then
    rm -f "$tmp"
    return 1
  fi
  wrun install -m 0644 "$tmp" "$target"
  rm -f "$tmp"
}

strip_rules_xml() { # $1 = target, rest = variant names to remove
  local target="$1"
  shift
  local tmp
  tmp="$(mktemp)"
  run cp "$target" "$tmp"
  if ! python3 - "$tmp" "$@" <<'PY'
import re, sys, pathlib
path = pathlib.Path(sys.argv[1]); names = sys.argv[2:]
text = path.read_text(encoding="utf-8")
alt = "|".join(re.escape(n) for n in names)
pat = (r"[ \t]*<variant>(?:\s|<!--.*?-->)*<configItem>(?:\s|<!--.*?-->)*"
       rf"<name>(?:{alt})</name>.*?</variant>[ \t]*\n?")
new, n = re.subn(pat, "", text, flags=re.S)
for nm in names:
    if f"<name>{nm}</name>" in new:
        print(f"error: could not remove variant {nm} from {path}", file=sys.stderr)
        raise SystemExit(1)
if n:
    path.write_text(new, encoding="utf-8")
    print(f"uninstall: removed {n} variant(s) from {path}")
PY
  then
    rm -f "$tmp"
    return 1
  fi
  wrun install -m 0644 "$tmp" "$target"
  rm -f "$tmp"
}

patch_rules_lst() { # $1 = target, rest = .lst.lines files (selected layouts)
  local target="$1"
  shift
  local tmp
  tmp="$(mktemp)"
  run cp "$target" "$tmp"
  if ! python3 - "$tmp" "$@" <<'PY'
import sys, pathlib
path = pathlib.Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
want = []
for f in sys.argv[2:]:
    want += [l for l in pathlib.Path(f).read_text(encoding="utf-8").splitlines() if l.strip()]
missing = [l for l in want if l.split()[0] not in text]
if not missing:
    print(f"already present: {path}"); raise SystemExit(0)
lines = text.splitlines(keepends=True)
idx = next((i for i, l in enumerate(lines) if l.strip() == "! option"), -1)
if idx < 0:
    print(f"error: no '! option' section marker in {path}", file=sys.stderr)
    raise SystemExit(1)
lines[idx:idx] = [l + "\n" for l in missing]
path.write_text("".join(lines), encoding="utf-8")
print(f"patched: {path}")
PY
  then
    rm -f "$tmp"
    return 1
  fi
  wrun install -m 0644 "$tmp" "$target"
  rm -f "$tmp"
}

strip_lst_file() { # $1 = target, rest = variant names to remove
  local target="$1"
  shift
  local tmp
  tmp="$(mktemp)"
  run cp "$target" "$tmp"
  if ! python3 - "$tmp" "$@" <<'PY'
import sys, pathlib
path = pathlib.Path(sys.argv[1]); names = set(sys.argv[2:])
lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
kept = [l for l in lines if not (l.split() and l.split()[0] in names)]
path.write_text("".join(kept), encoding="utf-8")
print(f"uninstall: {path}")
PY
  then
    rm -f "$tmp"
    return 1
  fi
  wrun install -m 0644 "$tmp" "$target"
  rm -f "$tmp"
}

insert_symbols() { # $1 = target, rest = pairs "name=file"
  local target="$1"
  shift
  local tmp
  tmp="$(mktemp)"
  run cp "$target" "$tmp"
  if ! python3 - "$tmp" "$BEGIN_MARK" "$END_MARK" "$@" <<'PY'
import re, sys, pathlib
path = pathlib.Path(sys.argv[1]); begin, end = sys.argv[2], sys.argv[3]
text = path.read_text(encoding="utf-8")
def block_of(name, src):
    m = re.search(rf'partial alphanumeric_keys\s*\n*xkb_symbols "{re.escape(name)}"', src)
    if not m:
        raise SystemExit(f"error: block {name} not found in source")
    depth, i, in_str = 0, src.index("{", m.start()), False
    while i < len(src):
        c = src[i]
        if in_str:
            if c == "\\": i += 1
            elif c == '"': in_str = False
        elif c == '"': in_str = True
        elif c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[m.start():i + 1] + ";\n"
        i += 1
    raise SystemExit(f"error: unterminated block {name}")
blocks = []
for pair in sys.argv[4:]:
    name, fname = pair.split("=", 1)
    if f'xkb_symbols "{name}"' not in text:
        blocks.append(block_of(name, pathlib.Path(fname).read_text(encoding="utf-8")))
if not blocks:
    print(f"already present: {path}"); raise SystemExit(0)
if begin in text:
    text = text.replace(end + "\n", "".join(blocks) + end + "\n", 1) \
        if (end + "\n") in text else text.replace(end, "".join(blocks) + end, 1)
else:
    text = text.rstrip() + "\n\n" + begin + "\n" + "".join(blocks) + end + "\n"
path.write_text(text, encoding="utf-8")
print(f"patched: {path}")
PY
  then
    rm -f "$tmp"
    return 1
  fi
  wrun install -m 0644 "$tmp" "$target"
  rm -f "$tmp"
}

strip_symbols_file() { # $1 = target, rest = layout names to remove
  local target="$1"
  shift
  local tmp
  tmp="$(mktemp)"
  run cp "$target" "$tmp"
  if ! python3 - "$tmp" "$BEGIN_MARK" "$END_MARK" "$@" <<'PY'
import re, sys, pathlib
path = pathlib.Path(sys.argv[1]); begin, end = sys.argv[2], sys.argv[3]
names = sys.argv[4:]
text = path.read_text(encoding="utf-8")
def remove_block(text, name):
    m = re.search(rf'partial alphanumeric_keys\s*\n*xkb_symbols "{re.escape(name)}"', text)
    if not m:
        return text, 0
    depth, i, in_str = 0, text.index("{", m.start()), False
    while i < len(text):
        c = text[i]
        if in_str:
            if c == "\\": i += 1
            elif c == '"': in_str = False
        elif c == '"': in_str = True
        elif c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                endpos = i + 1
                if text[endpos:endpos + 1] == ";":
                    endpos += 1
                return text[:m.start()].rstrip() + "\n" + text[endpos:].lstrip("\n"), 1
        i += 1
    raise SystemExit(f"error: unterminated block {name} in {path}")
total = 0
for nm in names:
    text, n = remove_block(text, nm); total += n
if total and begin in text and not any(f'xkb_symbols "{n}"' in text for n in names) \
        and 'xkb_symbols "hin-wx-ext"' not in text and 'xkb_symbols "doi-Dogr-wx"' not in text:
    a = text.index(begin); b = text.index(end, a) + len(end)
    text = text[:a].rstrip() + "\n" + text[b:].lstrip("\n")
if total:
    path.write_text(text, encoding="utf-8")
    print(f"uninstall: removed {total} layout block(s) from {path}")
PY
  then
    rm -f "$tmp"
    return 1
  fi
  wrun install -m 0644 "$tmp" "$target"
  rm -f "$tmp"
}

validate() { # $1 = xkb root, rest = variants to compile
  local root="$1"
  shift
  local tmp fb have_comp=0 have_cli=0
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN
  fb="${XKB_FALLBACK:-}"
  [ -z "$fb" ] && [ -d /usr/share/X11/xkb ] && fb="/usr/share/X11/xkb"
  if command -v xkbcomp >/dev/null 2>&1; then
    have_comp=1
    local -a incs=(-I"$root")
    [ -n "$fb" ] && [ "$fb" != "$root" ] && incs+=(-I"$fb")
    for v in "$@"; do
      cat >"$tmp/keymap.xkb" <<EOF
xkb_keymap {
  xkb_keycodes  { include "evdev" };
  xkb_types     { include "complete" };
  xkb_compat    { include "complete" };
  xkb_symbols   { include "in($v)" };
  xkb_geometry  { include "pc" };
};
EOF
      if ! xkbcomp "${incs[@]}" "$tmp/keymap.xkb" "$tmp/out.xkb" 2>"$tmp/err"; then
        cat "$tmp/err" >&2
        echo "error: $v does not compile" >&2
        return 1
      fi
    done
  fi
  if command -v xkbcli >/dev/null 2>&1; then
    have_cli=1
    for v in "$@"; do
      local -a cargs=(compile-keymap --include "$root" --include-defaults)
      [ -n "$fb" ] && [ "$fb" != "$root" ] && cargs+=(--include "$fb")
      if ! xkbcli "${cargs[@]}" --layout in --variant "$v" >"$tmp/out" 2>"$tmp/err"; then
        cat "$tmp/err" >&2
        echo "error: libxkbcommon cannot compile $v from $root" >&2
        return 1
      fi
      if grep -qi error "$tmp/err"; then
        cat "$tmp/err" >&2
        echo "error: libxkbcommon reported errors compiling $v from $root" >&2
        return 1
      fi
    done
    xkbcli compile-keymap --layout in --variant "$1" >"$tmp/out" 2>"$tmp/err" || true
    if grep -qi error "$tmp/err"; then
      echo "note: libxkbcommon logs errors from another xkb root earlier in its" >&2
      echo "search path (often ~/.config/xkb/symbols/in); it still finds and loads" >&2
      echo "the layout from $root, but fixing that file removes the log spam:" >&2
      grep -i error "$tmp/err" >&2 || true
    fi
  fi
  if [ "$have_comp" = 0 ] && [ "$have_cli" = 0 ]; then
    echo "error: neither xkbcomp nor xkbcli found; cannot validate" >&2
    return 1
  fi
  rm -rf "$tmp"
  trap - RETURN
  echo "validation OK: $* compile"
}

preflight() {
  command -v python3 >/dev/null 2>&1 || {
    echo "error: python3 not found" >&2
    return 1
  }
  local f n
  for f in "$SRC_SYMBOLS" "$SRC_XML" "$SRC_LST"; do
    [ -f "$f" ] || {
      echo "error: required source file not found: $f" >&2
      return 1
    }
  done
  for n in "${SELECTED[@]}"; do
    for f in "$(snippet_for "$n")" "$(xml_snippet_for "$n")" "$(lst_for "$n")"; do
      [ -f "$f" ] || {
        echo "error: required source file not found: $f" >&2
        return 1
      }
    done
  done
  if [ -f "$SYMBOLS" ]; then
    local has_b=0 has_e=0
    grep -qF "$BEGIN_MARK" "$SYMBOLS" && has_b=1 || true
    grep -qF "$END_MARK" "$SYMBOLS" && has_e=1 || true
    if [ "$has_b" != "$has_e" ]; then
      echo "error: truncated hin-wx-ext block in $SYMBOLS (BEGIN/END marker mismatch)." >&2
      echo "Restore $SYMBOLS from $SYMBOLS.bak or remove the block manually, then re-run." >&2
      return 1
    fi
  fi
  if [ "$ACTION" = "install" ]; then
    local anchor_file="$SRC_XML"
    [ -f "$RULES_XML" ] && anchor_file="$RULES_XML"
    if ! grep -q "hin-kagapa" "$anchor_file" && ! grep -q "<name>in</name>" "$anchor_file"; then
      echo "error: cannot locate the 'in' layout in $anchor_file" >&2
      return 1
    fi
    grep -q "! option" "$SRC_LST" || {
      echo "error: no '! option' marker in $SRC_LST" >&2
      return 1
    }
  fi
}

install_all() {
  echo "mode: $SCOPE  layouts: ${SELECTED[*]}  config root: $CFG_ROOT"
  if [ "$DRY" = 0 ]; then preflight; fi
  wrun mkdir -p "$(dirname "$SYMBOLS")"
  [ -f "$SYMBOLS" ] && backup_once "$SYMBOLS"
  if [ ! -f "$SYMBOLS" ]; then
    echo "copy system symbols file: $SRC_SYMBOLS -> $SYMBOLS"
    wrun cp "$SRC_SYMBOLS" "$SYMBOLS"
  fi
  local pairs=() missing_sym=0 n
  for n in "${SELECTED[@]}"; do
    pairs+=("$n=$(snippet_for "$n")")
    grep -q "xkb_symbols \"$n\"" "$SYMBOLS" 2>/dev/null || missing_sym=1
  done
  if [ "$missing_sym" = 0 ]; then
    echo "already present: $SYMBOLS (${SELECTED[*]})"
  elif [ "$DRY" = 1 ]; then
    echo "dry-run: insert ${SELECTED[*]} into $SYMBOLS"
  else insert_symbols "$SYMBOLS" "${pairs[@]}" || return 1; fi
  wrun mkdir -p "$(dirname "$RULES_XML")"
  [ -f "$RULES_XML" ] && backup_once "$RULES_XML"
  [ -f "$RULES_LST" ] && backup_once "$RULES_LST"
  if [ ! -f "$RULES_XML" ]; then
    echo "copy system rules: $SRC_XML -> $RULES_XML"
    wrun cp "$SRC_XML" "$RULES_XML"
  fi
  if [ ! -f "$RULES_LST" ]; then
    echo "copy system rules: $SRC_LST -> $RULES_LST"
    wrun cp "$SRC_LST" "$RULES_LST"
  fi
  local xml_files=() lst_files=() missing_xml=0 missing_lst=0
  for n in "${SELECTED[@]}"; do
    xml_files+=("$(xml_snippet_for "$n")")
    lst_files+=("$(lst_for "$n")")
    grep -q "<name>$n</name>" "$RULES_XML" 2>/dev/null || missing_xml=1
    grep -q "^  $n" "$RULES_LST" 2>/dev/null || missing_lst=1
  done
  if [ "$missing_xml" = 0 ]; then
    echo "already present: $RULES_XML (${SELECTED[*]})"
  elif [ "$DRY" = 1 ]; then
    echo "dry-run: patch $RULES_XML (sudo: $SUDO)"
  else patch_rules_xml "$RULES_XML" "${xml_files[@]}" || return 1; fi
  if [ "$missing_lst" = 0 ]; then
    echo "already present: $RULES_LST (${SELECTED[*]})"
  elif [ "$DRY" = 1 ]; then
    echo "dry-run: patch $RULES_LST (sudo: $SUDO)"
  else patch_rules_lst "$RULES_LST" "${lst_files[@]}" || return 1; fi
  if [ "$DRY" = 0 ]; then validate "$CFG_ROOT" "${SELECTED[@]}" || return 1; fi
  if [ "$DRY" = 0 ]; then
    cat <<EOF

Installed: ${SELECTED[*]}. Now select the layout:
  X11:     setxkbmap -layout in -variant hin-wx-ext
           setxkbmap -layout in -variant doi-Dogr-wx
  GNOME:   Settings > Keyboard > Input Sources > + > Hindi (Wx, extended)
           (log out/in if it does not appear yet)
  KDE:     Settings > Keyboard > Layouts. Note: KDE's layout *preview*
           may fail for user-installed layouts (known KDE limitation;
           related bug 503891) -- use --system if you want the preview,
           or tools/preview.py for screenshot-able diagrams.
           The layout itself works when selected.
Backups (if edited files existed) are kept as *.bak next to the originals.
EOF
  else
    echo "dry-run: no changes made"
  fi
}

uninstall_all() {
  echo "uninstall: ${SELECTED[*]} from $CFG_ROOT"
  local fail=0
  for f in "$SYMBOLS" "$RULES_XML" "$RULES_LST"; do
    [ -f "$f" ] && backup_once "$f"
  done
  if [ -f "$SYMBOLS" ] && grep -qF "$BEGIN_MARK" "$SYMBOLS"; then
    if [ "$DRY" = 1 ]; then
      echo "dry-run: strip ${SELECTED[*]} from $SYMBOLS"
    else strip_symbols_file "$SYMBOLS" "${SELECTED[@]}" || fail=1; fi
  else echo "nothing to remove in $SYMBOLS"; fi
  if [ -f "$RULES_XML" ]; then
    local any=0 n
    for n in "${SELECTED[@]}"; do grep -q "<name>$n</name>" "$RULES_XML" && any=1; done
    if [ "$any" = 1 ]; then
      if [ "$DRY" = 1 ]; then
        echo "dry-run: strip ${SELECTED[*]} from $RULES_XML"
      else strip_rules_xml "$RULES_XML" "${SELECTED[@]}" || fail=1; fi
    fi
  fi
  if [ -f "$RULES_LST" ]; then
    local any=0 n
    for n in "${SELECTED[@]}"; do grep -q "^  $n" "$RULES_LST" && any=1; done
    if [ "$any" = 1 ]; then
      if [ "$DRY" = 1 ]; then
        echo "dry-run: remove ${SELECTED[*]} from $RULES_LST"
      else strip_lst_file "$RULES_LST" "${SELECTED[@]}" || fail=1; fi
    fi
  fi
  if [ "$fail" != 0 ]; then
    echo "error: uninstall incomplete (see above)" >&2
    return 1
  fi
  echo "Done. (User copies under $CFG_ROOT are now plain copies of the system"
  echo "files again; delete that directory if you no longer want them.)"
}

case "$ACTION" in
install) install_all ;;
uninstall) uninstall_all ;;
esac

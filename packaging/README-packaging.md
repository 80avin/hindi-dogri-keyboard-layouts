# Packaging (drafts)

These are starting points, **not** published packages. The supported
install path today is `../install.sh` (see the top-level README).

Why a script first: the layouts patch files owned by xkb-data
(`symbols/in`, `rules/evdev.xml`, `rules/evdev.lst`), whose exact
formatting varies by distro/version. A distro package should ideally
ship drop-in files and a trigger-safe merge (dpkg-maintscript-helper /
rpm macros / Arch `.install`), and needs a maintainer, signing, and
name approval in each distro. `install.sh` already does the merge
idempotently with backups, and supports packaging-style installs:

```sh
DESTDIR=/tmp/stage ./install.sh --system
# -> files under /tmp/stage/usr/share/X11/xkb/...
```

Drafts included:

- `PKGBUILD` — Arch (AUR-style). Installs via `DESTDIR` staging.
- `hin-wx-ext.spec` — RPM skeleton (Fedora/openSUSE style).
- `debian/` — minimal DEB skeleton (`control`, `rules`, `changelog`).

Before publishing any of these: pick the final upstream name/version,
add the license file, test install *and* upgrade/removal on a clean
system of that distro, and make sure removal restores the xkb-data
files (or, better, switch to drop-in files that do not patch
xkb-data's files at all). As drafted they ship modified copies of
xkeyboard-config-owned files, so a real package additionally needs
Conflicts/Replaces plus maintainer scriptlets (or the drop-in design)
to avoid file conflicts with the dependency. The DESTDIR example
above works from an empty stage: install.sh copies the xkb files
from the build host's live $XKB_ROOT.

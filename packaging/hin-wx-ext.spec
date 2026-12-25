# Draft RPM spec -- not published yet. See README-packaging.md.
Name:           hin-wx-ext-keyboard
Version:        0.1.0
Release:        1%{?dist}
Summary:        Hindi Wx-extended and Dogri (Dogra) phonetic keyboard layouts
License:        LicenseRef-Proprietary  # draft: set the real license before publishing
BuildRequires:  python3
Requires:       xkeyboard-config
BuildArch:      noarch

%description
hin-wx-ext adds the characters hin-kagapa has but hin-wx lacks, on the
same keys. doi-Dogr-wx is a phonetic Dogri layout in the Dogra script.

%prep
# (source tree unpacked here)

%build
python3 tools/generate.py --check

%install
DESTDIR=%{buildroot} ./install.sh --system

%files
/usr/share/X11/xkb/symbols/in
/usr/share/X11/xkb/rules/evdev.xml
/usr/share/X11/xkb/rules/evdev.lst
%doc README.md docs

%changelog
* Fri Dec 11 2026 Maintainer TBD <tbd@example.invalid> - 0.1.0-1
- Initial draft, not yet published

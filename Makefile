.PHONY: generate check install-user install-system uninstall test

generate:
	python3 tools/generate.py

check:
	python3 tools/generate.py --check

install-user:
	./install.sh --user

install-system:
	./install.sh --system

uninstall:
	./install.sh --uninstall

test: check
	python3 -c "import json; [json.load(open(f,encoding='utf-8')) for f in ('heliboard/hin-wx-ext.json','heliboard/doi-Takr-wx.json')]; print('heliboard json ok')"
	python3 -c "d=open('windows/hin-wx-ext.klc',encoding='utf-16').read(); assert '0967' in d and 'ENDKBD' in d; d=open('windows/doi-Takr-wx.klc',encoding='utf-16').read(); assert '11680' in d and 'ENDKBD' in d; print('klc ok')"

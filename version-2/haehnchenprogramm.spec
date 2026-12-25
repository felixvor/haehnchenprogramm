# -*- mode: python ; coding: utf-8 -*-
a = Analysis(
    ['start.py'],
    datas=[('ui/dist/index.html', 'ui')],
    hiddenimports=['win32print'],
    excludes=['tkinter', 'PIL', 'numpy', 'pytest', 'flask', 'openpyxl', 'playwright'],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name='Hähnchenprogramm', icon='haehnchen.ico', console=False, upx=False,
)

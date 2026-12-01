# -*- mode: python ; coding: utf-8 -*-
import os

a = Analysis(
    ['ASCII to Hex.py'],
    pathex=[],
    binaries=[],
    datas=[('ASCII_to_HEX.ico', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter', 'unittest', 'pydoc', 'sqlite3', 'email', 'html.parser',
        'http', 'xml', 'xmlrpc', 'urllib.request', 'asyncio', 'multiprocessing',
        'concurrent', 'distutils', 'setuptools', 'pip', 'wheel', 'logging.config',
        'doctest', 'test', 'pdb', 'idlelib', 'curses', 'zoneinfo',
        'PySide6.QtNetwork', 'PySide6.QtQml', 'PySide6.QtQuick',
        'PySide6.QtWebEngine', 'PySide6.QtWebEngineCore', 'PySide6.QtWebEngineWidgets',
        'PySide6.QtPdf', 'PySide6.QtPdfWidgets', 'PySide6.QtMultimedia',
        'PySide6.QtMultimediaWidgets', 'PySide6.Qt3DCore', 'PySide6.QtSensors',
        'PySide6.QtPositioning', 'PySide6.QtBluetooth', 'PySide6.QtNfc',
        'PySide6.QtSpatialAudio', 'PySide6.QtCharts', 'PySide6.QtSql',
        'PySide6.QtTest', 'PySide6.QtXml', 'PySide6.QtOpenGL',
        'PySide6.QtOpenGLWidgets', 'PySide6.QtPrintSupport', 'PySide6.QtDesigner',
        'PySide6.QtHelp', 'PySide6.QtUiTools', 'PySide6.QtSvg',
        'PySide6.QtSvgWidgets', 'PySide6.QtDBus'
    ],
    noarchive=False,
    optimize=2,
)

# Strip heavy software rasterizers & unused plugins to drastically reduce bundle size
excluded_binaries = {
    'opengl32sw.dll', 'd3dcompiler_47.dll', 'dxcompiler.dll', 'dxil.dll',
    'Qt6OpenGL.dll', 'QtOpenGL.pyd', 'Qt6Svg.dll', 'Qt6Pdf.dll'
}

a.binaries = [
    x for x in a.binaries
    if os.path.basename(x[0]).lower() not in {b.lower() for b in excluded_binaries}
    and not any(k in x[0].lower() for k in ['tls', 'networkinformation', 'qwebp', 'qtiff', 'qpdf', 'qsvg'])
]

# Exclude unused translation catalogs from PySide6
a.datas = [
    x for x in a.datas
    if not x[0].replace('\\', '/').startswith('PySide6/translations')
]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ASCII to Hex',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    uac_admin=False,
    icon=['ASCII_to_HEX.ico'],
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='ASCII to Hex',
)

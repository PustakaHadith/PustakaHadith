# -*- mode: python ; coding: utf-8 -*-
# PustakaHadith-macos.spec — versi macOS (arm64, .app bundle)
# Adaptasi daripada PustakaHadith.spec — rujuk docs/KERANGKA_MACOS.md §1.
# Dijalankan oleh scripts/macos/bina.sh pada runner macos-latest.
from PyInstaller.utils.hooks import collect_all
from PyInstaller.utils.hooks import copy_metadata
import io
import re


def _baca_versi():
    try:
        with io.open('VERSI.py', encoding='utf-8') as f:
            m = re.search(r'^VERSI\s*=\s*"(\d+\.\d+\.\d+)"', f.read(), re.M)
            if m:
                return m.group(1)
    except OSError:
        pass
    return '0.0.0'


VERSI = _baca_versi()

datas = [('app.ico', '.'), ('sunnah_map', 'sunnah_map'), ('.cache_models', '.cache_models'), ('profil_model.json', '.'), ('latar_globe_dunia.png', '.'), ('latar_globe_timeline.png', '.'), ('data', 'data'), ('hadis.db', '.'), ('hadis_faiss.index', '.'), ('hadis_id_map.pkl', '.'), ('fonts', 'fonts')]
binaries = []
hiddenimports = []
datas += copy_metadata('sentence-transformers')
datas += copy_metadata('transformers')
datas += copy_metadata('torch')
tmp_ret = collect_all('sentence_transformers')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('transformers')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('tokenizers')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('faiss')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['cv2', 'PIL'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='PustakaHadith',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch='arm64',
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='PustakaHadith',
)

app = BUNDLE(
    coll,
    name='PustakaHadith.app',
    icon='app.icns',
    bundle_identifier='my.pustakahadith.PustakaHadith',
    version=VERSI,
    info_plist={
        'CFBundleName': 'PustakaHadith',
        'CFBundleShortVersionString': VERSI,
        'CFBundleVersion': VERSI,
        'NSHighResolutionCapable': True,
        'LSApplicationCategoryType': 'public.app-category.reference',
    },
)

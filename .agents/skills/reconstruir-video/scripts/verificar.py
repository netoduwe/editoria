"""Confere se a máquina tem tudo para rodar a skill. Uso: python scripts/verificar.py"""
import importlib, os, shutil, subprocess, sys
ok = True
def item(nome, bom, dica=''):
    global ok; ok &= bom; print(('OK   ' if bom else 'FALTA') + ' ' + nome + ('' if bom else '  -> ' + dica))
item('Python 3.10+', sys.version_info >= (3, 10), 'instale Python 3.12')
for m in ['faster_whisper', 'numpy', 'PIL', 'playwright']:
    try: importlib.import_module(m); item(m, True)
    except Exception: item(m, False, 'pip install -r requirements.txt')
item('ffmpeg', bool(shutil.which('ffmpeg')) and bool(shutil.which('ffprobe')), 'winget install Gyan.FFmpeg')
item('yt-dlp', bool(shutil.which('yt-dlp')) or importlib.util.find_spec('yt_dlp') is not None, 'pip install yt-dlp')
ch = os.environ.get('CHROME') or r'C:\Program Files\Google\Chrome\Application\chrome.exe'
item('Chrome (CHROME)', os.path.exists(ch), 'instale o Chrome e defina CHROME')
if ok:
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p: b = p.chromium.launch(executable_path=ch); b.close()
        item('navegador de render abre', True)
    except Exception as e: item('navegador de render abre', False, str(e)[:120])
print('\nTUDO PRONTO' if ok else '\nCorrija os itens FALTA e rode de novo.')
sys.exit(0 if ok else 1)

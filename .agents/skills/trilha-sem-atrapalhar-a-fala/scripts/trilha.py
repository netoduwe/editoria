"""Mixagem local de uma faixa autorizada com voz. Requer FFmpeg, NumPy e faster-whisper."""
import argparse, difflib, json, re, subprocess as sp, sys, unicodedata
from pathlib import Path
import numpy as np
S = 48000
KW = 'highpass=f=60,highshelf=f=1500:g=4'  # aproxima o peso do ouvido (LUFS) para comparar voz e música
db = lambda a: 20 * np.log10(np.asarray(a) + 1e-9)
amp = lambda d: 10 ** (np.asarray(d) / 20)


def ler(arq, filtro='anull', sr=S, canais=2):
    r = sp.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(arq), '-vn', '-map', '0:a:0', '-af', filtro,
                '-ac', str(canais), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True)
    if not r.stdout:
        sys.exit(f'Sem áudio legível em {arq}: {r.stderr.decode(errors="ignore")[:300]}')
    return np.frombuffer(r.stdout, '<f4').reshape(-1, canais).copy()


def duracao(arq):
    r = sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(arq)],
               capture_output=True, text=True)
    if r.returncode or not r.stdout.strip():
        sys.exit(f'Não consegui abrir {arq}: {r.stderr[:300]}')
    return float(r.stdout)


def rms(x):
    return float(np.sqrt((x ** 2).mean() + 1e-12)) if len(x) else 1e-6


def falas(arq):
    """Trechos de fala [ini, fim] em segundos (detector Silero, vem no faster-whisper)."""
    from faster_whisper.vad import VadOptions, get_speech_timestamps
    x = ler(arq, sr=16000, canais=1)[:, 0]
    o = VadOptions(threshold=.5, min_silence_duration_ms=250, speech_pad_ms=60)
    return [(a['start'] / 16000, a['end'] / 16000) for a in get_speech_timestamps(x, o)]


_modelo = {}
def transcrever(arq_ou_audio, modelo='small', idioma=None, canto=False):
    from faster_whisper import WhisperModel
    if modelo not in _modelo:
        _modelo[modelo] = WhisperModel(modelo, device='cpu', compute_type='int8')
    a = ler(arq_ou_audio, sr=16000, canais=1)[:, 0] if isinstance(arq_ou_audio, (str, Path)) else arq_ou_audio
    seg, info = _modelo[modelo].transcribe(a, language=idioma, vad_filter=not canto, max_new_tokens=60 if canto else None, condition_on_previous_text=False, temperature=0)
    seg = [s for s in seg if s.avg_logprob > -1 and (canto or s.no_speech_prob < .6)]
    t = unicodedata.normalize('NFKD', ' '.join(s.text for s in seg).lower())
    return re.findall(r'[a-z0-9]+', t.encode('ascii', 'ignore').decode()), info.language


def melhor_trecho(x, sr, dur):
    """Janela mais estável da música, começando num ataque. Devolve (início, variação em dB)."""
    n = max(1, len(x) // sr)
    e = np.array([db(rms(x[k * sr:(k + 1) * sr])) for k in range(n)])
    w = min(int(np.ceil(dur)), n)
    piso = np.percentile(e, 60) - 9
    op = [(e[k:k + w].std() + .3 * np.ptp(e[k:k + w]) + (6 if e[k] < piso else 0), k) for k in range(0, max(1, n - w + 1))]
    var, k = min(op)
    h = sr // 100
    y = x[max(0, k * sr - sr):(k + 1) * sr]
    env = np.array([rms(y[j:j + h]) for j in range(0, max(1, len(y) - h), h)])
    subida = np.diff(db(env), prepend=db(env[0])) * (env > .3 * env.max())
    j = int(np.argmax(subida)) if len(env) > 2 and k else 0
    return max(0, (max(0, k * sr - sr) + j * h) / sr - .01) if k else 0.0, float(var)


def loud(arq):
    r = sp.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', str(arq), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
               capture_output=True, text=True, encoding='utf8', errors='ignore').stderr
    r = r[r.rindex('Summary'):]
    return float(re.search(r'I:\s+(-?[\d.]+)', r)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', r)[1])


def md5_video(arq):
    return sp.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(arq), '-map', '0:v:0', '-c', 'copy', '-f', 'md5', '-'],
                  capture_output=True, text=True).stdout.strip()


def emendar(m, n):
    """Repete a música com cruzamento de 4 s quando ela é menor que o vídeo."""
    f = min(4 * S, len(m) // 4)
    out = m
    while len(out) < n:
        t = np.linspace(0, np.pi / 2, f)[:, None]
        out = np.vstack([out[:-f], out[-f:] * np.cos(t) + m[:f] * np.sin(t), m[f:]])
    return out[:n]


def mixar(a):
    video, saida = Path(a.video), Path(a.saida)
    if saida.resolve() in (video.resolve(), Path(a.musica).resolve()):
        sys.exit('A saída não pode ser o próprio original.')
    saida.parent.mkdir(parents=True, exist_ok=True)
    info = {}
    j = Path(a.musica).parent / 'trilhas.json'
    if j.exists():
        info = next((c for c in json.loads(j.read_text('utf8')) if Path(c['arquivo']).name == Path(a.musica).name), {})
    if info.get('so_amostra'):
        sys.exit(f'Isto é só a amostra de 30 s. Pegue a faixa inteira ({info["pagina"]}) e passe o arquivo dela.')
    if info.get('parcial'):
        sys.exit('Use o arquivo integral autorizado.')
    if not video.is_file() or not Path(a.musica).is_file() or saida.suffix.lower() != '.mp4':
        sys.exit('Informe vídeo e música locais e uma saída MP4.')
    if any(saida.with_suffix(ext).exists() for ext in ('.mp4','.mix.wav','.trilha.json')) or saida.exists():
        sys.exit('Escolha outro nome para a saída.')
    voz, vozk = ler(video, 'aresample=async=1:first_pts=0'), ler(video, 'aresample=async=1:first_pts=0,' + KW)
    n = max(len(voz), int(duracao(video) * S))
    pad = lambda x: np.vstack([x[:n], np.zeros((max(0, n - len(x)), 2), 'f4')])
    voz, vozk = pad(voz), pad(vozk)
    fs = falas(video)
    if not fs:
        sys.exit('Não achei fala neste vídeo. Este mixador é para vídeo falado.')
    corte = lambda x, i, f: x[int(i * S):int(f * S)]
    dentro = np.zeros(n, bool)
    for i, f in fs:
        dentro[int(i * S):int(f * S)] = True
    ref = float(db(rms(vozk[dentro])))
    fundo = float(db(rms(vozk[~dentro]))) if (~dentro).sum() > S else -99
    if fundo > ref - 20:
        aviso = f'As pausas estão só {ref - fundo:.0f} dB abaixo da fala. O vídeo pode já ter música, efeitos ou ruído forte.'
        if not a.forcar:
            sys.exit(aviso + ' Use a versão sem música. Se for só ruído de ambiente, repita com --forcar.')
        print('AVISO:', aviso)

    # música: abre só um pouco de espaço para a voz e segura o grave; cortar agudo deixa a música abafada
    eq = 'highpass=f=40,lowshelf=f=150:g=-5,equalizer=f=2200:t=q:w=0.8:g=-2'
    dur = n / S
    m = ler(a.musica, eq)
    ini = a.inicio if a.inicio is not None else info.get('inicio')  # o trecho que já passou no teste de canto
    ini = ini if ini is not None else melhor_trecho(ler(a.musica, sr=16000, canais=1)[:, 0], 16000, dur)[0]
    m = emendar(m[int(ini * S):] if len(m) - ini * S >= n else m, n)
    mk = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(S), '-i', '-', '-af', KW, '-f', 'f32le', '-'],
                              input=m.astype('<f4').tobytes(), capture_output=True).stdout, '<f4').reshape(-1, 2)[:n]
    # nivela a própria música devagar (janela de 3 s); limite baixo, para não achatar a entrada da batida nem bombear
    passo = S // 100
    q = np.arange(0, n, passo)
    def movel(x, seg):
        ac = np.concatenate([[0], np.cumsum((x ** 2).mean(1), dtype='f8')])
        ma, mb = np.clip(q - int(seg * S / 2), 0, len(x) - 1), np.clip(q + int(seg * S / 2), 1, len(x))
        return db(np.sqrt((ac[mb] - ac[ma]) / np.maximum(1, mb - ma)))
    base = float(db(rms(mk)))
    nivelar = np.clip(base - movel(mk, 3), -a.nivelar, a.nivelar)
    # quando a pessoa fala mais baixo, a música baixa junto (até 3 dB)
    baixo = np.clip(movel(vozk, 1.5) - ref + 1, -3, 0)

    # curva alvo: recua durante a fala (junta pausas < 0,8 s para não bombear) e abre um pouco nas pausas
    juntas = []
    for i, f in fs:
        if juntas and i - juntas[-1][1] < .8:
            juntas[-1][1] = f
        else:
            juntas.append([i, f])
    alvo = np.full(len(q), float(a.pausa))
    for i, f in juntas:
        k = slice(int(max(0, i - .25) * 100), int((f + .15) * 100) + 1)
        alvo[k] = baixo[k]
    curva, g = np.empty(len(q)), alvo[0]
    for k, t in enumerate(alvo):
        g += (t - g) * (1 - np.exp(-.01 / (.08 if t < g else .5)))
        curva[k] = g
    fim = fs[-1][1]
    solta = max(.3, min(1.5, dur - fim))
    fade = np.interp(q / S, [0, .05, max(.06, dur - solta), dur], [0, 1, 1, 0])
    tmp = saida.with_suffix('.mix.wav')
    # referência: a mesma fala, no volume final e sem música, para não culpar a música por erro do Whisper
    ganho_voz = amp(min(a.lufs - loud(video)[0], -1 - loud(video)[1]))
    antes, idioma = transcrever(ler(video, sr=16000, canais=1)[:, 0] * np.float32(ganho_voz), a.modelo)
    margem = a.margem
    for tentativa in range(3):
        ganho = np.interp(np.arange(n), q, (amp(curva + nivelar + ref - margem - base) * fade))[:, None]
        mus, musk = m * ganho, mk * ganho[:len(mk)]
        mix = (voz + mus).astype('<f4')
        def grava(vol):
            sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(S), '-i', '-', '-af',
                    f'volume={vol}dB,alimiter=limit=0.8:attack=5:release=80:level=false:latency=true,aresample={S}',
                    '-c:a', 'pcm_f32le', str(tmp)], input=mix.tobytes(), check=True)
        grava(0); v1 = a.lufs - loud(tmp)[0]
        grava(v1); v1 += a.lufs - loud(tmp)[0]
        grava(v1)
        sp.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', str(video), '-i', str(tmp), '-map', '0:v:0', '-map', '1:a', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(saida)], check=True)
        depois = transcrever(saida, a.modelo, idioma)[0]
        sm = difflib.SequenceMatcher(None, antes, depois, autojunk=False)
        igual = difflib.SequenceMatcher(None, ' '.join(antes), ' '.join(depois), autojunk=False).ratio()  # por letra: 'pra' e 'para' quase não contam
        if igual >= .96 or tentativa == 2:
            break
        margem += 4
        print(f'Fala reconhecida caiu para {igual:.0%}. Refazendo com a música 4 dB mais baixa.')
    tmp.unlink()
    # voz menos música a cada segundo de fala (ignora respiros)
    jan = [(k / 2, k / 2 + 1) for k in range(int(2 * dur) - 1) if dentro[int(k / 2 * S):int((k / 2 + 1) * S)].mean() > .8]
    dif = [float(db(rms(corte(vozk, i, f))) - db(rms(corte(musk, i, f)))) for i, f in jan] or [margem]
    I, TP = loud(saida)
    # quanto o mixador mexeu no volume da música, e o que sobra dela num celular (acima de 300 Hz)
    miolo = (curva + nivelar)[100:max(101, int((dur - solta) * 100))]
    fino = lambda y: db(rms(np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(S), '-i', '-', '-af', 'highpass=f=300,highpass=f=300',
                                                  '-f', 'f32le', '-'], input=y.astype('<f4').tobytes(), capture_output=True).stdout, '<f4')))
    r = dict(saida=str(saida.resolve()), musica=info.get('titulo', Path(a.musica).name), autor=info.get('autor'),
             pagina=info.get('pagina'), licenca=info.get('licenca', 'verificar'), inicio_musica=round(float(ini), 2),
             voz_acima_da_musica_db=dict(pedido=margem, mediana=round(float(np.median(dif)), 1), pior_trecho=round(min(dif), 1)),
             oscilacao_da_musica_db=round(float(np.ptp(miolo)), 1), voz_acima_no_celular_db=round(float(fino(voz) - fino(mus)), 1),
             fala_igual_ao_original=round(igual, 3),
             trocas=[[' '.join(antes[x:y]), ' '.join(depois[u:v])] for o, x, y, u, v in sm.get_opcodes() if o != 'equal'][:12],
             lufs=I, pico_dbtp=TP, duracao=[round(duracao(video), 2), round(duracao(saida), 2)],
             imagem_identica=md5_video(video) == md5_video(saida))
    r['aprovado'] = bool(igual >= .96 and min(dif) >= 8 and abs(I - a.lufs) <= 1 and TP <= -1 and r['imagem_identica']
                         and abs(r['duracao'][0] - r['duracao'][1]) < .15)
    saida.with_suffix('.trilha.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), 'utf8')
    print(json.dumps(r, ensure_ascii=False, indent=1))
    sys.exit(0 if r['aprovado'] else 2)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); sys.stderr.reconfigure(encoding='utf8')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='cmd', required=True)
    x = s.add_parser('mixar'); x.add_argument('video'); x.add_argument('musica'); x.add_argument('saida'); x.add_argument('--margem', type=float, default=16)
    x.add_argument('--pausa', type=float, default=2); x.add_argument('--nivelar', type=float, default=2); x.add_argument('--inicio', type=float); x.add_argument('--lufs', type=float, default=-16)
    x.add_argument('--modelo', default='small'); x.add_argument('--forcar', action='store_true')
    a = p.parse_args()
    mixar(a)

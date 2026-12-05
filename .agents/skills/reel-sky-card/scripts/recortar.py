"""Recorta o apresentador do fundo (MediaPipe selfie segmenter) -> pessoa.webm com transparência (VP9 alpha).
Uso: python recortar.py voz.mp4 pessoa.webm"""
import subprocess, sys
from pathlib import Path
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision

src, out = sys.argv[1], sys.argv[2]
modelo = Path(__file__).parent / 'selfie_segmenter.tflite'
w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src]).decode().strip().split(','))
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=mpp.BaseOptions(model_asset_path=str(modelo)), running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-r', '30', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}', '-r', '30', '-i', '-',
                       '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '6M', '-deadline', 'realtime', '-cpu-used', '8', '-row-mt', '1', out], stdin=subprocess.PIPE)
prev, i = None, 0
while True:
    b = rd.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
    m = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=f), int(i * 1000 / 30)).confidence_masks[0].numpy_view()
    m = np.clip((m - .35) / .3, 0, 1)                       # borda firme
    prev = m if prev is None else .6 * m + .4 * prev        # suaviza tremor entre quadros
    wr.stdin.write(np.dstack([f, (prev * 255).astype(np.uint8)]).tobytes()); i += 1
wr.stdin.close(); wr.wait(); print('ok', out, i, 'quadros')

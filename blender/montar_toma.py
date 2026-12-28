"""Une los fotogramas clave de una toma en un clip continuo de 10 s (la escena es fija: solo se mueve la cámara).
Uso: python3 montar_toma.py CARPETA_FOTOGRAMAS LIBRO CAM  ->  assets/tomas/LIBRO_CAM.mp4"""
import cv2, numpy as np, subprocess, sys, os
D, L, C = sys.argv[1:4]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(R + '/assets/tomas', exist_ok=True)
K = [cv2.imread(f'{D}/{L}_{C}_{k:04d}.jpg') for k in range(0, 121, 12)]; H, W = K[0].shape[:2]; N = 300
dst = f'{R}/assets/tomas/{L}_{C}.mp4'; tmp = dst + '.part.mp4'
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264',
                      '-crf', '20', '-preset', 'medium', '-g', '30', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); ult = -1
for n in range(N):
    u = n / (N - 1) * (len(K) - 1); i = min(len(K) - 2, int(u)); a = u - i
    if i != ult:
        g = [cv2.cvtColor(k, cv2.COLOR_BGR2GRAY) for k in K[i:i + 2]]; f01 = dis.calc(g[0], g[1], None); f10 = dis.calc(g[1], g[0], None); ult = i
    A = cv2.remap(K[i], gx - a * f01[..., 0], gy - a * f01[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    B = cv2.remap(K[i + 1], gx - (1 - a) * f10[..., 0], gy - (1 - a) * f10[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    p.stdin.write(cv2.cvtColor(cv2.addWeighted(A, 1 - a, B, a, 0), cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close()
if p.wait() == 0: os.replace(tmp, dst); print('toma', dst, os.path.getsize(dst) // 1024, 'KB')

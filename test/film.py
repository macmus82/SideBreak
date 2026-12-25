"""Films real play, picture and sound: film.py <out.mp4> <clip>...
clip = s<stage>:<piece>:<seed>:<skip>:<seconds>[:w=<weapon>,<weapon>][:storm][:charge][:vey][:gore=0|1|2]   or  g<giant>:0:...  or  title:<seconds>  or  choose:<seconds>  or  story:<seconds>
(skip: seconds of play before the camera runs; storm: the giant is brought to its storm when the camera starts; charge: the Skyfire is ready)"""
import subprocess, sys, tempfile, wave
from bot import *
R = 48000; FPS = 8388608/2/70224
def care(g): [g.set('pl', max(2, g.get('pl', i, 'hp')), i, 'hp') for i in (0, 1)]
def film(c, path):
    q = c.split(':'); g = GB(rate=R, boot=0); b = None; story = q[0] == 'story'; pick = q[0] == 'choose'; sec = float(q[1] if q[0] in ('title', 'choose', 'story') else q[4])
    if q[0] == 'title': g.run(210)
    elif story or pick:
        g.run(330); g.tap('s'); g.run(24); g.tap('a'); g.run(60); g.tap('a'); g.run(130)
        if story: g.tap('a'); g.run(40)
    else:
        n, k = int(q[0][1:]), q[0][0]
        for _ in range(230): g.set('dbg_stage', n if k == 's' else 0); g.set('dbg_boss', n if k == 'g' else 0); g.set('dbg_seg', int(q[1])); g.run(1)
        while g.get('wy') != 128: g.run(5)
        k_ = next((int(o[5:]) for o in q[5:] if o.startswith('gore=')), 2); g.set('opt', (39, 7, 23)[k_]); g.set('gore', k_)
        for o in q[5:]:
            if o.startswith('w='): [(g.set('pl', int(w), i, 'wpn'), g.set('pl', 1, i, 'mk')) for i, w in enumerate(o[2:].split(','))]
        [g.set('pl', 8, i, f) for i in (0, 1) for f in ('hpmax', 'hp')]; g.set('hud_new', 1); g.run(int(q[2])*7+1); [(g.run(30), g.tap('e'), g.run(20)) for _ in range('vey' in q)]; b = Bot(g, 1)
        for _ in range(int(float(q[3])*60)): care(g); g.hold(b.think()); g.run(1)
        if 'charge' in q: g.set('charge', 239)
        if 'storm' in q: v = (g.get('bo_max') | g.get('bo_max', 1) << 8)*64//100; g.set('bo_hp', v & 255); g.set('bo_hp', v >> 8, 1)
    n = int(sec*FPS); buf = np.zeros((int(R*(sec+2)), 2), np.int16)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '160x144', '-r', f'{FPS}', '-i', '-', '-vf', 'scale=640:576:flags=neighbor', '-c:v', 'libx264', '-crf', os.environ.get('CRF', '28'), '-preset', 'slow', '-pix_fmt', 'yuv420p', path+'.v.mp4'], stdin=subprocess.PIPE)
    L.m_aud(g.m, buf.ctypes.data, len(buf))
    for f in range(n):
        if b: care(g); g.hold(b.think() if g.get('wy') == 128 else '')
        elif story: g.hold('a' if f % 330 > 326 else '')
        elif pick: g.hold('r' if f % 180 in range(80, 84) else 'l' if f % 180 in range(160, 164) else '')
        g.run(1); p.stdin.write(g.shot().tobytes())
    k = L.m_an(g.m); L.m_aud(g.m, None, 0); p.stdin.close(); p.wait(); x = buf[:k]; e = np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1])/2400)[:, None]
    w = wave.open(path+'.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*e*1.6).clip(-32768, 32767).astype(np.int16).tobytes()); w.close()
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', path+'.v.mp4', '-i', path+'.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', path+'.mp4']); return path+'.mp4', k, int(np.abs(x).max()) if k else 0
if __name__ == '__main__':
    from multiprocessing import Pool
    with tempfile.TemporaryDirectory() as T, Pool(int(os.environ.get('J', 6))) as p:
        L_ = p.starmap(film, [(c, f'{T}/c{i}') for i, c in enumerate(sys.argv[2:])], 1); print([(k, m) for _, k, m in L_]); open(T+'/l.txt', 'w').write(''.join(f"file '{q[0]}'\n" for q in L_))
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', T+'/l.txt', '-c', 'copy', '-map_metadata', '-1', '-movflags', '+faststart', sys.argv[1]])

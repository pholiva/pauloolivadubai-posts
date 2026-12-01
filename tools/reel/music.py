"""Trilha original (sem direitos de terceiros) para os reels do Paulo.
House/pop energético em Lá menor, 122 BPM, com subida antes do pouso no mapa e impacto no pouso.
Uso: python3 music.py out.wav TOTAL DROP [END_HIT]
"""
import sys
import numpy as np
from scipy import signal
import pyloudnorm as pyln

SR = 44100
BPM = 122.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
rng = np.random.default_rng(7)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def env_exp(n, tau):
    t = np.arange(n) / SR
    return np.exp(-t / tau)


def adsr(n, a=0.005, d=0.1, s=0.7, r=0.08):
    e = np.full(n, s, dtype=np.float64)
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = max(1, min(na, n)); e[:na] = np.linspace(0, 1, na)
    nd = max(1, min(nd, n - na)); e[na:na + nd] = np.linspace(1, s, nd)
    nr = max(1, min(nr, n)); e[-nr:] *= np.linspace(1, 0, nr)
    return e


def saw(freq, n, phase0=0.0):
    dt = freq / SR
    ph = (phase0 + np.cumsum(np.full(n, dt))) % 1.0
    y = 2 * ph - 1
    m1 = ph < dt
    x = ph[m1] / dt
    y[m1] -= x + x - x * x - 1
    m2 = ph > 1 - dt
    x = (ph[m2] - 1) / dt
    y[m2] -= x * x + x + x + 1
    return y


def lp(x, fc, order=2):
    b, a = signal.butter(order, min(fc, SR * 0.45) / (SR / 2), 'low')
    return signal.lfilter(b, a, x)


def hp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), 'high')
    return signal.lfilter(b, a, x)


def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), hi / (SR / 2)], 'band')
    return signal.lfilter(b, a, x)


def sweep_lp(x, f0, f1):
    """Low-pass com corte variando de f0 a f1 (em blocos)."""
    out = np.zeros_like(x)
    blk = 1024
    n = len(x)
    zi = None
    for i in range(0, n, blk):
        fc = f0 * (f1 / f0) ** (i / max(1, n - 1))
        b, a = signal.butter(2, min(fc, SR * 0.45) / (SR / 2), 'low')
        if zi is None:
            zi = signal.lfilter_zi(b, a) * 0
        out[i:i + blk], zi = signal.lfilter(b, a, x[i:i + blk], zi=zi)
    return out


# ---------- instrumentos ----------
def kick():
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    f = 46 + 120 * np.exp(-t * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 7.5)
    click = hp(rng.standard_normal(n), 2500) * np.exp(-t * 400) * 0.35
    return np.tanh((body + click) * 1.6) * 0.95


def clap():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k, off in enumerate([0, 0.011, 0.022]):
        i = int(off * SR)
        nb = n - i
        y[i:] += rng.standard_normal(nb) * np.exp(-np.arange(nb) / SR * (90 if k < 2 else 16))
    return bp(y, 900, 4200) * 0.55


def hat(open_=False):
    n = int((0.16 if open_ else 0.045) * SR)
    t = np.arange(n) / SR
    y = hp(rng.standard_normal(n), 7500, 3) * np.exp(-t * (16 if open_ else 90))
    return y * (0.22 if open_ else 0.16)


def supersaw(f, n, voices=5, spread=0.11):
    y = np.zeros(n)
    for v in range(voices):
        det = (v - (voices - 1) / 2) / ((voices - 1) / 2) * spread
        y += saw(f * 2 ** (det / 12), n, rng.random())
    return y / voices


def pluck(f, n):
    t = np.arange(n) / SR
    y = saw(f, n) * 0.6 + saw(f * 2.0, n) * 0.25
    y = lp(y, 2600) * np.exp(-t * 11)
    return y


def place(buf, x, at, gain=1.0):
    i = int(round(at * SR))
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[:j - i] * gain


CHORDS = [  # Am, F, C/G, G
    [57, 60, 64, 69], [53, 57, 60, 65], [55, 60, 64, 67], [55, 59, 62, 67]]
ROOTS = [33, 29, 31, 31]
ARP = [[69, 72, 76, 81], [65, 69, 72, 77], [67, 72, 76, 79], [67, 71, 74, 79]]


def render(total, drop, end_hit=None, out='music.wav'):
    n = int(total * SR) + SR
    L = {k: np.zeros(n) for k in ('kick', 'clap', 'hat', 'bass', 'chord', 'lead', 'fx')}
    K, C = kick(), clap()
    HC, HO = hat(False), hat(True)
    nbeats = int(total / BEAT) + 2
    for b in range(nbeats):
        t0 = b * BEAT
        pre = t0 < drop
        place(L['kick'], K, t0)
        if not pre and b % 2 == 1:
            place(L['clap'], C, t0)
        place(L['hat'], HO, t0 + BEAT / 2, 0.9 if not pre else 0.6)
        for s in (1, 3):
            place(L['hat'], HC, t0 + s * BEAT / 4, 0.7 if not pre else 0.0)
    # baixo: sub contínuo + notas no contratempo
    nbars = int(total / BAR) + 2
    for bar in range(nbars):
        ci = bar % 4
        t0 = bar * BAR
        r = midi(ROOTS[ci])
        nn = int(BAR * SR)
        sub = np.sin(2 * np.pi * r * np.arange(nn) / SR) * adsr(nn, 0.01, 0.2, 0.9, 0.05) * 0.5
        place(L['bass'], sub, t0)
        for k in range(4):
            m = int(BEAT / 2 * SR * 0.95)
            note = lp(saw(r * 2, m), 650) * adsr(m, 0.004, 0.12, 0.55, 0.03) * 0.42
            place(L['bass'], note, t0 + k * BEAT + BEAT / 2)
        # acordes
        cn = int(BAR * SR)
        ch = sum(supersaw(midi(p), cn) for p in CHORDS[ci]) / 3.2
        ch *= adsr(cn, 0.02, 0.3, 0.85, 0.12)
        place(L['chord'], ch, t0)
        # arpejo depois do pouso
        if t0 + BAR > drop:
            for s in range(16):
                ts = t0 + s * BEAT / 4
                if ts < drop:
                    continue
                f = midi(ARP[ci][s % 4] + (12 if s in (6, 14) else 0))
                place(L['lead'], pluck(f, int(0.22 * SR)), ts, 0.33)
    # filtros: acordes abafados antes do pouso, abertos depois
    d = int(drop * SR)
    pre = sweep_lp(L['chord'][:d], 500, 1800) if d > 0 else L['chord'][:0]
    L['chord'] = np.concatenate([pre, lp(L['chord'][d:], 5200)])
    # sidechain (bombeamento) no baixo, acordes e lead
    tb = (np.arange(n) / SR) % BEAT
    duck = 1 - 0.62 * np.exp(-tb / 0.09)
    for k in ('bass', 'chord', 'lead'):
        L[k] *= duck
    # subida (riser) antes do pouso e impacto no pouso
    rl = min(drop, 2 * BAR)
    rn = int(rl * SR)
    if rn > 0:
        noise = rng.standard_normal(rn)
        rise = np.zeros(rn)
        blk = 2048
        for i in range(0, rn, blk):
            pos = i / rn
            lo = 300 + 5000 * pos ** 2
            rise[i:i + blk] = bp(noise[i:i + blk], lo, min(lo * 2.2, 18000), 1)
        rise *= np.linspace(0, 1, rn) ** 2 * 0.5
        place(L['fx'], rise, drop - rl)
    for at in [drop] + ([end_hit] if end_hit else []):
        m = int(1.6 * SR)
        t = np.arange(m) / SR
        boom = np.sin(2 * np.pi * (38 + 60 * np.exp(-t * 18)) * t) * np.exp(-t * 3.2) * 0.9
        crash = hp(rng.standard_normal(m), 3500) * np.exp(-t * 2.6) * 0.18
        place(L['fx'], boom + crash, at)
    # silêncio musical curto antes do pouso (respiro)
    g = int((drop - BEAT / 2) * SR)
    if g > 0:
        for k in ('kick', 'bass', 'hat'):
            L[k][g:d] *= np.linspace(1, 0.0, d - g)
    # final: fecha o filtro nos últimos 1,5 s
    mix_gain = {'kick': 0.85, 'clap': 0.6, 'hat': 0.6, 'bass': 0.6, 'chord': 0.75, 'lead': 0.5, 'fx': 0.6}
    # estéreo: acordes e lead com atraso leve, hats levemente abertos
    def st(x, ms):
        k = int(ms / 1000 * SR)
        return np.stack([x, np.concatenate([np.zeros(k), x[:-k]]) if k else x], 1)
    mix = np.zeros((n, 2))
    for k, x in L.items():
        x = x * mix_gain[k]
        if k in ('chord',):
            mix += st(x, 11)
        elif k == 'lead':
            dly = np.concatenate([np.zeros(int(BEAT * 0.75 * SR)), x])[:n] * 0.35
            mix += st(x, 7) + np.stack([dly * 0.3, dly], 1)
        elif k == 'hat':
            mix += st(x, 4)
        else:
            mix += np.stack([x, x], 1)
    # reverb curto
    irn = int(1.1 * SR)
    ir = rng.standard_normal((irn, 2)) * np.exp(-np.arange(irn) / SR * 4.5)[:, None]
    ir = hp(ir.T, 400).T
    wet = np.stack([signal.fftconvolve(mix[:, c], ir[:, c])[:n] for c in range(2)], 1)
    mix = mix + wet * 0.045
    mix = hp(mix.T, 32).T
    # fade final
    tail = int(1.2 * SR)
    end = int(total * SR)
    mix = mix[:end]
    mix[-tail:] *= np.linspace(1, 0, tail)[:, None] ** 1.5
    mix[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]
    # master: loudness e saturação leve
    meter = pyln.Meter(SR)
    lufs = meter.integrated_loudness(mix)
    mix = mix * 10 ** ((-12.5 - lufs) / 20)
    mix = np.tanh(mix * 1.2) / 1.2
    lufs = meter.integrated_loudness(mix)
    mix = mix * 10 ** ((-14 - lufs) / 20)
    pk = np.max(np.abs(mix))
    if pk > 0.89:
        mix *= 0.89 / pk
    import wave
    data = (np.clip(mix, -1, 1) * 32767).astype('<i2')
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
    return meter.integrated_loudness(mix), float(np.max(np.abs(mix)))


if __name__ == '__main__':
    out = sys.argv[1]
    total = float(sys.argv[2]); drop = float(sys.argv[3])
    end_hit = float(sys.argv[4]) if len(sys.argv) > 4 else None
    print(render(total, drop, end_hit, out))

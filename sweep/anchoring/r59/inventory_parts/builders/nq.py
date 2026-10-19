# arithmetic only: approx size of t_synth per band q in joint_q_profile, for an input
# whose values are ~ i * d (i = 0..M), i.e. M spacings of mean d starting at 0.
import sys
from math import gcd, floor
def M_after_cap(S, cap=1500):
    if S > cap:
        step = max(1, S // cap)
        return -(-S // step)
    return S
def nq(M, qmax, d=1.0, t0=0.0):
    out = {}
    for q in range(1, qmax+1):
        n = 0
        for a in range(1, qmax+1):
            if gcd(a, q) != 1: continue
            thr = q / a
            # count of t_i = t0 + i*d > thr, i=0..M
            if t0 > thr: cnt = M + 1
            else:
                k = floor((thr - t0) / d)
                cnt = max(0, M - k)
            if cnt >= 2: n += cnt - 1
        out[q] = n
    return out
if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'cap':
        for s in sys.argv[2:]: print(s, M_after_cap(int(s)))
    else:
        M = int(sys.argv[2]); qmax = int(sys.argv[3]); d = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
        t0 = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
        o = nq(M, qmax, d, t0)
        v = [x for x in o.values() if x >= 50]
        print('M', M, 'qmax', qmax, 'min', min(o.values()), 'max', max(o.values()), 'q1', o[1], 'qmax_n', o[qmax], 'n_ge50_bands', len(v))

import sys; sys.dont_write_bytecode=True
R="/home/combust/fmexplorer/ARS_legacy_main"
for p in (R, R+"/cross_substrate"): sys.path.insert(0,p)
import numpy as np, warnings; warnings.filterwarnings("ignore")
import chialvo_calibrate as C
CH=C.CH
import traceback
orig=C.joint_q_profile
exc=[0]
def jq(*a,**k):
    try: return orig(*a,**k)
    except Exception as e:
        exc[0]+=1; print('EXC',type(e).__name__,e); raise
C.joint_q_profile=jq
for a,lab in ((CH.A_QUASI,'quasi'),(CH.A_CHAOS,'chaos')):
    ev=CH.chialvo_stationary_events(a,260_000)
    eb=ev[:2584]; nsub=max(8,int(eb.size//C.MIN_EVENTS_PER_SUB))
    tb,engb=C.chialvo_trajectory(eb,n_subwindows=nsub)
    tf,eng=C.chialvo_trajectory(ev)
    print(lab,'budget nsub',nsub,'underpowered',int((tb.primary=='underpowered').sum()),
          '| full nsub',len(tf),'underpowered',int((tf.primary=='underpowered').sum()),
          'finite rep',int(np.isfinite(eng['rep_int']).sum()),'finite rfspk',int(np.isfinite(eng['rf_spike_frac']).sum()),
          'mono',C._monotonicity(eng['rep_int']), np.round(eng['rep_int'],4).tolist())
ev,a_at=CH.chialvo_swept_a_events_tagged(CH.A_QUASI,CH.A_CHAOS+0.005,200_000)
t,eng=C.chialvo_trajectory(ev,tag_vals=a_at)
print('det underpowered',int((t.primary=='underpowered').sum()),len(t),'finite rep',int(np.isfinite(eng['rep_int']).sum()),'finite rfamp',int(np.isfinite(eng['rf_amp_ratio']).sum()))
print('exceptions',exc[0])

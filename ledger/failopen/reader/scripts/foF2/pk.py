import h5py, glob, numpy as np
for f in sorted(glob.glob("/home/combust/fmexplorer/allen_cache/session_*/session_*.nwb")):
    try:
        with h5py.File(f,"r") as h:
            pk=h["units/peak_channel_id"][:]; el=h["general/extracellular_ephys/electrodes/id"][:]
            print(f.split("/")[-1], len(pk), "missing:", int((~np.isin(pk, el)).sum()))
    except Exception as e: print(f, "ERR", e)

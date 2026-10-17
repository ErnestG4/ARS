import sys, types
sys.dont_write_bytecode = True
m = types.ModuleType("phase34e.run_berry_robnik"); m.fit_rho = lambda *a, **k: None
pk = types.ModuleType("phase34e"); pk.__path__ = []
sys.modules["phase34e"] = pk; sys.modules["phase34e.run_berry_robnik"] = m
R="/home/combust/fmexplorer/ARS_legacy_main"
for p in ("/home/combust/fmexplorer/riemann_explorer", R, R+"/cross_substrate"):
    sys.path.insert(0,p)

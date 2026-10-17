R = "READER"
def mk():
    CL = []
    def C(id, status, vs, deps, flags, note):
        CL.append(dict(id=id, trace_status=status, verdict_statistic=vs,
                       deps=[[k, r, n, R] for k, r, n in deps],
                       flags=[[f, e, R, x] for f, e, x in flags], note=note))
    return CL, C

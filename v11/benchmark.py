"""Same MSE network, expanding training folds and ACI rule as policy.evaluate."""
import numpy as np
from policy import fit,design,grid,quantile,allocate
from v10.data import CFG


def mse(days,verified,y,signals=None):
    x = design(verified,y,days)
    if signals is not None:
        x = np.column_stack((x,signals))
    pred = []
    for t in range(480,720,30):
        end = t-120
        predict = fit(x,y,end,'mse',CFG)
        pred.extend(calibrate(y,t,predict(x[end:t]),[predict(x[i:i+1])[0] for i in range(t,t+30)]))
    return np.array(pred).T


def calibrate(y,t,history,points):
    scores = np.maximum(0,y[t-120:t]-history).tolist()
    alpha = CFG['alpha']
    for j,point in enumerate(points,t):
        upper = point+quantile(scores,alpha)
        yield point,allocate(point,upper,grid(CFG),CFG)
        scores = scores[1:]+[max(0.,y[j]-point)]
        alpha = float(np.clip(alpha+CFG['gamma']*(CFG['alpha']-int(y[j]>upper)),.01,.5))


def aci(y,mean):
    return np.array([r for t in range(480,720,30)
        for r in calibrate(y,t,mean[t-120:t],mean[t:t+30])]).T

"""DSC 542 supplementary replication (Python, NOT native IBM SPSS output).
Requires: numpy, statsmodels. Place quarterly_data.csv alongside this script.
The historical project forecast origin is 2022Q4; the holdout is 2023Q1–2024Q4.
"""
from pathlib import Path
import csv
import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.seasonal import seasonal_decompose
BASE=Path(__file__).resolve().parent
sectors=['Residential','Commercial','Agricultural']
with open(BASE/'quarterly_data.csv',encoding='utf-8-sig',newline='') as f:
    data=list(csv.DictReader(f))
assert len(data)==44 and data[35]['Period']=='2022Q4' and data[-1]['Period']=='2024Q4'

def seasonal_naive(train,h=8):return [float(train[-4+(k%4)]) for k in range(h)]
def moving_average_4(train,h=8):
    history=list(train);out=[]
    for _ in range(h):
        val=sum(history[-4:])/4;history.append(val);out.append(val)
    return out

def decomp_additive(train,h=8):
    result=seasonal_decompose(train,model='additive',period=4,extrapolate_trend=0)
    season=np.asarray(result.seasonal[:4]);n=len(train)
    t=np.arange(1,n+1,dtype=float)
    slope,intercept=np.polyfit(t,np.asarray(train)-season[np.arange(n)%4],1)
    return [(intercept+slope*(n+1+k)+season[(n+k)%4]) for k in range(h)]

def hw(train,seasonal='add',damped=False,h=8):
    fit=ExponentialSmoothing(train,trend='add',seasonal=seasonal,seasonal_periods=4,damped_trend=damped,initialization_method='estimated').fit(optimized=True,method='L-BFGS-B',remove_bias=False)
    return np.asarray(fit.forecast(h)).tolist()

def scores(fc,actual):
    fc=np.asarray(fc);actual=np.asarray(actual);e=actual-fc
    return np.sqrt(np.mean(e*e)),np.mean(np.abs(e)),100*np.mean(np.abs(e/actual))

print('Model, Sector, n, RMSE, MAE, MAPE_percent')
for sector in sectors:
    series=np.array([float(x[sector]) for x in data]);train=series[:36];actual=series[36:]
    forecasts={
      'Naive':np.repeat(train[-1],8),
      'Seasonal Naive':seasonal_naive(train),
      'MA(4)':moving_average_4(train),
      'Holt-Winters additive':hw(train,'add'),
      'Holt-Winters multiplicative':hw(train,'mul'),
      'Holt-Winters damped additive':hw(train,'add',True),
      'Classical decomposition additive':decomp_additive(train)
    }
    for name,forecast in forecasts.items():
        rmse,mae,mape=scores(forecast,actual)
        print(f'{name}, {sector}, 8, {rmse:.4f}, {mae:.4f}, {mape:.4f}')

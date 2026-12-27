import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

def smape(y, pred):
    den=np.abs(y)+np.abs(pred)
    return 100*np.mean(np.divide(2*np.abs(y-pred),den,out=np.zeros_like(den,dtype=float),where=den!=0))

def main():
    p=argparse.ArgumentParser(description='Run initial leakage-conscious hourly load benchmarks.')
    p.add_argument('--input',required=True); p.add_argument('--timestamp',default='timestamp'); p.add_argument('--target',default='actual_load'); p.add_argument('--outdir',default='outputs'); a=p.parse_args()
    df=pd.read_csv(a.input); df[a.timestamp]=pd.to_datetime(df[a.timestamp],errors='coerce',utc=True); df[a.target]=pd.to_numeric(df[a.target],errors='coerce')
    df=df.dropna(subset=[a.timestamp,a.target]).sort_values(a.timestamp).set_index(a.timestamp)
    if len(df)<24*30: raise SystemExit('Insufficient history for a meaningful multi-horizon experiment; obtain a longer verified hourly series.')
    if not df.index.is_unique: raise SystemExit('Duplicate timestamps found; resolve them in a documented preprocessing step.')
    if not (df.index.to_series().diff().dropna()==pd.Timedelta(hours=1)).all(): raise SystemExit('Input must be a complete hourly series; audit missing intervals first.')
    y=df[a.target].astype(float); split=int(len(y)*.85); train=y.iloc[:split]; test=y.iloc[split:]
    X=pd.DataFrame(index=y.index)
    for lag in [1,2,24,48,168]: X[f'lag_{lag}']=y.shift(lag)
    X['hour']=y.index.hour; X['weekday']=y.index.dayofweek; X['month']=y.index.month
    data=X.join(y.rename('target')).dropna(); tr=data.loc[data.index<test.index.min()]; te=data.loc[data.index>=test.index.min()]
    rows=[]
    for name,model in [('RandomForest',RandomForestRegressor(n_estimators=300,min_samples_leaf=2,random_state=42,n_jobs=-1)),('HistGradientBoosting',HistGradientBoostingRegressor(random_state=42))]:
        model.fit(tr.drop(columns='target'),tr.target); pred=model.predict(te.drop(columns='target')); actual=te.target.to_numpy()
        rows += [{'model':name,'evaluation':'one-step rolling','metric':'MAE_MW','value':mean_absolute_error(actual,pred)},{'model':name,'evaluation':'one-step rolling','metric':'RMSE_MW','value':mean_squared_error(actual,pred)**.5},{'model':name,'evaluation':'one-step rolling','metric':'sMAPE_percent','value':smape(actual,pred)}]
    out=Path(a.outdir); out.mkdir(parents=True,exist_ok=True); pd.DataFrame(rows).to_csv(out/'benchmark_metrics.csv',index=False)
    print('Saved initial one-step rolling tree-model metrics. This script is a scaffold, not the complete ETS/SARIMA and fixed 1/24/168-hour evaluation. Extend and verify the protocol before reporting thesis results.')
if __name__=='__main__': main()

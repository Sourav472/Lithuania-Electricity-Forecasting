"""Common-origin, direct-horizon electricity-load model comparison.

Input CSV must contain timestamp,actual_load; timestamps must be hourly and
timezone-normalized. This script reports point forecasts at +1, +24 and +168h.
It deliberately fails on gaps/duplicates rather than silently fabricating values.
"""
import argparse
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

HORIZONS = (1, 24, 168)
LAGS = (1, 2, 24, 48, 168)

def metrics(actual, predicted):
    a, p = np.asarray(actual, float), np.asarray(predicted, float)
    den = np.abs(a) + np.abs(p)
    smape = np.mean(np.divide(200*np.abs(a-p), den, out=np.zeros_like(den), where=den != 0))
    return {"MAE_MW": mean_absolute_error(a,p),
            "RMSE_MW": mean_squared_error(a,p)**0.5,
            "sMAPE_percent": smape}

def origin_features(y, origin, target_time):
    x = {f"lag_{k}": float(y.iloc[origin-k]) for k in LAGS}
    t = target_time
    x.update({"target_hour":t.hour, "target_weekday":t.dayofweek,
              "target_month":t.month, "target_dayofyear":t.dayofyear})
    return x

def fit_predict_ml(y, origin, horizon, kind):
    # Direct-horizon supervised rows: features known at each historical origin.
    rows, target = [], []
    for o in range(max(LAGS), origin-horizon+1):
        ti = o + horizon
        rows.append(origin_features(y, o, y.index[ti]))
        target.append(float(y.iloc[ti]))
    X = pd.DataFrame(rows); Y = np.asarray(target)
    current = pd.DataFrame([origin_features(y, origin, y.index[origin+horizon])])
    if kind == "RandomForest":
        model = RandomForestRegressor(n_estimators=250, min_samples_leaf=2,
                                      max_features=0.9, random_state=42, n_jobs=-1)
    else:
        model = HistGradientBoostingRegressor(max_iter=150, learning_rate=0.06,
                                              l2_regularization=1.0, random_state=42)
    model.fit(X,Y)
    return float(model.predict(current)[0])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True)
    ap.add_argument("--timestamp",default="timestamp")
    ap.add_argument("--target",default="actual_load")
    ap.add_argument("--outdir",default="outputs")
    ap.add_argument("--origins",type=int,default=12,
                    help="number of equally spaced rolling origins per horizon")
    ap.add_argument("--min-train-hours",type=int,default=24*90)
    args=ap.parse_args()
    out=Path(args.outdir); out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(args.input)
    if args.timestamp not in df or args.target not in df:
        raise SystemExit(f"Required columns: {args.timestamp}, {args.target}")
    # Keep local-clock interpretation explicit; normalize source timezone before running.
    df[args.timestamp]=pd.to_datetime(df[args.timestamp],errors="coerce")
    df[args.target]=pd.to_numeric(df[args.target],errors="coerce")
    df=df.dropna(subset=[args.timestamp,args.target]).sort_values(args.timestamp)
    if df[args.timestamp].duplicated().any(): raise SystemExit("Duplicate timestamps: resolve and document them first.")
    y=df.set_index(args.timestamp)[args.target].astype(float)
    expected=pd.date_range(y.index.min(),y.index.max(),freq="h")
    if not y.index.equals(expected): raise SystemExit("Series is not complete hourly data. Resolve gaps/DST and document aggregation before modelling.")
    if len(y) < args.min_train_hours + max(HORIZONS) + 10:
        raise SystemExit(f"Not enough history: need at least {args.min_train_hours + max(HORIZONS) + 10} hourly records.")
    audit=pd.DataFrame([{"rows":len(y),"start":str(y.index.min()),"end":str(y.index.max()),
                         "min_MW":y.min(),"median_MW":y.median(),"mean_MW":y.mean(),
                         "max_MW":y.max(),"missing_hours":0,"duplicate_timestamps":0}])
    audit.to_csv(out/"dataset_audit.csv",index=False)
    records=[]
    # Shared forecast origins per horizon; models all see identical history and target timestamp.
    for h in HORIZONS:
        first=max(args.min_train_hours, max(LAGS)+1)
        last=len(y)-h-1
        origins=np.unique(np.linspace(first,last,args.origins,dtype=int))
        for o in origins:
            actual=float(y.iloc[o+h]); target_time=y.index[o+h]
            # Seasonal-naive: same hour one week earlier; valid only if available at origin.
            pred=float(y.iloc[o+h-168]) if o+h-168 >= 0 else float(y.iloc[o])
            records.append({"origin":str(y.index[o]),"target_time":str(target_time),"horizon_hours":h,
                            "model":"SeasonalNaive_168h","actual_MW":actual,"predicted_MW":pred})
            train=y.iloc[:o+1]
            # ETS daily seasonality; model fitting is repeated at each origin (expanding window).
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    ets=ExponentialSmoothing(train,trend="add",seasonal="add",
                         seasonal_periods=24,initialization_method="estimated").fit(optimized=True)
                    p=float(ets.forecast(h).iloc[-1])
                records.append({"origin":str(y.index[o]),"target_time":str(target_time),"horizon_hours":h,
                                "model":"ETS_daily","actual_MW":actual,"predicted_MW":p})
            except Exception as e:
                warnings.warn(f"ETS failed at {y.index[o]} (+{h}h): {e}")
            # Seasonal ARIMA; fixed transparent specification, not tuned on test observations.
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    sar=SARIMAX(train,order=(1,0,1),seasonal_order=(1,1,1,24),
                                enforce_stationarity=False,enforce_invertibility=False).fit(disp=False,maxiter=80)
                    p=float(sar.forecast(h).iloc[-1])
                records.append({"origin":str(y.index[o]),"target_time":str(target_time),"horizon_hours":h,
                                "model":"SARIMA_1_0_1x1_1_1_24","actual_MW":actual,"predicted_MW":p})
            except Exception as e:
                warnings.warn(f"SARIMA failed at {y.index[o]} (+{h}h): {e}")
            for kind in ("RandomForest","GradientBoosting"):
                try: p=fit_predict_ml(y,o,h,kind)
                except Exception as e:
                    warnings.warn(f"{kind} failed at {y.index[o]} (+{h}h): {e}"); continue
                records.append({"origin":str(y.index[o]),"target_time":str(target_time),"horizon_hours":h,
                                "model":kind,"actual_MW":actual,"predicted_MW":p})
    pred=pd.DataFrame(records)
    if pred.empty: raise SystemExit("No forecasts were produced.")
    pred.to_csv(out/"forecast_predictions.csv",index=False)
    summary=[]
    for (h,m),g in pred.groupby(["horizon_hours","model"]):
        z=metrics(g.actual_MW,g.predicted_MW); summary.append({"horizon_hours":h,"model":m,"n":len(g),**z})
    result=pd.DataFrame(summary).sort_values(["horizon_hours","RMSE_MW"])
    result.to_csv(out/"model_comparison.csv",index=False)
    # Publication-ready RMSE comparison chart.
    fig,ax=plt.subplots(figsize=(10,5))
    for m,g in result.groupby("model"):
        ax.plot(g.horizon_hours,g.RMSE_MW,marker="o",label=m)
    ax.set(xlabel="Forecast horizon (hours)",ylabel="RMSE (MW)",title="Out-of-sample RMSE by forecast horizon")
    ax.set_xticks(HORIZONS); ax.grid(alpha=.25); ax.legend(fontsize=8); fig.tight_layout()
    fig.savefig(out/"rmse_by_horizon.png",dpi=200); plt.close(fig)
    # Actual vs predicted scatter for each model/horizon.
    for (h,m),g in pred.groupby(["horizon_hours","model"]):
        fig,ax=plt.subplots(figsize=(5,5)); ax.scatter(g.actual_MW,g.predicted_MW,alpha=.7)
        lo=min(g.actual_MW.min(),g.predicted_MW.min()); hi=max(g.actual_MW.max(),g.predicted_MW.max())
        ax.plot([lo,hi],[lo,hi],linestyle="--")
        ax.set(xlabel="Actual load (MW)",ylabel="Predicted load (MW)",title=f"{m}: +{h}h")
        fig.tight_layout(); fig.savefig(out/f"scatter_{m}_{h}h.png",dpi=180); plt.close(fig)
    print(result.to_string(index=False))
    print(f"Saved audit, predictions, metrics and charts to {out.resolve()}")
    print("Interpret rankings cautiously: fixed specifications and limited origins are a baseline; document tuning and sensitivity checks before thesis submission.")

if __name__=="__main__": main()

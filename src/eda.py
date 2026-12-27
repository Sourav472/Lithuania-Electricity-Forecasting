import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

p = argparse.ArgumentParser(description='Audit a verified hourly load CSV and create EDA charts.')
p.add_argument('--input', required=True)
p.add_argument('--timestamp', default='timestamp')
p.add_argument('--target', default='actual_load')
p.add_argument('--outdir', default='outputs/figures')
a = p.parse_args()
df = pd.read_csv(a.input)
if a.timestamp not in df or a.target not in df:
    raise SystemExit(f"CSV must contain '{a.timestamp}' and '{a.target}' columns")
df[a.timestamp] = pd.to_datetime(df[a.timestamp], errors='coerce', utc=True)
df[a.target] = pd.to_numeric(df[a.target], errors='coerce')
df = df.dropna(subset=[a.timestamp, a.target]).sort_values(a.timestamp)
if df.empty:
    raise SystemExit('No valid observations after parsing timestamps and target values.')
out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
ts = df.set_index(a.timestamp)[a.target]
expected = pd.date_range(ts.index.min(), ts.index.max(), freq='h')
audit = pd.DataFrame({'metric':['valid_rows','first_timestamp_utc','last_timestamp_utc','duplicate_timestamps','missing_hour_slots','minimum','median','mean','maximum'], 'value':[len(ts),str(ts.index.min()),str(ts.index.max()),int(ts.index.duplicated().sum()),int(max(0,len(expected)-ts.index.nunique())),ts.min(),ts.median(),ts.mean(),ts.max()]})
audit.to_csv(out/'data_audit.csv',index=False)
for name, series, title, xlabel in [('load_over_time',ts,'National electricity load over time','Timestamp'),('hourly_profile',ts.groupby(ts.index.hour).mean(),'Mean load by hour of day','Hour'),('weekday_profile',ts.groupby(ts.index.dayofweek).mean(),'Mean load by weekday (Monday=0)','Weekday')]:
    fig,ax=plt.subplots(figsize=(10,4)); series.plot(ax=ax,kind='line' if name=='load_over_time' else 'bar',linewidth=.8)
    ax.set(title=title,xlabel=xlabel,ylabel='Load (source unit)'); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(out/f'{name}.png',dpi=180); plt.close(fig)
print(audit.to_string(index=False)); print(f'Outputs saved to {out.resolve()}')

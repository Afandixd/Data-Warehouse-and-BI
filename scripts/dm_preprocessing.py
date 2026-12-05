"""BAB 5.2: persiapan data AIS untuk prediksi status observasi berikutnya.
Jalankan dari root proyek: python scripts/dm_preprocessing.py
Input CSV mentah tetap tidak berubah. Transformasi yang harus di-fit (encoder,
scaler, bobot kelas) dilakukan pada data latih di BAB 5.3.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

FEATURES = ['LAT', 'LON', 'SOG', 'VesselType', 'dist_km', 'COG_sin',
            'COG_cos', 'COG_missing', 'Hour_sin', 'Hour_cos']
TARGET = 'Next_Activity_Status'
KEY = ['MMSI', 'BaseDateTime']

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, default=Path('data/raw/ais/processed_AIS_dataset.csv'))
    parser.add_argument('--output', type=Path, default=Path('reports/data_mining'))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    chunks, total = [], 0
    for chunk in pd.read_csv(args.input, chunksize=100_000, low_memory=False):
        total += len(chunk)
        chunks.append(chunk.loc[chunk['dest_cluster'].eq(2)].copy())
    d = pd.concat(chunks, ignore_index=True)
    del chunks
    summary = {'raw_rows': total, 'raw_columns': len(d.columns),
               'cluster2_rows': len(d), 'cluster2_vessels': int(d.MMSI.nunique()),
               'cluster2_start_utc': str(d.BaseDateTime.min()),
               'cluster2_end_utc': str(d.BaseDateTime.max()),
               'initial_categories': d.Speed_Category.value_counts().to_dict(),
               'missing_selected': d[KEY+['LAT','LON','SOG','COG','VesselType','dist_km','Speed_Category']].isna().sum().to_dict(),
               'duplicate_key_excess_before': int(d.duplicated(KEY).sum()),
               'sog_sentinel_102_3_initial': int(d.SOG.eq(102.3).sum()),
               'cog_sentinel_360_initial': int(d.COG.eq(360).sum())}
    # Hilangkan duplikat identik pada seluruh atribut sumber.
    n = len(d)
    d = d.drop_duplicates().copy()
    summary['exact_duplicates_removed'] = n-len(d)
    # Jika masih ada key identik dengan data berbeda, jangan pilih sembarang baris.
    d['BaseDateTime'] = pd.to_datetime(d.BaseDateTime, errors='coerce', utc=True)
    valid_key = d.MMSI.notna() & d.BaseDateTime.notna()
    summary['invalid_key_removed'] = int((~valid_key).sum())
    d = d.loc[valid_key].copy()
    conflict = d.duplicated(KEY, keep=False)
    summary['conflicting_key_rows_removed'] = int(conflict.sum())
    d = d.loc[~conflict].sort_values(KEY).copy()
    summary['rows_after_key_cleaning'] = len(d)
    # SOG 102.3 adalah sentinel, bukan kecepatan aktual. Tandai invalid tanpa
    # menghapus baris dulu supaya shift tidak melompati observasi SOG invalid.
    valid_sog = d.SOG.between(0,102.2)
    valid_cat = d.Speed_Category.isin(['Stopped','Slow','Moderate','Fast'])
    consistent = d.Speed_Category.eq('Stopped').eq(d.SOG.le(2))
    valid_status = valid_sog & valid_cat & consistent
    d['Current_Activity_Status'] = np.where(valid_status, d.SOG.gt(2).astype(int), np.nan)
    summary['invalid_sog_after_key_cleaning'] = int((~valid_sog).sum())
    summary['inconsistent_category_valid_sog'] = int((valid_sog & (~valid_cat | ~consistent)).sum())
    valid_features = (d.LAT.between(-90,90) & d.LON.between(-180,180)
                      & d.dist_km.ge(0) & np.isfinite(d.dist_km)
                      & d.VesselType.between(0,99) & valid_status)
    summary['invalid_current_features_or_status'] = int((~valid_features).sum())
    # COG tidak tersedia: sin/cos=0 disertai indikator missing.
    cog_valid = d.COG.between(0,360,inclusive='left')
    angle = np.deg2rad(d.COG.where(cog_valid,0))
    d['COG_sin'] = np.where(cog_valid,np.sin(angle),0.)
    d['COG_cos'] = np.where(cog_valid,np.cos(angle),0.)
    d['COG_missing'] = (~cog_valid).astype(int)
    summary['cog_unavailable_after_key_cleaning'] = int((~cog_valid).sum())
    hour = d.BaseDateTime.dt.hour + d.BaseDateTime.dt.minute/60 + d.BaseDateTime.dt.second/3600
    d['Hour_sin'] = np.sin(2*np.pi*hour/24)
    d['Hour_cos'] = np.cos(2*np.pi*hour/24)
    # Target: pengamatan berikutnya dalam Cluster 2, bukan status saat ini.
    g = d.groupby('MMSI',sort=False)
    d[TARGET] = g.Current_Activity_Status.shift(-1)
    d['Next_BaseDateTime'] = g.BaseDateTime.shift(-1)
    d['Gap_Minutes'] = (d.Next_BaseDateTime-d.BaseDateTime).dt.total_seconds()/60
    # Gunakan filter berurutan agar jumlah eksklusi tidak dihitung ganda.
    d = d.loc[valid_features].copy()
    summary['rows_after_current_validation'] = len(d)
    missing_next = d.Next_BaseDateTime.isna()
    summary['no_next_removed'] = int(missing_next.sum())
    d = d.loc[~missing_next].copy()
    bad_target = d[TARGET].isna()
    summary['invalid_next_status_removed'] = int(bad_target.sum())
    d = d.loc[~bad_target].copy()
    bad_gap = ~d.Gap_Minutes.between(0,15,inclusive='right')
    summary['gap_outside_0_15_minutes_removed'] = int(bad_gap.sum())
    d = d.loc[~bad_gap].copy()
    d[TARGET] = d[TARGET].astype(int)
    d['Current_Activity_Status'] = d.Current_Activity_Status.astype(int)
    d['VesselType'] = d.VesselType.astype(int)
    cols = KEY + FEATURES + ['Current_Activity_Status','Next_BaseDateTime','Gap_Minutes',TARGET]
    d = d[cols].reset_index(drop=True)
    assert not d.duplicated(KEY).any()
    assert not d[FEATURES+[TARGET]].isna().any().any()
    assert d.Gap_Minutes.gt(0).all() and d.Gap_Minutes.le(15).all()
    summary['model_rows'] = len(d)
    summary['model_vessels'] = int(d.MMSI.nunique())
    summary['gap_minutes_median'] = float(d.Gap_Minutes.median())
    summary['gap_minutes_max'] = float(d.Gap_Minutes.max())
    summary['feature_columns'] = FEATURES
    summary['target_column'] = TARGET
    summary['target_counts'] = {str(k):int(v) for k,v in d[TARGET].value_counts().items()}
    summary['status_changes'] = int(d.Current_Activity_Status.ne(d[TARGET]).sum())
    splitter = GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42)
    tr, te = next(splitter.split(d, d[TARGET], groups=d.MMSI))
    train, test = d.iloc[tr], d.iloc[te]
    assert not set(train.MMSI)&set(test.MMSI)
    for name, data in [('train',train),('test',test)]:
        counts = data[TARGET].value_counts()
        summary[name] = {'rows':len(data),'vessels':int(data.MMSI.nunique()),
                         'stopped':int(counts.get(0,0)), 'moving':int(counts.get(1,0))}
        data.to_csv(args.output/f'ais_{name}.csv',index=False)
    summary['overlapping_mmsi'] = 0
    d.to_csv(args.output/'ais_model_ready.csv',index=False)
    (args.output/'preprocessing_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))

if __name__ == '__main__':
    main()

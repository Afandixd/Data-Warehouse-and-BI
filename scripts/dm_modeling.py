"""BAB 5.3: run from project root: python scripts/dm_modeling.py"""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report, roc_curve, ConfusionMatrixDisplay)

FEATURES = ['LAT','LON','SOG','VesselType','dist_km','COG_sin','COG_cos','COG_missing','Hour_sin','Hour_cos']
NUMERIC = [x for x in FEATURES if x != 'VesselType']
TARGET = 'Next_Activity_Status'
CURRENT = 'Current_Activity_Status'
ML = ['Logistic Regression','Random Forest']

def make_model(name, jobs):
    pre = ColumnTransformer([('num',StandardScaler() if name==ML[0] else 'passthrough',NUMERIC),
        ('cat',OneHotEncoder(handle_unknown='ignore'),['VesselType'])],sparse_threshold=0.0)
    clf = LogisticRegression(max_iter=1000,class_weight='balanced',random_state=42) if name==ML[0] else RandomForestClassifier(n_estimators=100,max_depth=15,min_samples_split=5,min_samples_leaf=2,class_weight='balanced',random_state=42,n_jobs=jobs)
    return Pipeline([('preprocess',pre),('classifier',clf)])

def metrics(d,pred,score):
    y=d[TARGET].to_numpy(); current=d[CURRENT].to_numpy()
    change=y!=current; predicted_change=pred!=current
    return dict(accuracy=accuracy_score(y,pred),precision_macro=precision_score(y,pred,average='macro',zero_division=0),recall_macro=recall_score(y,pred,average='macro',zero_division=0),f1_macro=f1_score(y,pred,average='macro',zero_division=0),precision_moving=precision_score(y,pred,zero_division=0),recall_moving=recall_score(y,pred,zero_division=0),f1_moving=f1_score(y,pred,zero_division=0),recall_stopped=recall_score(y,pred,pos_label=0,zero_division=0),roc_auc=roc_auc_score(y,score),change_precision=precision_score(change,predicted_change,zero_division=0),change_recall=recall_score(change,predicted_change,zero_division=0),change_f1=f1_score(change,predicted_change,zero_division=0),actual_changes=int(change.sum()),predicted_changes=int(predicted_change.sum()),actual_moving_pct=float(y.mean()*100),predicted_moving_pct=float(pred.mean()*100),moving_error_pp=float((pred.mean()-y.mean())*100),confusion_matrix=confusion_matrix(y,pred,labels=[0,1]).tolist())

def baselines(fit,d):
    majority=np.full(len(d),int(fit[TARGET].mode().iloc[0])); persistence=d[CURRENT].to_numpy(dtype=int)
    return {'Majority Baseline':(majority,majority.astype(float)),'Persistence Baseline':(persistence,persistence.astype(float))}

def savefig(path):
    plt.tight_layout(); plt.savefig(path,dpi=250,bbox_inches='tight'); plt.close()

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',type=Path,default=Path('reports/data_mining')); p.add_argument('--output',type=Path,default=Path('reports/data_mining/modeling')); p.add_argument('--jobs',type=int,default=4); args=p.parse_args()
    out=args.output; out.mkdir(parents=True,exist_ok=True)
    train=pd.read_csv(args.input/'ais_train.csv'); test=pd.read_csv(args.input/'ais_test.csv')
    for d in [train,test]:
        assert not d[FEATURES+[TARGET,CURRENT,'MMSI']].isna().any().any()
        assert set(d[TARGET].unique())=={0,1}
        assert set(d[CURRENT].unique())<={0,1}
    assert not set(train.MMSI)&set(test.MMSI),'MMSI overlap!'
    print(f'Training: {len(train)} | Testing: {len(test)} | MMSI overlap: 0',flush=True)
    a,b=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(train,train[TARGET],groups=train.MMSI)); fit,val=train.iloc[a],train.iloc[b]
    assert not set(fit.MMSI)&set(val.MMSI)
    v={name:metrics(val,*pair) for name,pair in baselines(fit,val).items()}
    for name in ML:
        print('Validation fit:',name,flush=True)
        model=make_model(name,args.jobs); model.fit(fit[FEATURES],fit[TARGET]); v[name]=metrics(val,model.predict(val[FEATURES]),model.predict_proba(val[FEATURES])[:,1])
    best_ml=max(ML,key=lambda n:v[n]['f1_macro']); best_all=max(v,key=lambda n:v[n]['f1_macro'])
    print('Best ML (validation):',best_ml,'| Best overall:',best_all,flush=True)
    predictions=baselines(train,test); models={}
    for name in ML:
        print('Final training:',name,flush=True)
        model=make_model(name,args.jobs); model.fit(train[FEATURES],train[TARGET]); models[name]=model
        predictions[name]=(model.predict(test[FEATURES]),model.predict_proba(test[FEATURES])[:,1]); joblib.dump(model,out/(name.lower().replace(' ','_')+'.joblib'),compress=3)
    r={name:metrics(test,*pair) for name,pair in predictions.items()}
    for name,data in [('validation_metrics',v),('test_metrics',r)]:
        pd.DataFrame.from_dict(data,orient='index').drop(columns='confusion_matrix').rename_axis('model').to_csv(out/(name+'.csv'))
    summary={'train_rows':len(train),'test_rows':len(test),'validation_fit_rows':len(fit),'validation_rows':len(val),'validation_fit_vessels':int(fit.MMSI.nunique()),'validation_vessels':int(val.MMSI.nunique()),'selection_metric':'f1_macro','best_ml_validation':best_ml,'best_overall_validation':best_all,'validation':v,'test':r}
    (out/'modeling_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    y=test[TARGET].to_numpy(); export=test[['MMSI','BaseDateTime','Next_BaseDateTime','Gap_Minutes',CURRENT,TARGET]].copy()
    for name,(pred,score) in predictions.items():
        slug=name.lower().replace(' ','_'); export[slug+'_prediction']=pred; export[slug+'_score_moving']=score
        (out/(slug+'_classification_report.txt')).write_text(classification_report(y,pred,labels=[0,1],target_names=['Stopped','Moving'],digits=4,zero_division=0),encoding='utf-8')
        fig,ax=plt.subplots(figsize=(5,4)); ConfusionMatrixDisplay(confusion_matrix(y,pred,labels=[0,1]),display_labels=['Stopped','Moving']).plot(ax=ax,cmap='Blues',colorbar=False,values_format='d'); ax.set_title(name+' - Confusion Matrix'); savefig(out/(slug+'_confusion_matrix.png'))
    export.to_csv(out/'test_predictions.csv',index=False)
    plt.figure(figsize=(7,5))
    for name,(pred,score) in predictions.items():
        fpr,tpr,_=roc_curve(y,score); plt.plot(fpr,tpr,label=f'{name} (AUC={r[name]["roc_auc"]:.4f})')
    plt.plot([0,1],[0,1],'--',label='Chance'); plt.xlabel('False Positive Rate'); plt.ylabel('True Positive Rate'); plt.title('ROC Curve - Test Set'); plt.legend(fontsize=8); savefig(out/'roc_curve.png')
    imp=models[ML[1]].named_steps['classifier'].feature_importances_; importance=pd.Series(list(imp[:len(NUMERIC)])+[imp[len(NUMERIC):].sum()],index=NUMERIC+['VesselType']).sort_values(ascending=False)
    importance.rename('importance').rename_axis('feature').to_csv(out/'feature_importance.csv'); plt.figure(figsize=(7,5)); importance.sort_values().plot.barh(); plt.xlabel('Mean Decrease in Impurity'); plt.title('Random Forest - Feature Importance'); savefig(out/'feature_importance.png')
    df=pd.DataFrame.from_dict(r,orient='index'); df[['accuracy','f1_macro','change_f1']].plot.bar(figsize=(9,5),rot=15); plt.ylim(0,1.08); plt.ylabel('Score'); plt.title('Test Performance Comparison'); savefig(out/'model_comparison.png')
    print('\n=== HASIL EVALUASI TEST ==='); print(df[['accuracy','precision_macro','recall_macro','f1_macro','roc_auc','change_recall','change_f1']].round(4).to_string()); print('\nBest ML (validation):',best_ml); print('Best overall (validation):',best_all); print('Output:',out)

if __name__=='__main__': main()

"""Benign-only chronological OC-SVM vs autoencoder on exact Replication Parquets.
No attack records or test data used in training/threshold fitting.
"""
import argparse, hashlib, json, pathlib, time
import duckdb, numpy as np, pandas as pd, sklearn
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler, FunctionTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.svm import OneClassSVM
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import confusion_matrix, roc_auc_score, average_precision_score, precision_score, recall_score, f1_score, accuracy_score
from threadpoolctl import threadpool_limits

ROOT=pathlib.Path(__file__).resolve().parent.parent
NUM=['resp_pkts','orig_ip_bytes','missed_bytes','duration','orig_pkts','resp_ip_bytes','dest_port_zeek','orig_bytes','resp_bytes']
CAT=['proto','service','conn_state']
LABEL='label_tactic'
DATASETS={
 'UWF-ZeekData22': ('uwf_urls_2022_primary.txt',18562468,'2022-01-12','2022-01-14'),
 'UWF-ZeekDataFall22': ('uwf_urls_2022_fall.txt',700340,'2022-01-04','2022-01-06')}
def log_features(x): return np.log1p(np.maximum(x,0))
def sha256(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def run(dataset, directory, output, retain_multilabel=False):
 manifest,expected,cut1,cut2=DATASETS[dataset]
 urls=(ROOT/manifest).read_text().splitlines()
 paths=[pathlib.Path(directory)/u.rsplit('/',1)[1] for u in urls]
 for p in paths:
  if not p.is_file(): raise FileNotFoundError(p)
 con=duckdb.connect()
 con.execute("SET memory_limit='3GB'; SET threads=4; SET preserve_insertion_order=false; SET TimeZone='UTC'")
 # Exact manifest paths, not an unrestricted wildcard.
 file_list="["+",".join("'"+str(p.resolve()).replace("'","''")+"'" for p in paths)+"]"
 con.execute(f"CREATE VIEW raw AS SELECT * FROM read_parquet({file_list}, filename=true, file_row_number=true)")
 inventory=con.sql("SELECT filename, count(*) n FROM raw GROUP BY filename ORDER BY filename").fetchall()
 raw_rows=sum(n for _,n in inventory)
 assert raw_rows==expected,(raw_rows,expected)
 print(dataset, 'verified raw rows',raw_rows,flush=True)
 rawcounts=dict(con.sql("SELECT label_tactic, count(*) FROM raw GROUP BY ALL").fetchall())
 # One row per UID. Drop conflicting timestamp/label UIDs instead of potentially leaking.
 # Stable representative = first physical row in lexicographic file order.
 con.execute("""CREATE TABLE uid_groups AS SELECT uid, min(ts) ts, max(ts) max_ts,
      min(label_tactic) label, max(label_tactic) max_label, count(*) n,
      min(struct_pack(f:=filename,r:=file_row_number)) first_row
      FROM raw WHERE uid IS NOT NULL AND ts IS NOT NULL AND label_tactic IS NOT NULL GROUP BY uid""")
 audit=con.sql("""SELECT count(*),sum(n),count_if(ts!=max_ts),count_if(label!=max_label),
     count_if(ts!=max_ts OR label!=max_label) FROM uid_groups""").fetchall()[0]
 conflict_audit = con.sql("""SELECT list(DISTINCT r.label_tactic ORDER BY r.label_tactic) labels, count(DISTINCT r.uid) n
 FROM raw r JOIN uid_groups g ON r.uid=g.uid WHERE g.ts=g.max_ts AND g.label<>g.max_label
 GROUP BY r.uid""").fetchall()
 from collections import Counter
 combinations=Counter(tuple(labels) for labels,n in conflict_audit)
 class_uid_counts=dict(con.sql("SELECT label_tactic,count(DISTINCT uid) FROM raw WHERE uid IS NOT NULL AND ts IS NOT NULL AND label_tactic IS NOT NULL GROUP BY ALL").fetchall())
 pre_train_attacks=int(con.sql(f"SELECT count(DISTINCT uid) FROM raw WHERE ts < epoch(TIMESTAMP '{cut1}') AND label_tactic<>'none'").fetchall()[0][0])
 if retain_multilabel:
  assert all('none' not in labels for labels in combinations), combinations
  con.execute("CREATE VIEW clean AS SELECT uid,ts,CASE WHEN label=max_label THEN label ELSE 'Multi-label attack' END label,first_row FROM uid_groups WHERE ts=max_ts")
 else:
  con.execute("CREATE VIEW clean AS SELECT uid,ts,label,first_row FROM uid_groups WHERE ts=max_ts AND label=max_label")
 clean_count=con.sql("SELECT count(*) FROM clean").fetchall()[0][0]
 clean_counts=dict(con.sql("SELECT label,count(*) FROM clean GROUP BY label").fetchall())
 con.execute(f"""CREATE VIEW eligible AS SELECT *, CASE
    WHEN ts < epoch(TIMESTAMP '{cut1}') AND label='none' THEN 'train'
    WHEN ts >= epoch(TIMESTAMP '{cut1}') AND ts < epoch(TIMESTAMP '{cut2}') AND label='none' THEN 'validation'
    WHEN ts >= epoch(TIMESTAMP '{cut2}') THEN 'test' ELSE NULL END AS split FROM clean""")
 eligible=con.sql("SELECT split,label,count(*) FROM eligible WHERE split IS NOT NULL GROUP BY ALL ORDER BY 1,2").fetchall()
 # Deterministic hash ranks (not test performance), cap by split/tactic.
 con.execute("""CREATE TABLE picked AS SELECT * EXCLUDE (rn) FROM (
  SELECT *, row_number() OVER(PARTITION BY split,label ORDER BY md5(uid || ':42'),uid) rn
  FROM eligible WHERE split IS NOT NULL) WHERE rn <= CASE
   WHEN split='train' THEN 10000 WHEN split='validation' THEN 5000
   WHEN label='none' THEN 10000 WHEN label='Reconnaissance' THEN 10000 WHEN label='Multi-label attack' THEN 100000 ELSE 2500 END""")
 features=', '.join('r.'+c for c in NUM+CAT)
 df=con.sql(f"""SELECT p.uid,p.ts,p.label AS {LABEL},p.split,{features} FROM picked p
 JOIN raw r ON r.filename=p.first_row.f AND r.file_row_number=p.first_row.r
 ORDER BY p.split,p.ts,p.uid""").df()
 assert len(df)==con.sql("SELECT count(*) FROM picked").fetchall()[0][0]==df.uid.nunique()
 df['date']=pd.to_datetime(df.ts,unit='s',utc=True)
 df['attack']=df[LABEL].ne('none').astype(int)
 train=df[df.split=='train'];val=df[df.split=='validation'];test=df[df.split=='test']
 assert train.attack.sum()==val.attack.sum()==0 and test.attack.nunique()==2
 assert train.date.max()<val.date.min() and val.date.max()<test.date.min()
 assert set(train.uid).isdisjoint(val.uid) and set(train.uid).isdisjoint(test.uid) and set(val.uid).isdisjoint(test.uid)
 print(dataset,'sample counts',df.groupby(['split',LABEL]).size().to_dict(),flush=True)
 prep=ColumnTransformer([
  ('numeric',make_pipeline(SimpleImputer(strategy='median'),FunctionTransformer(log_features),StandardScaler()),NUM),
  ('categorical',make_pipeline(SimpleImputer(strategy='constant',fill_value='missing'),OneHotEncoder(handle_unknown='infrequent_if_exist',min_frequency=20,sparse_output=False)),CAT)])
 # Handle parquet NULL strings explicitly for sklearn.
 for c in CAT: df[c]=df[c].astype(object).where(df[c].notna(),np.nan)
 train=df[df.split=='train'];val=df[df.split=='validation'];test=df[df.split=='test']
 t=time.perf_counter();X=prep.fit_transform(train);V=prep.transform(val);T=prep.transform(test);prep_seconds=time.perf_counter()-t
 result={'dataset':dataset,'source_manifest':'https://github.com/kaitlinalbey/analyzing-data-preprocessing-techniques/blob/Replication/data/uwf_urls_2022.txt',
   'manifest_commit':'994fc28216b683969a72af9a195dec32c00a93b9',
   'files':[{'url':u,'name':p.name,'bytes':p.stat().st_size,'sha256':sha256(p),'rows':dict(inventory)[str(p.resolve())]} for u,p in zip(urls,paths)],
   'raw_rows':raw_rows,'raw_label_counts':rawcounts,
   'uid_audit':{'unique_nonnull_uid':audit[0],'rows_with_valid_uid_ts_label':int(audit[1]),'conflicting_timestamp_uids':audit[2],'conflicting_label_uids':audit[3],'excluded_conflicting_uids':audit[4],'clean_unique_uids':clean_count},
   'clean_label_counts':clean_counts,'eligible_counts':[{'split':s,'label':l,'n':n} for s,l,n in eligible],
   'sample_counts':{s:part[LABEL].value_counts().to_dict() for s,part in [('train',train),('validation',val),('test',test)]},
   'dates':{k:[str(v.date.min()),str(v.date.max())] for k,v in [('train',train),('validation',val),('test_benign',test[test.attack==0]),('test_attack',test[test.attack==1])]},
   'cutoffs_utc':[cut1,cut2],'feature_count':X.shape[1],'preprocess_seconds':prep_seconds,'sklearn':sklearn.__version__,'duckdb':duckdb.__version__,'seed':42,'models':{},'diagnostic_only':True,'retain_multilabel':retain_multilabel,'class_raw_distinct_uid_counts':class_uid_counts,'conflict_label_combinations':[{'labels':list(k),'uid_count':v} for k,v in combinations.items()],'attacks_before_train_cutoff_distinct_uids':pre_train_attacks}
 score_frames=[]
 with threadpool_limits(limits=2):
  models=[('OC-SVM',OneClassSVM(kernel='rbf',gamma='scale',nu=.05)),('Autoencoder',MLPRegressor(hidden_layer_sizes=(32,8,32),activation='relu',solver='adam',max_iter=100,batch_size=256,random_state=42,early_stopping=False))]
  for name,model in models:
   t=time.perf_counter()
   if name=='OC-SVM':model.fit(X);score=lambda a:-model.decision_function(a)
   else:model.fit(X,X);score=lambda a:np.mean((model.predict(a)-a)**2,axis=1)
   fit=time.perf_counter()-t
   vs=score(V);threshold=float(np.quantile(vs,.95));t=time.perf_counter();s=score(T);elapsed=time.perf_counter()-t
   y=test.attack.to_numpy();p=(s>threshold).astype(int)
   tn,fp,fn,tp=confusion_matrix(y,p,labels=[0,1]).ravel()
   result['models'][name]={'threshold':threshold,'validation_fpr':float((vs>threshold).mean()),'accuracy':accuracy_score(y,p),'precision':precision_score(y,p,zero_division=0),'recall':recall_score(y,p),'f1':f1_score(y,p),'auroc':roc_auc_score(y,s),'average_precision':average_precision_score(y,s),'fpr':float(fp/(fp+tn)),'tn':int(tn),'fp':int(fp),'fn':int(fn),'tp':int(tp),'recall_by_tactic':{k:{'support':int((test[LABEL]==k).sum()),'recall':float(p[test[LABEL].to_numpy()==k].mean())} for k in sorted(test[LABEL].unique()) if k!='none'},'fit_seconds':fit,'score_seconds':elapsed}
   qs=[0,.25,.5,.75,.9,.95,.99,1]
   b=s[y==0];a=s[y==1]
   d={'quantile_levels':qs,'validation_benign_quantiles':np.quantile(vs,qs).tolist(),'test_benign_quantiles':np.quantile(b,qs).tolist(),'test_attack_quantiles':np.quantile(a,qs).tolist(),'test_benign_threshold_diagnostics':[]}
   for rate in [.01,.025,.05,.1,.2,.25,.5]:
    th=float(np.quantile(b,1-rate))
    d['test_benign_threshold_diagnostics'].append({'target_fpr':rate,'threshold':th,'actual_test_benign_fpr':float((b>th).mean()),'attack_recall':float((a>th).mean())})
   result['models'][name]['score_diagnostics']=d
   score_frames.extend([pd.DataFrame({'model':name,'split':'validation','label':'none','score':vs}),pd.DataFrame({'model':name,'split':'test','label':test[LABEL].to_numpy(),'score':s})])
   print(name,result['models'][name],flush=True)
 pd.concat(score_frames,ignore_index=True).to_csv(pathlib.Path(output).with_suffix('.scores.csv'),index=False)
 pathlib.Path(output).write_text(json.dumps(result,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x)))
 print('Saved',output,flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--dataset',choices=DATASETS,required=True);parser.add_argument('--data-dir',required=True);parser.add_argument('--output',required=True);parser.add_argument('--retain-multilabel',action='store_true');args=parser.parse_args();run(args.dataset,args.data_dir,args.output,args.retain_multilabel)

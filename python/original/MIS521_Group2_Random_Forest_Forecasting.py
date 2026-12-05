# %% [markdown]
# # 1 Project Objective
# Forecast next-quarter Saudi real estate transaction counts by region. Random Forest is the sole machine-learning model; Seasonal Naive is a transparent benchmark. The origin is 2026 Q1 and the target is 2026 Q2. This target is beyond the observed file but already past relative to November 2026.
# %%
from pathlib import Path
import os
ROOT=Path(os.environ.get('MIS521_ML_ROOT',Path.cwd())).resolve()
if ROOT.name in ['Jupyter_Notebook','Python_Scripts']:ROOT=ROOT.parent
OUT=ROOT/'Forecast_Results';FIG=ROOT/'Figures'
OUT.mkdir(exist_ok=True);FIG.mkdir(exist_ok=True)
print('Target: Next_Quarter_Transaction_Count; one-quarter horizon.')

# %% [markdown]
# ## 2 Business Decision
# The model supports regional monitoring priorities and analyst workload planning. It does not predict villa prices or investment returns. Volume forecasts and external price/financing indicators answer different questions.
# %%
focus=['Riyadh','Makkah','Eastern Province']
print('Illustrative regional decisions:',', '.join(focus))

# %% [markdown]
# ## 3 Source Attribution
# The project team identifies the Ministry of Justice as the original source, including Q2 2025. Python ingests the supplied snapshot; it does not claim an automated Ministry download. The original Power BI dashboard remains unchanged.
# %%
import json,hashlib
mapping=json.loads((ROOT/'Modeling_Data/source_mapping.json').read_text())
source=ROOT/'Modeling_Data/Transactions_Source.csv.gz'
print('Compressed source SHA256:',hashlib.sha256(source.read_bytes()).hexdigest())

# %% [markdown]
# ## 4 Import Libraries
# pandas and NumPy prepare and validate records. Scikit-learn supplies Random Forest, training-only category encoding and error measures. Matplotlib creates eleven analytical figures. Fixed seeds and one execution thread make results repeatable.
# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.inspection import permutation_importance
from IPython.display import display
from IPython import get_ipython
if get_ipython() is not None:get_ipython().run_line_magic('matplotlib','inline')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
print('scikit-learn',sklearn.__version__)

# %% [markdown]
# ## 5 Load Dataset
# Read only required source fields as strings, preserving transaction-reference identity. All derived names and displayed results use English.
# %%
raw=pd.read_csv(source,usecols=list(mapping['columns']),dtype='string')
d=raw.rename(columns=mapping['columns']).copy()
print('Loaded rows:',f'{len(d):,}')

# %% [markdown]
# ## 6 Dataset Structure
# Inspect source fields before calculating indicators. Coverage counts describe the supplied snapshot, not a certified census of all Saudi transactions.
# %%
display(pd.DataFrame({'Field':d.columns,'Original_Type':[str(t) for t in d.dtypes]}))

# %% [markdown]
# ## 7 Types and Missing Values
# Convert dates and numeric measures explicitly. Invalid conversions are checked rather than silently removed.
# %%
d['Date']=pd.to_datetime(d.Date,errors='coerce')
for c in ['PriceSAR','AreaSqm','Source_Outlier']:d[c]=pd.to_numeric(d[c],errors='coerce')
missing=d.isna().sum();display(missing.rename('Missing').to_frame())
assert d[['Reference','Date','PriceSAR','AreaSqm']].notna().all().all()

# %% [markdown]
# ## 8 Duplicates and Outliers
# Verify unique references and retain source outlier flags. A nonpositive area is excluded only from price-per-square-metre metrics; the record remains in transaction counts and recorded value.
# %%
assert d.Reference.is_unique and d.Reference.notna().all()
assert np.isfinite(d.PriceSAR).all() and d.PriceSAR.ge(0).all()
d['PricePerSqm']=d.PriceSAR/d.AreaSqm.where(d.AreaSqm>0)
quality={'Duplicate_References':int(d.Reference.duplicated().sum()),'Nonpositive_Area':int(d.AreaSqm.le(0).sum()),'Source_Outlier_Flags':int(d.Source_Outlier.eq(1).sum())}
display(pd.DataFrame([quality]).T)

# %% [markdown]
# ## 9 Regional Standardisation
# Trim source labels and apply explicit mappings. Unknown categories fail validation. No records are generated or relabelled to change dates.
# %%
d['Region']=d.Region_Raw.str.strip().map(mapping['regions'])
d['Classification']=d.Class_Raw.str.strip().map(mapping['classes'])
assert d[['Region','Classification']].notna().all().all()
d['Period']=d.Date.dt.to_period('Q')
print('Source region labels:',d.Region_Raw.nunique(),'Canonical regions:',d.Region.nunique())

# %% [markdown]
# ## 10 Data Readiness
# Twenty-five quarters per region support an exploratory pooled panel. The many transaction rows do not create additional independent temporal origins. No missing quarter is imputed as zero.
# %%
periods=pd.period_range(d.Period.min(),d.Period.max(),freq='Q')
assert set(periods)==set(d.Period.unique())
readiness={'Records':len(d),'First_Date':str(d.Date.min().date()),'Last_Date':str(d.Date.max().date()),'Quarters':len(periods),'Missing_Quarters':0,'Regions':d.Region.nunique(),'Decision':'Conditionally Suitable','Reason':'Short temporal history and uneven regional forecast stability limit operational use.'}
display(pd.DataFrame([readiness]).T)

# %% [markdown]
# ## 11 National Quarterly Activity
# Figure 1 describes observed counts. Prices, official indices and monetary policy are not interchangeable with transaction counts.
# %%
panel=d.groupby(['Region','Period']).Reference.nunique().rename('Transaction_Count').reset_index().sort_values(['Region','Period'])
assert len(panel)==13*25
national=panel.groupby('Period').Transaction_Count.sum()
fig,ax=plt.subplots(figsize=(10,3.5));ax.plot(national.index.astype(str),national,'o-',color='#8127EB');ax.set(ylabel='Transactions',title='Observed national quarterly transaction counts');ax.tick_params(axis='x',rotation=65);fig.tight_layout();fig.savefig(FIG/'01_Quarterly_Activity.png',dpi=180);plt.show()

# %% [markdown]
# ## 12 Regional Activity
# Figure 2 uses a logarithmic colour scale so both small and large regions remain visible. It is descriptive and does not imply common regional dynamics.
# %%
heat=panel.pivot(index='Region',columns='Period',values='Transaction_Count')
fig,ax=plt.subplots(figsize=(10,4.5));im=ax.imshow(np.log1p(heat),aspect='auto',cmap='Purples');ax.set_yticks(range(13),heat.index);ax.set_xticks(range(25),heat.columns.astype(str),rotation=90);fig.colorbar(im,ax=ax,label='log(1 + transactions)');ax.set_title('Regional quarterly activity');fig.tight_layout();fig.savefig(FIG/'02_Regional_Activity.png',dpi=180);plt.show()

# %% [markdown]
# ## 13 Historical Feature Engineering
# Index each row by its target quarter. Lags 1, 2 and 4 and the rolling mean use earlier quarters only. Year and quarter are known calendar features. A pooled model shares information across regions while retaining region indicators.
# %%
def features(frame):
 x=frame.sort_values(['Region','Period']).copy();g=x.groupby('Region').Transaction_Count
 for lag in [1,2,4]:x[f'Lag_{lag}']=g.shift(lag)
 x['Rolling_Mean_4']=g.transform(lambda s:s.shift(1).rolling(4).mean())
 x['Year']=x.Period.dt.year;x['Quarter']=x.Period.dt.quarter;x['Information_Cutoff']=x.Period-1
 x['Next_Quarter_Transaction_Count']=x.Transaction_Count
 return x
numeric=['Year','Lag_1','Lag_2','Lag_4','Rolling_Mean_4'];categorical=['Region','Quarter'];predictors=categorical+numeric;target='Next_Quarter_Transaction_Count'
modeling=features(panel).dropna(subset=numeric).copy();assert len(modeling)==273
assert (modeling.Information_Cutoff<modeling.Period).all()
display(modeling[['Region','Period','Information_Cutoff']+numeric].head())

# %% [markdown]
# ## 14 Correlation Heatmap
# Figure 3 uses only development observations through 2024. Correlation includes differences in regional scale, does not prove causation and can make interchangeable lag features appear strongly associated.
# %%
corr=modeling[modeling.Period<pd.Period('2025Q1')][numeric+[target]].corr()
fig,ax=plt.subplots(figsize=(7,5));im=ax.imshow(corr,vmin=-1,vmax=1,cmap='coolwarm');ax.set_xticks(range(len(corr)),corr.columns,rotation=70,ha='right');ax.set_yticks(range(len(corr)),corr.index)
for i in range(len(corr)):
 for j in range(len(corr)):ax.text(j,i,f'{corr.iloc[i,j]:.2f}',ha='center',va='center',fontsize=8)
fig.colorbar(im,ax=ax,label='Pearson correlation');ax.set_title('Development-data correlation');fig.tight_layout();fig.savefig(FIG/'03_Correlation_Heatmap.png',dpi=180);plt.show()

# %% [markdown]
# ## 15 Chronological Train and Test Split
# The outer split has 208 development rows (76.19%) through 2024 and 65 holdout rows (23.81%) for 2025 Q1–2026 Q1. Within development, initial training uses 156 rows through 2023 and validation uses 52 rows in four expanding 2024 origins. These historical holdout outcomes were reviewed in the earlier experiment, so this scoped rerun is retrospective, not a newly untouched confirmatory test.
# %%
val_periods=pd.period_range('2024Q1','2024Q4',freq='Q');test_periods=pd.period_range('2025Q1','2026Q1',freq='Q')
dev=modeling[modeling.Period<test_periods[0]];test=modeling[modeling.Period.isin(test_periods)]
splits=pd.DataFrame([['Development',len(dev),100*len(dev)/len(modeling),'2021Q1–2024Q4'],['Holdout',len(test),100*len(test)/len(modeling),'2025Q1–2026Q1']],columns=['Split','Rows','Percent','Targets']);display(splits)
fig,ax=plt.subplots(figsize=(8,2.7));ax.barh(['Initial training','Internal validation','Holdout'],[156,52,65],color=['#8127EB','#19ADC2','#F58B1F']);ax.set(xlabel='Region-quarter rows',title='Chronological development and evaluation');fig.tight_layout();fig.savefig(FIG/'04_Chronological_Split.png',dpi=180);plt.show()

# %% [markdown]
# ## 16 Seasonal Naive Benchmark
# The benchmark predicts the count in the same quarter one year earlier. MAE and RMSE use transactions; WAPE is an aggregate error percentage. R-squared is not classification accuracy. We do not label 100 minus WAPE as validation accuracy.
# %%
def metrics(y,p):
 y=np.asarray(y,float);p=np.asarray(p,float)
 return {'MAE':float(mean_absolute_error(y,p)),'RMSE':float(np.sqrt(mean_squared_error(y,p))),'WAPE_Percent':float(100*np.abs(y-p).sum()/np.abs(y).sum()),'R2':float(r2_score(y,p))}
print('Seasonal Naive forecast = Lag_4')

# %% [markdown]
# ## 17 Random Forest Rationale
# Random Forest averages decision trees to model nonlinear relationships and interactions in tabular data. It is a moderate-complexity machine-learning extension, suitable for transparent comparison with a seasonal baseline. The family is specified by project scope rather than claimed as universally best. It can overfit a short panel and does not extrapolate structural changes reliably.
# %%
def build(params):
 transform=ColumnTransformer([('category',OneHotEncoder(handle_unknown='ignore',sparse_output=False),categorical),('numeric','passthrough',numeric)])
 return make_pipeline(transform,RandomForestRegressor(n_estimators=200,random_state=521,n_jobs=1,**params))
def predict(model,train,future):
 model.fit(train[predictors],train[target]);return np.maximum(0,model.predict(future[predictors]))
print('RandomForestRegressor: 200 trees, fixed seed 521.')

# %% [markdown]
# ## 18 Hyperparameter Tuning
# Compare six tree-depth and leaf-size settings on 2024 walk-forward validation only. No holdout target enters parameter fitting or tuning. Earlier test counts may later enter lag features only once observed at the corresponding forecast origin.
# %%
grid=[{'max_depth':depth,'min_samples_leaf':leaf} for depth in [3,5,None] for leaf in [2,5]]
def walk(params):
 rows=[]
 for q in val_periods:
  tr=modeling[modeling.Period<q];future=modeling[modeling.Period==q];pred=predict(build(params),tr,future)
  for (_,r),v in zip(future.iterrows(),pred):rows.append({'Region':r.Region,'Period':str(q),'Actual':float(r[target]),'Predicted':float(v),'Train_Last_Target':str(tr.Period.max())})
 return pd.DataFrame(rows)
candidates=[]
for params in grid:
 pred=walk(params);candidates.append((metrics(pred.Actual,pred.Predicted)['WAPE_Percent'],params,pred))
_,best,val_rf=min(candidates,key=lambda x:x[0])
tuning=pd.DataFrame([{'Parameters':json.dumps(p), 'Validation_WAPE_Percent':s} for s,p,_ in candidates]);display(tuning);print('Selected parameters:',best)

# %% [markdown]
# ## 19 Walk Forward Validation
# Both models use the same 52 regional observations in 2024. The percentage reported is WAPE error, accompanied by MAE, RMSE and R-squared.
# %%
val_base=modeling[modeling.Period.isin(val_periods)][['Region','Period',target,'Lag_4']].copy();val_base.columns=['Region','Period','Actual','Predicted'];val_base['Period']=val_base.Period.astype(str)
validation=pd.DataFrame([{'Model':'Random Forest',**metrics(val_rf.Actual,val_rf.Predicted)},{'Model':'Seasonal Naive',**metrics(val_base.Actual,val_base.Predicted)}]);display(validation)

# %% [markdown]
# ## 20 Historical Holdout Evaluation
# Fit the tuned model through 2024 Q4 and freeze its parameters for the five-quarter holdout. Generate sequential one-step forecasts, using earlier observed counts as lag features. This differs from predicting all five quarters from a single origin.
# %%
rf=build(best);pred=predict(rf,dev,test)
test_pred=test[['Region','Period',target,'Lag_4']].copy();test_pred.columns=['Region','Period','Actual','Seasonal_Naive'];test_pred['Period']=test_pred.Period.astype(str);test_pred['Random_Forest']=pred
test_scores=pd.DataFrame([{'Model':'Random Forest',**metrics(test_pred.Actual,test_pred.Random_Forest)},{'Model':'Seasonal Naive',**metrics(test_pred.Actual,test_pred.Seasonal_Naive)}]);display(test_scores)
assert dev.Period.max()<test.Period.min()

# %% [markdown]
# ## 21 Model Comparison
# Figure 5 compares validation and historical holdout errors. Random Forest can be described as better than the benchmark on the reported measure and window, not as the best possible forecasting method.
# %%
comparison=pd.concat([validation.assign(Split='Validation'),test_scores.assign(Split='Holdout')],ignore_index=True)
wide=comparison.pivot(index='Model',columns='Split',values='WAPE_Percent');fig,ax=plt.subplots(figsize=(7,3.7));wide.plot.bar(ax=ax,color=['#8127EB','#19ADC2']);ax.set(ylabel='WAPE (%)',title='Random Forest and seasonal benchmark');ax.tick_params(axis='x',rotation=0);fig.tight_layout();fig.savefig(FIG/'05_Model_Comparison.png',dpi=180);plt.show()

# %% [markdown]
# ## 22 Feature Importance
# Figure 6 reports permutation importance on 2024 validation, using a model fitted through 2023. Importance is the increase in MAE after shuffling a feature. Correlated lag features share information, so low importance does not establish irrelevance. The plot is model-specific and not causal.
# %%
importance_model=build(best);importance_model.fit(modeling[modeling.Period<pd.Period('2024Q1')][predictors],modeling[modeling.Period<pd.Period('2024Q1')][target])
v=modeling[modeling.Period.isin(val_periods)]
imp=permutation_importance(importance_model,v[predictors],v[target],scoring='neg_mean_absolute_error',n_repeats=10,random_state=521,n_jobs=1)
importance=pd.DataFrame({'Feature':predictors,'Increase_MAE':imp.importances_mean,'Std':imp.importances_std}).sort_values('Increase_MAE')
fig,ax=plt.subplots(figsize=(7,3.8));ax.barh(importance.Feature,importance.Increase_MAE,xerr=importance.Std,color='#8127EB');ax.set(xlabel='Increase in validation MAE after permutation',title='Random Forest permutation importance');fig.tight_layout();fig.savefig(FIG/'06_Feature_Importance.png',dpi=180);plt.show()

# %% [markdown]
# ## 23 Forecast Error Analysis
# Figure 7 shows residual dispersion and quarter-level WAPE. Regional errors diagnose whether a pooled score conceals weak performance. Negative regional R-squared is possible even with a high pooled value.
# %%
test_pred['Error']=test_pred.Random_Forest-test_pred.Actual
quarter_errors=pd.DataFrame([{'Period':q,**metrics(g.Actual,g.Random_Forest)} for q,g in test_pred.groupby('Period')]);regional_errors=pd.DataFrame([{'Region':r,**metrics(g.Actual,g.Random_Forest)} for r,g in test_pred.groupby('Region')])
fig,ax=plt.subplots(1,2,figsize=(10,3.5));ax[0].hist(test_pred.Error,bins=12,color='#8127EB');ax[0].axvline(0,color='black',ls='--');ax[0].set(xlabel='Predicted minus actual transactions',title='Holdout residuals');ax[1].bar(quarter_errors.Period,quarter_errors.WAPE_Percent,color='#19ADC2');ax[1].set(ylabel='WAPE (%)',title='Errors by holdout quarter');ax[1].tick_params(axis='x',rotation=25);fig.tight_layout();fig.savefig(FIG/'07_Forecast_Error_Analysis.png',dpi=180);plt.show();display(regional_errors)

# %% [markdown]
# ## 24 Actual versus Predicted
# Figure 8 separates the sum of regional predictions from individual regional observations. The national line is not an independently trained national model.
# %%
s=test_pred.groupby('Period')[['Actual','Random_Forest','Seasonal_Naive']].sum();fig,ax=plt.subplots(1,2,figsize=(10,3.5))
for col,style in [('Actual','o-'),('Random_Forest','s--'),('Seasonal_Naive',':')]:ax[0].plot(s.index,s[col],style,label=col)
ax[0].set(ylabel='Transactions',title='National sum of regional forecasts');ax[0].legend(fontsize=8);ax[0].tick_params(axis='x',rotation=25)
ax[1].scatter(test_pred.Actual,test_pred.Random_Forest,color='#8127EB',alpha=.65);lim=max(test_pred.Actual.max(),test_pred.Random_Forest.max())*1.05;ax[1].plot([0,lim],[0,lim],'--',color='grey');ax[1].set(xlabel='Actual regional count',ylabel='Predicted regional count',title='Regional holdout observations');fig.tight_layout();fig.savefig(FIG/'08_Actual_vs_Predicted.png',dpi=180);plt.show()

# %% [markdown]
# ## 25 Regional Out of Sample Forecasts
# Refit Random Forest on all eligible targets through 2026 Q1 and predict 2026 Q2 for 13 regions. Highlight three regions for explanation. These are point estimates without calibrated intervals, not forecasts of property prices. They are outside the file, not future relative to November 2026.
# %%
next_q=panel.Period.max()+1;future=pd.DataFrame({'Region':sorted(panel.Region.unique()),'Period':next_q,'Transaction_Count':np.nan});x=features(pd.concat([panel,future],ignore_index=True));future_x=x[x.Period==next_q].copy();assert future_x[predictors].notna().all().all()
forecast= future_x[['Region','Period','Information_Cutoff','Lag_1','Lag_4']].copy();forecast['Predicted_Count']=predict(build(best),modeling,future_x);forecast['Rounded_Count']=np.rint(forecast.Predicted_Count).astype(int);forecast['Change_From_2026Q1_Percent']=100*(forecast.Predicted_Count/forecast.Lag_1-1)
display(forecast[forecast.Region.isin(focus)])
ordered=forecast.sort_values('Predicted_Count');fig,ax=plt.subplots(figsize=(8,4.2));ax.barh(ordered.Region,ordered.Predicted_Count,color=['#19ADC2' if r in focus else '#8127EB' for r in ordered.Region]);ax.set(xlabel='Predicted transactions',title='2026 Q2 exploratory regional point forecasts');fig.tight_layout();fig.savefig(FIG/'09_Regional_Forecasts.png',dpi=180);plt.show()

# %% [markdown]
# ## 26 Conclusions and Saudi Market Context
# Official 2025–2026 price indices, SAMA policy rates/financing and Riyadh supply measures contextualise the findings. They are not model features, causal estimates or reasons mechanically learned by Random Forest. Later publications and October 2026 events are retrospective context and cannot enter a March 2026 forecast origin. The previous four-model study remains archived; this two-model scope does not turn previously inspected outcomes into a new untouched test. Future data and publication-vintage validation remain necessary.
# %%
rf_test=test_scores.set_index('Model').loc['Random Forest'];base_test=test_scores.set_index('Model').loc['Seasonal Naive']
summary={'Readiness':readiness,'Quality':quality,'Split':splits.to_dict('records'),'Internal_Validation_Rows':52,'Initial_Training_Rows':156,'Random_Forest_Parameters':best,'Trees':200,'Validation':validation.to_dict('records'),'Holdout':test_scores.to_dict('records'),'Relative_Holdout_WAPE_Reduction_Percent':float(100*(base_test.WAPE_Percent-rf_test.WAPE_Percent)/base_test.WAPE_Percent),'Regions_With_Negative_R2':int(regional_errors.R2.lt(0).sum()),'Forecast_Origin':'2026Q1','Forecast_Target':'2026Q2','Evaluation_Status':'Retrospective historical holdout; outcomes were previously inspected in an earlier broader experiment.','External_Context_Used_As_Features':False}
for name,table in [('Model_Comparison',comparison),('Chronological_Splits',splits),('Tuning_Results',tuning),('Test_Predictions',test_pred),('Regional_Errors',regional_errors),('Quarter_Errors',quarter_errors),('Permutation_Importance',importance),('Regional_Forecasts',forecast),('Modeling_Dataset',modeling)]:table.to_csv(OUT/f'{name}.csv',index=False)
(OUT/'RF_Summary.json').write_text(json.dumps(summary,indent=2,default=str));print('Random Forest validation WAPE:',validation.iloc[0].WAPE_Percent);print('Random Forest holdout WAPE:',rf_test.WAPE_Percent);print('Relative holdout WAPE reduction:',summary['Relative_Holdout_WAPE_Reduction_Percent']);print('No classification accuracy percentage is claimed.')

# %% [markdown]
# ## 27 Regional Errors in Every Holdout Quarter
# Report all 65 region-quarter forecasts. Positive signed percentage error means overprediction. Absolute count error shows numerical impact; percentage error uses each region's actual count. Undefined percentages are retained when actual counts are zero. No model selection is changed by these retrospective diagnostics.
# %%
detail=test_pred.copy()
detail['Absolute_Error']=detail.Error.abs()
detail['Signed_Percent_Error']=100*detail.Error/detail.Actual.where(detail.Actual.ne(0))
detail['Absolute_Percent_Error']=detail.Signed_Percent_Error.abs()
detail.to_csv(OUT/'Regional_Quarter_Errors.csv',index=False)
signed=detail.pivot(index='Region',columns='Period',values='Signed_Percent_Error')
absolute=detail.pivot(index='Region',columns='Period',values='Absolute_Error')
fig,axes=plt.subplots(1,2,figsize=(12,6.5));limit=np.nanmax(np.abs(signed.to_numpy()))
im=axes[0].imshow(signed,cmap='coolwarm',vmin=-limit,vmax=limit,aspect='auto')
im2=axes[1].imshow(np.log1p(absolute),cmap='Purples',aspect='auto')
for ax,frame in [(axes[0],signed),(axes[1],absolute)]:
 ax.set_yticks(range(len(frame)),frame.index);ax.set_xticks(range(5),frame.columns,rotation=45,ha='right')
 for i in range(len(frame)):
  for j in range(5):ax.text(j,i,f'{frame.iloc[i,j]:+.0f}%' if frame is signed else f'{frame.iloc[i,j]:,.0f}',ha='center',va='center',fontsize=7)
axes[0].set_title('Signed percentage error by region and quarter');axes[1].set_title('Absolute count error by region and quarter')
fig.colorbar(im,ax=axes[0],label='100 x (predicted - actual) / actual',shrink=.65);fig.colorbar(im2,ax=axes[1],label='log(1 + absolute error)',shrink=.65)
fig.tight_layout();fig.savefig(FIG/'11_Regional_Quarter_Error_Heatmap.png',dpi=200);plt.show();display(detail)

# %% [markdown]
# ## 28 Q2 2025 Forecast Failure Diagnostic
# Compare Q2 with Q1 and the same quarter in 2024, allocate absolute forecast errors by region and check the pre-holdout count range. These are descriptive checks of a level-change hypothesis, not a formal structural-break test or causal effect estimate. Q2 2025 remains in the supplied Ministry-origin panel, holdout evaluation and final model refit.
# %%
diagnostic=detail[detail.Period.eq('2025Q2')].copy()
q1=panel[panel.Period.eq(pd.Period('2025Q1'))].set_index('Region').Transaction_Count
diagnostic['Previous_Quarter_Actual']=diagnostic.Region.map(q1)
diagnostic['Actual_YoY_Percent']=100*(diagnostic.Actual/diagnostic.Seasonal_Naive-1)
diagnostic['Actual_QoQ_Percent']=100*(diagnostic.Actual/diagnostic.Previous_Quarter_Actual-1)
diagnostic['Error_Share_Percent']=100*diagnostic.Absolute_Error/diagnostic.Absolute_Error.sum()
minimum=panel[panel.Period.le(pd.Period('2024Q4'))].groupby('Region').Transaction_Count.min()
diagnostic['Below_PreHoldout_Minimum']=diagnostic.Actual<diagnostic.Region.map(minimum)
diagnostic=diagnostic.sort_values('Absolute_Error',ascending=False);diagnostic.to_csv(OUT/'Q2_2025_Diagnostic.csv',index=False)
q2_summary={'Actual_Count':int(diagnostic.Actual.sum()),'RF_Predicted_Count':float(diagnostic.Random_Forest.sum()),'Previous_Quarter_Count':int(diagnostic.Previous_Quarter_Actual.sum()),'Prior_Year_Count':int(diagnostic.Seasonal_Naive.sum()),'Actual_YoY_Percent':float(100*(diagnostic.Actual.sum()/diagnostic.Seasonal_Naive.sum()-1)),'Actual_QoQ_Percent':float(100*(diagnostic.Actual.sum()/diagnostic.Previous_Quarter_Actual.sum()-1)),'Regions_With_YoY_Decline':int(diagnostic.Actual_YoY_Percent.lt(0).sum()),'Regions_Below_Prior_Minimum':int(diagnostic.Below_PreHoldout_Minimum.sum()),'Overpredicted_Regions':int(diagnostic.Error.gt(0).sum())}
(OUT/'Q2_2025_Diagnostic_Summary.json').write_text(json.dumps(q2_summary,indent=2));display(pd.DataFrame([q2_summary]).T);display(diagnostic)
fig,axes=plt.subplots(1,2,figsize=(11,4.5));axes[0].bar(['2024 Q2','2025 Q1','2025 Q2'],[q2_summary['Prior_Year_Count'],q2_summary['Previous_Quarter_Count'],q2_summary['Actual_Count']],color=['#B8A0DA','#19ADC2','#8127EB']);axes[0].set(ylabel='Observed transactions',title='Q2 2025 comparison periods')
axes[1].barh(diagnostic.Region[::-1],diagnostic.Error_Share_Percent[::-1],color='#8127EB');axes[1].set(xlabel='Share of absolute forecast error (%)',title='Regional contribution to Q2 error');fig.tight_layout();fig.savefig(FIG/'12_Q2_2025_Error_Diagnostic.png',dpi=200);plt.show()
window_totals=pd.DataFrame([['Validation',4,val_rf.Actual.sum(),val_rf.Predicted.sum()],['Historical holdout',5,test_pred.Actual.sum(),test_pred.Random_Forest.sum()],['Nine-quarter descriptive total',9,val_rf.Actual.sum()+test_pred.Actual.sum(),val_rf.Predicted.sum()+test_pred.Random_Forest.sum()]],columns=['Window','Quarters','Actual_Total','Predicted_Total']);window_totals.to_csv(OUT/'Evaluation_Window_Totals.csv',index=False);display(window_totals)
print('The nine-quarter total is descriptive only; validation and holdout error scores remain separate.')

# %% [markdown]
# ## 29 Geographic Error Disparity and Release Controls
# Compare RF and baseline WAPE for each region on identical quarters. This is a geographic error audit, not demographic fairness certification: income, nationality and other demographic fields are absent. Proposed release controls require review where the model underperforms its benchmark; these controls have not been tested in production.
# %%
bias_audit=pd.DataFrame([{'Region':r,'RF_WAPE_Percent':metrics(g.Actual,g.Random_Forest)['WAPE_Percent'],'Naive_WAPE_Percent':metrics(g.Actual,g.Seasonal_Naive)['WAPE_Percent'],'RF_R2':metrics(g.Actual,g.Random_Forest)['R2']} for r,g in test_pred.groupby('Region')]).sort_values('RF_WAPE_Percent',ascending=False)
bias_audit['RF_Worse_Than_Baseline']=bias_audit.RF_WAPE_Percent>bias_audit.Naive_WAPE_Percent;bias_audit.to_csv(OUT/'Regional_Bias_Audit.csv',index=False);display(bias_audit)
res=d[d.Classification.eq('Residential') & d.Period.isin([pd.Period('2025Q1'),pd.Period('2026Q1')])].groupby('Period').Reference.nunique()
res_summary={'Residential_2025Q1':int(res.loc[pd.Period('2025Q1')]),'Residential_2026Q1':int(res.loc[pd.Period('2026Q1')]),'Residential_YoY_Percent':float(100*(res.loc[pd.Period('2026Q1')]/res.loc[pd.Period('2025Q1')]-1))}
(OUT/'External_Comparison_Project_Counts.json').write_text(json.dumps(res_summary,indent=2));display(pd.DataFrame([res_summary]));print('Public availability does not establish anonymisation. No buyer nationality is inferred.')

# %% [markdown]
# ## 30 Regulatory Timeline and Forecast Information Boundary
# Distinguish announcement, publication and effective dates. The June 2026 announcement is post-cutoff context and never a predictor. Non-Saudi ownership is a future monitoring topic because the transaction dataset contains no buyer nationality. The source record also distinguishes official text, indexed policy content and third-party reporting.
# %%
timeline=pd.read_csv(ROOT/'Modeling_Data/Regulatory_Event_Timeline.csv');assert len(timeline)==6;display(timeline[['Date','Event','Boundary']])
print('No policy variable or post-cutoff source was added to the model. No causal effect is claimed.')
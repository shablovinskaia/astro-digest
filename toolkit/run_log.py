#!/usr/bin/env python3
"""Allowlisted public progress events. Publish at stage boundaries, no model needed."""
import argparse,json,datetime,subprocess,os,tempfile
from pathlib import Path
STAGES=['started','arxiv','selection','analysis','render','publish','verify','email','finished']
def event(path,run_id,period,stage,state,found=None,selected=None,done=None,total=None,error_code=None):
 assert stage in STAGES and state in ['running','ok','failed','skipped','demo']
 if error_code: assert error_code in ['NETWORK','AUTH','SOURCE_UNAVAILABLE','VALIDATION','PUBLISH','VERIFY','EMAIL','UNKNOWN']
 now=datetime.datetime.now(datetime.timezone.utc).isoformat();data=json.loads(path.read_text()) if path.exists() else {'runs':[]}
 run=next((x for x in data['runs'] if x['id']==run_id),None)
 if run is None:run={'id':run_id,'period':period,'started_at':now,'events':[]};data['runs'].append(run)
 e={'at':now,'stage':stage,'state':state}
 for k,v in [('found',found),('selected',selected),('done',done),('total',total),('error_code',error_code)]:
  if v is not None:e[k]=v
 run['events'].append(e)
 if stage=='finished' or state=='failed':run['ended_at']=now
 path.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as f:json.dump(data,f,ensure_ascii=False,indent=2);tmp=f.name
 os.replace(tmp,path)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('path',type=Path);p.add_argument('run_id');p.add_argument('period');p.add_argument('stage',choices=STAGES);p.add_argument('state');
 for k in ['found','selected','done','total']:p.add_argument('--'+k,type=int)
 p.add_argument('--error-code');p.add_argument('--publish',action='store_true');a=p.parse_args();event(a.path,a.run_id,a.period,a.stage,a.state,a.found,a.selected,a.done,a.total,a.error_code)
 if a.publish:
  subprocess.run(['git','add','--',str(a.path)],check=True);subprocess.run(['git','commit','-m','Update public run progress'],check=True);subprocess.run(['git','push'],check=True)

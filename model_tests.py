"""Executable reference-model tests, not application/clinical validation."""
import unittest,json,copy
from pathlib import Path
ROOT=Path(__file__).parent
class Model:
 def __init__(self,w):
  self.w=w; self.state=w['states'][0]; self.version=0; self.seen={}; self.events=[]; self.issues={}
 def execute(self,key,action,version,*,actor='a',role=None,scope=True,authorized=True,policy=True,payload=None,record='r',tenant='t',facility='f'):
  if not authorized or not scope: raise PermissionError('scope')
  e=self.w['exception_lifecycle']; payload=copy.deepcopy(payload or {})
  transition=next((x for x in self.w['transitions'] if x['from_state']==self.state and x['action']==action),None)
  allowed_roles={x['actor'] for x in self.w['transitions'] if x['action']==action}
  if action==e['trigger']: allowed_roles={e['reporter_role']}
  if action==e['resolution']: allowed_roles={e['reviewer_role']}
  if role not in allowed_roles: raise PermissionError('role')
  k=(tenant,facility,actor,record,key); fingerprint=(action,version,role,payload)
  if k in self.seen:
   if self.seen[k][0]!=fingerprint: raise ValueError('key conflict')
   return self.seen[k][1]
  if version!=self.version: raise ValueError('stale version')
  if (tenant,facility,record)!=('t','f','r'): raise PermissionError('object scope')
  if action==e['trigger']:
   if self.state not in e['allowed_from_states']: raise ValueError('state')
   issue_id=payload.get('issue_id')
   if not isinstance(issue_id,str) or not issue_id or issue_id in self.issues: raise ValueError('issue id')
   self.issues[issue_id]={'status':'open','reporter':actor}
  elif action==e['resolution']:
   issue=self.issues.get(payload.get('issue_id'))
   if not issue or issue['status']!='open': raise ValueError('no open issue')
   if e['separation_of_duties'] and actor==issue['reporter']: raise PermissionError('self approval')
   if any(f not in payload or payload[f] is None or payload[f]=='' for f in e['required_resolution_fields']): raise ValueError('missing fields')
   if not policy and not e['emergency_bypass']: raise ValueError('policy')
   issue['status']='resolved'; issue['reviewer']=actor
  else:
   if transition is None: raise ValueError('transition')
   if transition['policy_required'] and not policy: raise ValueError('policy')
   if e['blocking'] and any(i['status']=='open' for i in self.issues.values()): raise ValueError('blocking issue')
   self.state=transition['to_state']
  self.version+=1; self.events.append((action,self.version)); result=(self.state,self.version); self.seen[k]=(fingerprint,result); return result
class Tests(unittest.TestCase): pass
def make(w,kind):
 def run(self):
  m=Model(w); a=w['transitions'][0]['action']; role=w['transitions'][0]['actor']; e=w['exception_lifecycle']; report=dict(role=e['reporter_role'],payload={'issue_id':'i'},policy=False); resolve=dict(role=e['reviewer_role'],actor='b',payload={**{f:'synthetic' for f in e['required_resolution_fields']},'issue_id':'i'})
  def cmd(key='x',action=a,version=0,**kwargs): return m.execute(key,action,version,**{'role':role,**kwargs})
  def opened(): return cmd('open',e['trigger'],0,**report)
  def closed(): return cmd('close',e['resolution'],1,**resolve)
  if kind=='happy':
   for i,t in enumerate(w['transitions']): self.assertEqual(cmd(str(i),t['action'],i,role=t['actor']),(t['to_state'],i+1))
  elif kind=='duplicate':
   r=cmd(); self.assertEqual(cmd(),r); self.assertEqual(len(m.events),1)
  elif kind=='conflict':
   cmd(); self.assertRaises(ValueError,cmd,payload={'changed':True})
  elif kind=='stale':
   cmd(); self.assertRaises(ValueError,cmd,'y')
  elif kind in ('denied','wrong_role','cross_scope','cross_record','invalid_transition'):
   kwargs={'denied':{'authorized':False},'wrong_role':{'role':'unauthorized'},'cross_scope':{'scope':False},'cross_record':{'record':'other'},'invalid_transition':{'action':'invalid'}}[kind]
   self.assertRaises((ValueError,PermissionError),cmd,**kwargs); self.assertEqual(m.version,0)
  elif kind=='policy':
   if w['transitions'][0]['policy_required']: self.assertRaises(ValueError,cmd,policy=False)
   else: cmd(policy=False)
  elif kind=='report':
   before=m.state; opened(); self.assertEqual(m.state,before); self.assertEqual(m.issues['i']['status'],'open')
  elif kind=='resolve':
   opened(); closed(); self.assertEqual(m.issues['i']['status'],'resolved'); self.assertEqual(m.state,w['states'][0])
  elif kind=='missing_field':
   opened(); bad=copy.deepcopy(resolve); del bad['payload'][e['required_resolution_fields'][0]]; self.assertRaises(ValueError,cmd,'close',e['resolution'],1,**bad); self.assertEqual(m.version,1)
  elif kind=='wrong_reviewer':
   opened(); self.assertRaises(PermissionError,cmd,'close',e['resolution'],1,**{**resolve,'role':'unauthorized'})
  elif kind=='blocked':
   opened()
   if e['blocking']: self.assertRaises(ValueError,cmd,'next',a,1)
   else: cmd('next',a,1,policy=False)
  elif kind=='resolution_replay':
   opened(); r=closed(); self.assertEqual(closed(),r); self.assertEqual(len(m.events),2)
  elif kind=='self_review':
   opened()
   if e['separation_of_duties']: self.assertRaises(PermissionError,cmd,'close',e['resolution'],1,**{**resolve,'actor':'a'})
   else: cmd('close',e['resolution'],1,**{**resolve,'actor':'a'})
  elif kind=='duplicate_issue':
   opened(); self.assertRaises(ValueError,cmd,'open2',e['trigger'],1,**report)
  elif kind=='after_final':
   for i,t in enumerate(w['transitions']): cmd(str(i),t['action'],i,role=t['actor'])
   cmd('open',e['trigger'],m.version,**report); self.assertEqual(m.state,w['states'][-1])
  elif kind=='resume':
   opened(); closed(); cmd('next',a,2); self.assertEqual(m.state,w['transitions'][0]['to_state'])
 return run
for p in sorted((ROOT/'skills').glob('*/references/workflow.json')):
 w=json.loads(p.read_text())
 for k in ['happy','duplicate','conflict','stale','denied','wrong_role','cross_scope','cross_record','invalid_transition','policy','report','resolve','missing_field','wrong_reviewer','blocked','resolution_replay','self_review','duplicate_issue','after_final','resume']:
  setattr(Tests,'test_'+p.parent.parent.name.replace('-','_')+'_'+k,make(w,k))
if __name__=='__main__': unittest.main(verbosity=1)

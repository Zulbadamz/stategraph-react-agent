import json,sqlite3,uuid
from src.tools import execute,SENSITIVE,SCHEMAS
from src.circuit_breaker import fingerprint,MAX_ITERATIONS
class Graph:
    def __init__(self,planner,path='checkpoints.db'):
        self.planner=planner; self.path=path
        with sqlite3.connect(path) as c: c.execute('CREATE TABLE IF NOT EXISTS checkpoints (id TEXT PRIMARY KEY, state TEXT)')
    def load(self,tid):
        with sqlite3.connect(self.path) as c: row=c.execute('SELECT state FROM checkpoints WHERE id=?',(tid,)).fetchone()
        return json.loads(row[0]) if row else dict(messages=[],iteration_count=0,executed_tool_hashes=[],pending_approval=None,approval_status=None,node='END',trace=[],queue=[],operations={},force_repeat=False)
    def save(self,c,tid,s): c.execute('INSERT OR REPLACE INTO checkpoints VALUES (?,?)',(tid,json.dumps(s)))
    def transaction(self,tid,action):
        with sqlite3.connect(self.path,timeout=60) as c:
            c.execute('BEGIN IMMEDIATE'); s=self.load(tid); action(s); self.save(c,tid,s); return s
    def start(self,tid,prompt,repeat=False):
        def action(s):
            if s['pending_approval']: raise ValueError('Resolve pending approval first')
            s.update(iteration_count=0,executed_tool_hashes=[],approval_status=None,trace=[],queue=[],force_repeat=repeat,node='agent_node'); s['messages'].append({'role':'user','content':prompt}); self.run(s)
        return self.transaction(tid,action)
    def resume(self,tid,ticket,decision):
        def action(s):
            p=s['pending_approval']
            if not p or p['ticket']!=ticket or decision not in ('APPROVED','REJECTED'): raise ValueError('Invalid or stale approval')
            s['pending_approval']=None; s['approval_status']=decision
            if decision=='REJECTED': s['queue'].insert(0,p['call']); self.finish(s,'Authorization denied. Requested action cancelled.','abort_recovery'); return
            self.dispatch(s,p['call']); self.run(s)
        return self.transaction(tid,action)
    def visit(self,s,node): s['node']=node; s['trace'].append(node)
    def finish(self,s,text,node='END'):
        if node!='END': self.visit(s,node)
        for call in s['queue']: s['messages'].append({'role':'tool','tool_call_id':call['id'],'content':'Cancelled'})
        s['queue']=[]; s['messages'].append({'role':'assistant','content':text}); self.visit(s,'END')
    def dispatch(self,s,call):
        self.visit(s,'tool_executor_node')
        try: result=execute(call['name'],call['args'],s['operations'])
        except Exception: result={'error':'Tool rejected invalid arguments'}
        if s['force_repeat']: result={'error':'Injected test failure'}
        s['messages'].append({'role':'tool','tool_call_id':call['id'],'content':json.dumps(result)})
    def run(self,s):
        while True:
            if not s['queue']:
                if s['iteration_count']>=MAX_ITERATIONS: self.finish(s,'Iteration limit reached.','error_node'); return
                self.visit(s,'agent_node'); s['iteration_count']+=1
                if s['force_repeat']:
                    call={'id':uuid.uuid4().hex,'name':'query_service_metrics','args':{'service_name':'auth-service'}}; text=''; calls=[call]
                else: text,calls=self.planner(s['messages'])
                if not calls: self.finish(s,text); return
                s['messages'].append({'role':'assistant','content':text or None,'tool_calls':[{'id':x['id'],'type':'function','function':{'name':x['name'],'arguments':json.dumps(x['args'])}} for x in calls]}); s['queue']=calls
            call=s['queue'].pop(0); self.visit(s,'circuit_breaker_node'); h=fingerprint(call['name'],call['args'])
            if h in s['executed_tool_hashes'] or len(s['executed_tool_hashes'])>=6:
                s['queue'].insert(0,call); self.finish(s,'Duplicate call or tool limit blocked.','error_node'); return
            s['executed_tool_hashes'].append(h)
            if call['name'] in SENSITIVE:
                self.visit(s,'human_approval_gate'); s['pending_approval']={'ticket':uuid.uuid4().hex,'call':call,'risk':'HIGH'}; return
            self.dispatch(s,call)
def openai_planner(messages):
    import os
    from openai import OpenAI
    m=OpenAI(timeout=30,max_retries=0).chat.completions.create(model=os.getenv('OPENAI_MODEL','gpt-4o-mini'),messages=[{'role':'system','content':'You are a simulated operations agent. Use tools for facts. Never claim a mutation occurred without tool confirmation. Respect denial.'}]+messages,tools=SCHEMAS).choices[0].message
    return m.content or '',[{'id':x.id,'name':x.function.name,'args':json.loads(x.function.arguments)} for x in (m.tool_calls or [])]

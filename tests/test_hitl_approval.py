from src.graph import Graph
def setup(tmp_path):
    def plan(m): return ('done',[]) if m[-1]['role']=='tool' else ('',[dict(id='1',name='scale_kubernetes_cluster',args={'service_name':'auth-service','replica_count':10})])
    g=Graph(plan,str(tmp_path/'a.db')); return g,g.start('a','scale')
def test_pause(tmp_path):
    g,s=setup(tmp_path); assert s['node']=='human_approval_gate' and not s['operations']
def test_approve(tmp_path):
    g,s=setup(tmp_path); s=g.resume('a',s['pending_approval']['ticket'],'APPROVED'); assert s['operations']['auth-service']==10 and s['node']=='END'
def test_reject(tmp_path):
    g,s=setup(tmp_path); s=g.resume('a',s['pending_approval']['ticket'],'REJECTED'); assert not s['operations'] and 'abort_recovery' in s['trace']

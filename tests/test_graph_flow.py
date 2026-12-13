from src.graph import Graph
def test_safe(tmp_path):
    def plan(m): return ('done',[]) if m[-1]['role']=='tool' else ('',[dict(id='1',name='query_service_metrics',args={'service_name':'auth-service'})])
    s=Graph(plan,str(tmp_path/'a.db')).start('a','metrics'); assert s['node']=='END' and 'tool_executor_node' in s['trace']
def test_memory(tmp_path):
    g=Graph(lambda m: (m[0]['content'],[]),str(tmp_path/'a.db')); g.start('a','Alice'); assert g.start('a','name?')['messages'][-1]['content']=='Alice'

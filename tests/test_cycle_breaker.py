from src.graph import Graph
from src.circuit_breaker import fingerprint
def test_bound(tmp_path):
    def plan(m): return '',[dict(id=str(len(m)),name='query_service_metrics',args={'service_name':str(len(m))})]
    s=Graph(plan,str(tmp_path/'a.db')).start('a','test'); assert s['iteration_count']==6 and 'error_node' in s['trace']
def test_repeat(tmp_path):
    assert fingerprint('x',{'a':1,'b':2})==fingerprint('x',{'b':2,'a':1})
    s=Graph(None,str(tmp_path/'a.db')).start('a','test',True); assert 'error_node' in s['trace']

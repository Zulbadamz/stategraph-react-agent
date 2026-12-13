import math
SENSITIVE={'scale_kubernetes_cluster','execute_wire_transfer'}
SPECS={'query_service_metrics':{'service_name':'string'},'check_billing_balance':{'account_id':'string'},'scale_kubernetes_cluster':{'service_name':'string','replica_count':'integer'},'execute_wire_transfer':{'recipient_id':'string','amount_usd':'number'}}
SCHEMAS=[{'type':'function','function':{'name':n,'description':('Simulated sensitive action: ' if n in SENSITIVE else 'Read-only simulated data: ')+n,'parameters':{'type':'object','properties':{k:{'type':v} for k,v in p.items()},'required':list(p),'additionalProperties':False}}} for n,p in SPECS.items()]
def execute(name,args,ops):
    if name not in SPECS or set(args)!=set(SPECS[name]): raise ValueError('Invalid tool arguments')
    if name=='query_service_metrics': return {'service':args['service_name'],'error_rate_percent':7.2,'replicas':ops.get(args['service_name'],3)}
    if name=='check_billing_balance': return {'account':args['account_id'],'balance_usd':10000-sum(x['amount_usd'] for x in ops.get('transfers',[]))}
    if name=='scale_kubernetes_cluster':
        n=args['replica_count']; service=args['service_name']
        if type(n) is not int or not 1<=n<=100 or not isinstance(service,str) or service=='transfers': raise ValueError('Invalid scaling parameters')
        ops[service]=n; return {'simulated':True,'service':service,'replicas':n}
    n=args['amount_usd']
    if type(n) not in (int,float) or not math.isfinite(n) or not 0<n<=10000 or n>10000-sum(x['amount_usd'] for x in ops.get('transfers',[])): raise ValueError('Invalid amount or insufficient simulated balance')
    ops.setdefault('transfers',[]).append(dict(args)); return {'simulated':True,**args}

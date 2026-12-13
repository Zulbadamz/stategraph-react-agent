import hashlib,json
MAX_ITERATIONS=6
def fingerprint(name,args):
    return hashlib.sha256(json.dumps([name,args],sort_keys=True,separators=(',',':')).encode()).hexdigest()

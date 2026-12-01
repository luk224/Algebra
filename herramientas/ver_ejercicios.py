import yaml,sys
f=sys.argv[1]; ids=sys.argv[2:]
for e in yaml.safe_load(open(f)):
    if ids and e['id'] not in ids: continue
    print('=====',e['id'],'|',e['titulo']); print('ENUN:',e['enunciado'])
    for b in e['cuerpo']:
        (k,v),=b.items()
        if k in('redaccion','comentarios','pasos'):
            print(k.upper()); 
            for p in (v if isinstance(v,list) else [v]): print('  -',p.strip())

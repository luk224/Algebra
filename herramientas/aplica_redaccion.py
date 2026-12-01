import re,sys,importlib.util
tema,patch=sys.argv[1],sys.argv[2]  # uso: aplica_redaccion.py 5_1 parche.py
spec=importlib.util.spec_from_file_location('p',patch); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
f=f'datos/{tema}/ejercicios.yaml'
txt='\n'+open(f,encoding='utf8').read()
def blk(items):
    out=[]
    for s in items:
        s=s.strip('\n')
        out.append('    - |-\n'+'\n'.join(('      '+l if l.strip() else '') for l in s.split('\n')))
    return '\n'.join(out)+'\n'
def sub(txt,id_,key,items):
    i=txt.index(f'\n- id: {id_}\n'); j=txt.find('\n- id: ',i+5); j=len(txt) if j<0 else j
    seg=txt[i:j]
    mm=re.search(rf'  - {key}:\n(?:    .*\n|\n)*?(?=  - \w+:|\Z)',seg+'\n')
    assert mm,(id_,key)
    seg=seg[:mm.start()]+f'  - {key}:\n'+blk(items)+seg[mm.end():]
    return txt[:i]+seg+txt[j:]
for id_,items in getattr(m,'R',{}).items(): txt=sub(txt,id_,'redaccion',items)
for id_,items in getattr(m,'C',{}).items(): txt=sub(txt,id_,'comentarios',items)
for id_,items in getattr(m,'P',{}).items(): txt=sub(txt,id_,'pasos',items)
open(f,'w',encoding='utf8').write(txt[1:])
print('ok R',len(m.R),'C',len(getattr(m,'C',{})),'P',len(getattr(m,'P',{})))

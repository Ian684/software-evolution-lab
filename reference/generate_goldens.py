"""Immutable reference for VM/dispatch/seed stream. Not a production implementation."""
import hashlib
import json
import random
from pathlib import Path
from fractions import Fraction
ROOT = Path(__file__).resolve().parents[1]
OPS = ('const','mov','neg','abs','add','sub','mul','min','max','div','lt')

def vm(genome, features):
    clamp = lambda x: min(1000000,max(-1000000,x))
    r = [clamp(x) for x in features]+[0]*4
    for op,d,*args in genome:
        if op == 'const': value = args[0]
        else:
            a = r[args[0]]
            if op in ('mov','neg','abs'):
                value = {'mov':lambda:a,'neg':lambda:-a,'abs':lambda:abs(a)}[op]()
            else:
                b = r[args[1]]
                if op == 'div': value = int(Fraction(a,b)) if b else 0
                else: value = {'add':lambda:a+b,'sub':lambda:a-b,'mul':lambda:a*b,'min':lambda:min(a,b),'max':lambda:max(a,b),'lt':lambda:int(a<b)}[op]()
        r[d] = clamp(value)
    return r[0],len(genome)

def schedule(workload, genome=None, baseline=None):
    jobs = {j['id']:j for j in workload['jobs']}
    done = []; now = 0; flow = tardy = late = evaluations = 0
    while jobs:
        available = [j for j in jobs.values() if j['release'] <= now]
        if not available:
            now = min(j['release'] for j in jobs.values()); continue
        evaluations += len(available)
        if genome is not None:
            scores = {j['id']:vm(genome,[now-j['release'],j['duration'],j['due']-now-j['duration'],j['weight'],len(available),now,j['release'],j['due']])[0] for j in available}
            j = min(available,key=lambda j:(-scores[j['id']],j['id'])); score = scores[j['id']]
        else:
            keys={'fifo':lambda j:j['release'],'spt':lambda j:j['duration'],'edf':lambda j:j['due'],'wspt':lambda j:-Fraction(j['weight'],j['duration']),'least-slack':lambda j:j['due']-now-j['duration']}
            j=min(available,key=lambda j:(keys[baseline](j),j['id']));score=None
        end=now+j['duration']; done.append({'id':j['id'],'start':now,'end':end,'score':score})
        flow+=j['weight']*(end-j['release']);tardy+=j['weight']*max(0,end-j['due']);late+=int(end>j['due']);now=end;del jobs[j['id']]
    return {'schedule':done,'flow':flow,'tardiness':tardy,'makespan':now,'late_jobs':late,'vm_steps':None if genome is None else evaluations*len(genome),'decisions':len(done),'evaluations':evaluations}

def instruction(r):
    op=r.choice(OPS);d=r.randrange(12)
    if op=='const':return [op,d,r.randint(-1000,1000)]
    return [op,d]+[r.randrange(12) for _ in range(1 if op in ('mov','neg','abs') else 2)]

def cases():
    r=random.Random(684);v=[];s=[]
    edge=[-1000001,-1000000,-1000,-1,0,1,2,999,1000000,1000001]
    for i in range(200):
        g=[instruction(r) for _ in range(1+r.randrange(23))]
        g.append([OPS[i%len(OPS)],0,*([r.randint(-1000,1000)] if OPS[i%len(OPS)]=='const' else [r.randrange(12) for _ in range(1 if OPS[i%len(OPS)] in ('mov','neg','abs') else 2)])])
        f=[r.choice(edge) if i%3==0 else r.randint(-200,200) for _ in range(8)]
        score,steps=vm(g,f);v.append({'id':f'V{i+1:03}','genome':g,'features':f,'score':score,'steps':steps})
    for i in range(100):
        w={'id':f'W{i+1:03}','jobs':[{'id':f'j{j:02}','release':r.randrange(20),'duration':r.randint(1,12),'due':r.randrange(50),'weight':r.randint(1,5)} for j in range(1+r.randrange(8))]}
        g=[instruction(r) for _ in range(1+r.randrange(8))]
        s.append({'id':f'D{i+1:03}','workload':w,'genome':g,'expected':schedule(w,g),'baselines':{b:schedule(w,baseline=b) for b in ('fifo','spt','edf','wspt','least-slack')}})
    return v,s

def rng_vectors():
    out=[]
    for seed in (0,1,684,9007199254740991):
        for label in ('init','evolve','random','fixture'):
            draws=[];counter=0
            for n in (1,2,3,11,41,100,2**63):
                while True:
                    x=int(hashlib.sha256(f'sel-v1|{seed}|{label}|{counter}'.encode('ascii')).hexdigest(),16);counter+=1
                    if x < 2**256-2**256%n:break
                draws.append({'n':n,'value':x%n,'counter':counter})
            out.append({'seed':seed,'label':label,'draws':draws})
    return out

def encode(v): return json.dumps(v,indent=2,sort_keys=True,ensure_ascii=False)+'\n'

def main():
    v,s=cases()
    for name,value in [('golden-vm.json',v),('golden-dispatch.json',s),('golden-rng.json',rng_vectors())]:
        path=ROOT/'examples'/name
        if path.read_bytes()!=encode(value).encode('utf-8'):raise SystemExit(f'Fixture mismatch: {name}')
        print(name, 'OK',len(value))
if __name__=='__main__':main()

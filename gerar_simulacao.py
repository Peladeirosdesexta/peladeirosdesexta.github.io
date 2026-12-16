import json,random,datetime,collections,pathlib
out=pathlib.Path(__file__).resolve().parent
names=['Atlas','Bento','Cadu','Dino','Elo','Félix','Giba','Hugo','Ícaro','José','Kiko','Léo','Miro','Nando','Otto','Paco']
p=[dict(pid=f'r:demo-{i:02}',name=n) for i,n in enumerate(names,1)]
rng=random.Random(193)
patterns=['ABBAA','','AAA','BBBA','ABAB','AAABBA','BBBB','ABBAABB','AABABB','AAAA']
mins=[[5,15,25,40,55],[],[8,30,59],[2,8,12,60],[0,15,30,45],[5,10,20,30,40,50],[3,15,30,45],[4,8,12,16,20,24,28],[10,20,30,40,50,60],[12,23,34,56]]
rounds=[]
for i,pat in enumerate(patterns):
 ids=rng.sample(list(range(15)),12)
 if i==9:
  if 9 in ids: ids.remove(9)
  else: ids.pop()
  ids.insert(0,9)
 teams={k:[{'id':p[j]['pid'],'name':p[j]['name']} for j in ids[start:start+6]] for k,start in [('A',0),('B',6)]}
 counts=collections.Counter(); events=[]
 for j,(k,t) in enumerate(zip(pat,mins[i])):
  team=teams[k]; scorer=team[0 if i==9 else counts[k]%6]['id']; assist=team[(counts[k]+1)%6]['id'] if j%3!=2 else ''
  if assist==scorer: assist=''
  counts[k]+=1;events.append(dict(team=k,scorer=scorer,assist=assist,minute=t))
 rounds.append(dict(date=str(datetime.date(2026,9,4)+datetime.timedelta(weeks=i)),format=2,teams=teams,games=[dict(pair='AB',start='19:00',end='20:00',events=events)],status='finished'))
data=dict(kind='aion-demo-175',people=p,rounds=rounds)
(out/'AION_SIMULACAO_1_93_10_JOGOS.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
# Independent reference, per-minute occupancy and point/event arithmetic.
fields=['j','v','e','d','g','a','pts','sg','maxPts']; tab={x['pid']:dict.fromkeys(fields,0) for x in p}; zero=collections.Counter(); defense={x['pid']:dict(j=0,gc=0,zero=0,first=0,longest=0,last=0) for x in p}; matches=[]; rec=[]; best={'g':0,'a':0,'ga':0}; pair=collections.Counter()
for r in rounds:
 ev=r['games'][0]['events']; sa=sum(e['team']=='A' for e in ev); sb=len(ev)-sa; local=collections.defaultdict(collections.Counter); aa=bb=0; lastlead=''; ties=dict(A=0,B=0); turns=dict(A=0,B=0)
 for k,other,sc,opp in [('A','B',sa,sb),('B','A',sb,sa)]:
  ag=[e['minute'] for e in ev if e['team']==other]; bounds=[0]+ag+[60]
  for player in r['teams'][k]:
   pid=player['id']; x=tab[pid]; x['j']+=1;x['maxPts']+=3;x['sg']+=sc-opp; x['v' if sc>opp else 'e' if sc==opp else 'd']+=1; x['pts']+=3 if sc>opp else int(sc==opp);local[pid]
   df=defense[pid];df['j']+=1;df['gc']+=opp;df['zero']+=int(opp==0);df['first']+=ag[0] if ag else 60;df['longest']+=max(y-x for x,y in zip(bounds,bounds[1:]));df['last']+=sum(t>=45 for t in ag)
 for e in ev:
  k=e['team']; diff=(aa-bb)*(1 if k=='A' else -1); weight=5 if diff==0 else 4 if diff==-1 else 2 if diff<-1 else 1
  tab[e['scorer']]['g']+=1;local[e['scorer']]['g']+=1;zero[e['scorer']]+=weight
  if e['assist']:
   tab[e['assist']]['a']+=1;local[e['assist']]['a']+=1;zero[e['assist']]+=weight/2;pair[tuple(sorted([e['scorer'],e['assist']]))]+=1
  aa+=k=='A';bb+=k=='B';lead='A' if aa>bb else 'B' if bb>aa else ''
  if not lead:ties[k]+=1
  else:
   if lastlead and lead!=lastlead:turns[k]+=1
   lastlead=lead
 counts=collections.Counter(); weighted=0
 for minute in range(60):
  a=sum(e['team']=='A' and e['minute']<=minute for e in ev); b=sum(e['team']=='B' and e['minute']<=minute for e in ev);counts['A' if a>b else 'B' if b>a else 'E']+=1;weighted+=[1,1,.75,.5,.25,0][min(5,abs(a-b))]
 matches.append(dict(date=r['date'],score=[sa,sb],iep=100*weighted/60,liderA=counts['A'],liderB=counts['B'],empate=counts['E'],anatomy={k:dict(ties=ties[k],turns=turns[k]) for k in ['A','B']}))
 for k,label in [('g','Gols'),('a','Assistências'),('ga','G+A')]:
  vals={pid:x['g']+x['a'] if k=='ga' else x[k] for pid,x in local.items()}; mx=max(vals.values())
  if mx>0 and mx>=best[k]:
   rec.extend(dict(date=r['date'],id=pid,label=label,value=mx,old=best[k],type='Marca inicial' if best[k]==0 else 'Quebrado' if mx>best[k] else 'Igualado') for pid,v in vals.items() if v==mx)
  best[k]=max(best[k],mx)
expected=dict(players=tab,matches=matches,zero={pid:zero[pid] for pid,x in tab.items() if x['j']},defense={pid:dict(**x) for pid,x in defense.items() if x['j']},records=rec,assist_pairs=[dict(ids=list(k),n=v) for k,v in sorted(pair.items())],totals=dict(rounds=10,players=16,goals=sum(x['g'] for x in tab.values()),assists=sum(x['a'] for x in tab.values()),record=4))
(out/'GABARITO_1_93.json').write_text(json.dumps(expected,ensure_ascii=False,indent=2));print(expected['totals']);print(matches[-1]);print([x for x in rec if x['date']==rounds[-1]['date']])

"""Auditoria local do motor AION. Uso: python verificar.py caminho/AION_1_93_TESTE.zip
Requer Python 3 e Node.js. Não utiliza conexão nem credenciais."""
import json, sys, subprocess, tempfile, zipfile, pathlib, hashlib
base=pathlib.Path(__file__).resolve().parent
if len(sys.argv)!=2: sys.exit('Uso: python verificar.py caminho/AION_1_93_TESTE.zip')
archive=pathlib.Path(sys.argv[1]); data=json.loads((base/'AION_SIMULACAO_1_93_10_JOGOS.json').read_text()); expected=json.loads((base/'GABARITO_1_93.json').read_text())
with zipfile.ZipFile(archive) as z:
    if z.testzip():sys.exit('ZIP corrompido')
    s=z.read('index.html').decode()
def part(a,b):return s[s.index(a):s.index(b,s.index(a))]
# Extract actual functions from supplied build, without executing authentication or network code.
source='\n'.join([next(l for l in s.splitlines() if l.startswith('const norm157=')),part('function calcularEquilibrio(gols, duracao) {',"if(typeof module!=='undefined')"),part('function zeroHistory(list){',"let zeroDate='all'"),part('const keys163=', 'function share163(g,r){'),part('function parseDemo175(data){','function detailDemo175(){')])
source+='\nconst fixture='+json.dumps(data,ensure_ascii=False)+';\nconst expected='+json.dumps(expected,ensure_ascii=False)+';\n'
source+=r'''
const report=[];let n=0,failed=0;
function eq(a,b){if(typeof a==='number'&&typeof b==='number')return Math.abs(a-b)<1e-8;if(a===b)return true;if(!a||!b||typeof a!=='object'||typeof b!=='object')return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return JSON.stringify(ak)===JSON.stringify(bk)&&ak.every(k=>eq(a[k],b[k]));}
function check(label,a,b){n++;if(!eq(a,b)){failed++;report.push({label,ok:false,actual:a,expected:b});}else report.push({label,ok:true});}
const {people,rounds}=parseDemo175(fixture),rows=standings163(people,rounds,2026),d=sportsData166(people,rounds,2026,true),z=zeroHistory(d.games),df=defense175(d,rows);
check('Rodadas',rounds.length,10);check('Jogadores',rows.length,16);check('Gols',rows.reduce((s,r)=>s+r.g,0),expected.totals.goals);check('Assistências',rows.reduce((s,r)=>s+r.a,0),expected.totals.assists);
for(const p of rows){const e=expected.players[p.id];for(const k of Object.keys(e))check(`${p.name}: ${k}`,p[k],e[k]);}
for(const [i,m] of d.games.entries()){const e=expected.matches[i],r=calcularEquilibrio(m.cronologia,duration187(m.game));check(`${m.data}: placar`,r.placar,e.score);for(const k of ['iep','liderA','liderB','empate'])check(`${m.data}: ${k}`,r[k],e[k]);check(`${m.data}: empates e viradas`,anatomyStats190(m),e.anatomy);}
check('Zero Grau: partidas excluídas',z.excluded,0);for(const p of z.ranking)check(`Zero Grau: ${d.label(p.nome)}`,p.iip,expected.zero[p.nome]);
for(const p of df.rows){const e=expected.defense[p.id];check(`Defesa ${d.label(p.id)}: elegibilidade`,p.eligible,e.j>=5);for(const [k,v] of Object.entries({muralha:e.gc/e.j,brecha:e.first/e.j,porta:e.longest/e.j,casinha:e.last/e.j}))check(`Defesa ${d.label(p.id)}: ${k}`,p[k],v);}
const order=x=>JSON.stringify([x.date,x.id,x.label]);const records=recordEvents187(people,rounds,2026).map(({name,...x})=>x).sort((a,b)=>order(a).localeCompare(order(b)));check('Histórico de recordes',records,[...expected.records].sort((a,b)=>order(a).localeCompare(order(b))));
const pairs=d.pairs.filter(p=>p.kind==='GA').map(({ids,n})=>({ids,n})).sort((a,b)=>JSON.stringify(a.ids).localeCompare(JSON.stringify(b.ids)));check('Duplas de gol + assistência',pairs,expected.assist_pairs);
const bad=structuredClone(fixture);bad.rounds[1].date=bad.rounds[0].date;let rejected=false;try{parseDemo175(bad)}catch{rejected=true}check('Importação rejeita datas duplicadas',rejected,true);
const bad2=structuredClone(fixture);bad2.rounds[0].games[0].events[0].minute=61;rejected=false;try{parseDemo175(bad2)}catch{rejected=true}check('Importação rejeita minuto acima da duração',rejected,true);
check('Temporada sem jogos: todos zerados',standings163(people,rounds,2027).every(p=>!p.j&&!p.pts&&!p.g&&!p.a),true);
console.log(JSON.stringify({checks:n,passed:n-failed,failed,report}));
'''
with tempfile.TemporaryDirectory() as tmp:
    path=pathlib.Path(tmp)/'audit.js';path.write_text(source)
    res=subprocess.run(['node',str(path)],capture_output=True,text=True,timeout=30)
    if res.returncode:sys.exit(res.stderr)
r=json.loads(res.stdout); r['build']=archive.name;r['sha256']=hashlib.sha256(archive.read_bytes()).hexdigest();r['scope']='Motor extraído do ZIP, execução local sem rede. Não valida autenticação, regras reais do Firestore ou publicação.'
(base/'RELATORIO_MOTOR.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(f"{r['passed']}/{r['checks']} verificações aprovadas; {r['failed']} divergências.")
for x in r['report']:
    if not x['ok']:print(x)
sys.exit(bool(r['failed']))

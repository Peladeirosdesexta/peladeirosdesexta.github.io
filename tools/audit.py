#!/usr/bin/env python3
"""Extract and test actual functions from the published HTML. No Firestore credentials or writes."""
from pathlib import Path
import sys, subprocess, re, tempfile, json, hashlib
p=Path(sys.argv[1] if len(sys.argv)>1 else 'index.html')
s=p.read_text(encoding='utf-8')
def part(a,b):
 start=s.index(a);return s[start:s.index(b,start)]
def line(a):return next(l for l in s.splitlines() if l.startswith(a))
parts=[line('const norm157='),part('function calcularEquilibrio(gols, duracao) {',"if(typeof module!=='undefined')"),part('function zeroHistory(list){',"let zeroDate='all'"),part('const keys163=','function share163(g,r){'),line('function parseDemo175(data)'),part('function auditMotor196(){','// AION 2.17: read-only audit'),line('const HIST140='),line('const EXTRA2025='),line('const COUNTS145_2025='),line('const ARCHIVE235='),line('function archiveDates235()'),line('function archiveMatch235(date)'),line('function archiveSummary235()'),(p.parent/'dados.js').read_text(encoding='utf-8')]
# The source extraction reads the actual candidate, not a prebuilt copy of its functions.
version=re.search(r"auditReport196=\{schema:1,kind:'aion-audit-report',version:'([0-9.]+)'",s)
if not version: raise SystemExit('Versão do auditor não identificada no HTML')
runner='\n'.join(parts)+"\nconst candidateVersion="+json.dumps(version.group(1))+";\n"+r"""
async function runAionAudit(){
 const motor=auditMotor196(),performanceResults=[100,500,1000,2500].map(benchmark205).concat([1000,10000].map(variedBenchmark229)),backupTests=[];
 const test=async(label,fn)=>{let ok=false;try{ok=(await fn())===true;}catch(e){console.error(label,e.message);}backupTests.push({label,ok});};
 const {people,rounds}=variedFixture229(25),g={name:'Teste',day:'Sexta',format:'variable',duration:60,win:3,draw:1,loss:0};
 const mk=async(n,date)=>JSON.stringify(await sealBackup202({...backup199(g,people,rounds.slice(0,n)),exportedAt:date}));
 const a=await mk(1,'2026-12-16T10:00:00Z'),b=await mk(2,'2026-12-16T10:01:00Z'),c=await mk(3,'2026-12-16T10:02:00Z'),same=await mk(2,'2026-12-16T10:03:00Z');
 const make=(initial={})=>{const m=new Map(Object.entries(initial));return {getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};};
 const rot=(s,v,allowed)=>rotateBackup229(s,'g',v,openBackup202,allowed);
 await test('Primeira cópia íntegra sem versão anterior',async()=>{const s=make();return await rot(s,a)&&s.getItem('g')===a&&!s.getItem('g:previous');});
 await test('Segunda cópia preserva primeira',async()=>{const s=make({g:a});return await rot(s,b)&&s.getItem('g')===b&&s.getItem('g:previous')===a;});
 await test('Terceira cópia preserva segunda',async()=>{const s=make({g:b,'g:previous':a});return await rot(s,c)&&s.getItem('g:previous')===b;});
 await test('Conteúdo idêntico não roda histórico',async()=>{const s=make({g:b,'g:previous':a});return !(await rot(s,same))&&s.getItem('g')===b&&s.getItem('g:previous')===a;});
 await test('Cópia corrompida não sobrescreve',async()=>{const s=make({g:a});try{await rot(s,b.replace('Teste','Falha'));return false;}catch{return s.getItem('g')===a;}});
 await test('Cópia atual corrompida não destrói anterior válida',async()=>{const s=make({g:'invalid','g:previous':a});return await rot(s,b)&&s.getItem('g:previous')===a;});
 await test('Cópia antiga não substitui atual',async()=>{const s=make({g:b});try{await rot(s,a);return false;}catch{return s.getItem('g')===b;}});
 await test('Autorização revogada impede gravação',async()=>{const s=make({g:a});return !(await rot(s,b,()=>false))&&s.getItem('g')===a;});
 await test('Falta de espaço conserva última cópia',async()=>{const s=make({g:a});s.setItem=()=>{throw Error('quota')};try{await rot(s,b);return false;}catch{return s.getItem('g')===a;}});
 await test('Conflito concorrente impede sobrescrita',async()=>{const s=make({g:a});const verify=async raw=>{const v=await openBackup202(raw);if(raw===a)s.setItem('g',c);return v;};try{await rotateBackup229(s,'g',b,verify);return false;}catch{return s.getItem('g')===c;}});
 const snapshotTests=[];const check=(label,ok)=>snapshotTests.push({label,ok});const rows=BASE.jogadores;check('Snapshot: 23 jogadores únicos, posições únicas',rows.length===23&&new Set(rows.map(x=>x.nome)).size===23&&new Set(rows.map(x=>x.posicao)).size===23);check('Snapshot: invariantes de classificação',rows.every(x=>x.jogos===x.vitorias+x.empates+x.derrotas&&x.pontos===3*x.vitorias+x.empates&&x.participacoes===x.gols+x.assistencias));check('Snapshot: proveniência do XLSX',BASE.snapshot235.sha256===ARCHIVE235.sourceSha256&&BASE.snapshot235.lastRecordedDate===ARCHIVE235.sourceDate);const report={version:candidateVersion,motor,performance:performanceResults,backupTests,snapshotTests,history:historical205(),valueReconciliation:totalsHistory217(),individualReconciliation:archiveSummary235(),scope:'Node: funções extraídas do HTML; armazenamento simulado, SHA-256 real; sem acesso Firebase ou navegador real.'};console.log(JSON.stringify(report));if(motor.checks<444||motor.failed||performanceResults.some(x=>!x.ok)||backupTests.some(x=>!x.ok)||snapshotTests.some(x=>!x.ok))process.exitCode=1;
}
runAionAudit().catch(e=>{console.error(e);process.exitCode=1;});
"""
# Print fingerprints to distinguish the published input from the tested package.
print('AION version:', version.group(1), flush=True)
for source in (p, p.parent/'dados.js', Path(__file__)):
 print(f'SHA-256 {source.name}: {hashlib.sha256(source.read_bytes()).hexdigest()}', flush=True)
with tempfile.TemporaryDirectory() as td:
 for i,m in enumerate(re.finditer(r'<script[^>]*>(.*?)</script>',s,re.S)):
  if not m.group(1).strip():continue
  f=Path(td)/f'script{i}.mjs';f.write_text(m.group(1),encoding='utf-8');subprocess.run(['node','--check',str(f)],check=True)
 f=Path(td)/'audit.js';f.write_text(runner,encoding='utf-8');subprocess.run(['node','--check',str(f)],check=True);res=subprocess.run(['node',str(f)],capture_output=True,text=True)
 if res.stderr:sys.stderr.write(res.stderr)
 if not res.stdout:sys.exit(res.returncode or 1)
 report=json.loads(res.stdout);out=Path(sys.argv[2] if len(sys.argv)>2 else 'AION_RELATORIO_CI.json');out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(f"Motor: {report['motor']['passed']}/{report['motor']['checks']}; carga: {sum(x['checks'] for x in report['performance'])} comparações; relatório: {out}")
 sys.exit(res.returncode)

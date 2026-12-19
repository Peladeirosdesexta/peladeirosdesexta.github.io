#!/usr/bin/env python3
"""Extract and test actual functions from the published HTML. No Firestore credentials or writes."""
from pathlib import Path
import sys, subprocess, re, tempfile, json, hashlib
p=Path(sys.argv[1] if len(sys.argv)>1 else 'index.html')
s=p.read_text(encoding='utf-8')
# Explicit extraction of pure code from the actual HTML and dados.js.
# A missing marker fails the workflow; no missing dependency is replaced by a fake result.
def part(a,b):
    try:
        start=s.index(a)
        return s[start:s.index(b,start)]
    except ValueError:
        raise SystemExit(f"Auditor: trecho obrigatório não encontrado: {a} / {b}")
def line(a):
    lines=[l for l in s.splitlines() if l.lstrip().startswith(a)]
    if len(lines)!=1:
        raise SystemExit(f"Auditor: esperado um único trecho {a}; encontrados {len(lines)}")
    return lines[0]
version=re.search(r"auditReport196=\{schema:1,kind:'aion-audit-report',version:'([0-9.]+)'",s)
meta=re.search(r'<meta name="aion-version" content="([0-9.]+)"',s)
if not version or not meta or version.group(1)!=meta.group(1):
    raise SystemExit("Versão do auditor e do aplicativo não coincidem")
numeric=tuple(map(int,version.group(1).split('.')))
if numeric<(4,66):
    raise SystemExit("Este kit CI é compatível com AION 4.66 ou posterior com a mesma estrutura.")
minimum_checks=860 if numeric>=(4,67) else 849
parts=[
    line('const norm157='),
    part('function calcularEquilibrio(gols, duracao) {',"if(typeof module!=='undefined')"),
    part('function zeroHistory(list){',"let zeroDate='all'"),
    part('const keys163=','function share163(g,r){'),
    line('function parseDemo175(data)'),
    part('function auditMotor196(){','// AION 2.17: read-only audit'),
    # All archive inputs and presentation helpers exercised by motor checks.
    line('const p2raw='),
    line('const HIST2025='),
    line('const HIST140='),
    line('const EXTRA2025='),
    line('const COUNTS145_2025='),
    line('const ARCHIVE235='),
    line('const SNAP463='),
    line('const AUDIT2025='),
    line('const STABILITY464='),
    line('const PREVIOUS465='),
    part('function monthlyRows462(', 'function archiveMonthly462('),
    line('function marks464('),
    line('function rankRestore465('),
    line('function hgDates466('),
    line('function norm140('),
    line('function historicalLabel440('),
    line('function rankRows464('),
    line('function careerPairs464('),
    line('function careerKey('),
    line('function historicTop463('),
    line('function archiveZeroList463('),
    line('function movement400('),
    line('function attack465('),
    line('function historicMatch465('),
    line('function matchChart465('),
    line('function completeRows465('),
    part('function normalizarTempo137(', 'function baseTempo137('),
    line('function recoveredStats466('),
    line('function partnerSort466('),
    part('const esc=s=>',';const fields=')+';',
    line('function archiveDates235()'),
    line('function archiveMatch235(date)'),
    line('function archiveSummary235()'),
    (p.parent/'dados.js').read_text(encoding='utf-8'),
]
if numeric>=(4,67):
    parts.append(part('function personalArchive467(', 'function personalRecords467('))
runner='\n'.join(parts)+"\nconst candidateVersion="+json.dumps(version.group(1))+";\nconst minimumChecks="+str(minimum_checks)+";\n"+r"""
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
 const snapshotTests=[];const check=(label,ok)=>snapshotTests.push({label,ok});const rows=BASE.jogadores;check('Snapshot: 23 jogadores únicos, posições únicas',rows.length===23&&new Set(rows.map(x=>x.nome)).size===23&&new Set(rows.map(x=>x.posicao)).size===23);check('Snapshot: invariantes de classificação',rows.every(x=>x.jogos===x.vitorias+x.empates+x.derrotas&&x.pontos===3*x.vitorias+x.empates&&x.participacoes===x.gols+x.assistencias));check('Snapshot: proveniência do XLSX',BASE.snapshot235.sha256===ARCHIVE235.sourceSha256&&BASE.snapshot235.lastRecordedDate===ARCHIVE235.sourceDate);const report={version:candidateVersion,motor,performance:performanceResults,backupTests,snapshotTests,history:historical205(),valueReconciliation:totalsHistory217(),individualReconciliation:archiveSummary235(),scope:'Node: funções extraídas do HTML; armazenamento simulado, SHA-256 real; sem acesso Firebase ou navegador real.'};console.log(JSON.stringify(report));if(motor.checks<minimumChecks||motor.failed||performanceResults.some(x=>!x.ok)||backupTests.some(x=>!x.ok)||snapshotTests.some(x=>!x.ok))process.exitCode=1;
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
 report=json.loads(res.stdout);report['fingerprints']={source.name:hashlib.sha256(source.read_bytes()).hexdigest() for source in (p,p.parent/'dados.js',Path(__file__))};report['nodeVersion']=subprocess.check_output(['node','--version'],text=True).strip();report['minimumMotorChecks']=minimum_checks;out=Path(sys.argv[2] if len(sys.argv)>2 else 'AION_RELATORIO_CI.json');out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(f"Motor: {report['motor']['passed']}/{report['motor']['checks']}; carga: {sum(x['checks'] for x in report['performance'])} comparações; relatório: {out}")
 sys.exit(res.returncode)

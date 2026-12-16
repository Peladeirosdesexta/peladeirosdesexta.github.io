from base_navegador import *
# Adapt test fixture to serve roles from per-group state, and make transaction writes atomic in the simulated server.
stub=stub.replace("let store=new Map();", "let store=new Map();store.set('groups/g',{owner:'u1'});store.set('groups/h',{owner:'u2'});store.set('groups/g/members/u1',{uid:'u1',name:'Criador',role:'admin'});store.set('groups/g/members/u2',{uid:'u2',name:'Nicolas',role:'player'});store.set('groups/g/members/u3',{uid:'u3',name:'Chico',role:'player'});store.set('groups/h/members/u1',{uid:'u1',name:'Visitante',role:'player'});")
stub=stub.replace("[snap('u1',{uid:'u1',name:'Criador',role:'admin'})]", "[...store].filter(([key])=>key.startsWith(k+'/')).map(([key,v])=>snap(key.split('/').at(-1),v))")
stub=stub.replace("set:(k,v)=>store.set(k,structuredClone(v))", "set:(k,v)=>store.set(k,structuredClone(v)),update:(k,v)=>store.set(k,{...store.get(k),...v})")
stub=stub.replace('const refresh154=async()=>{}','const refresh154=async()=>detail154(c)')
stub=stub.replace("{name}));const g=", "{name,...(i===0?{linkedUid:'u3'}:{})}));const g=")
html='<html><body><nav id="nav38">'+''.join(f'<button data-page="{p}" onclick="go()">{p}</button>' for p in ['home','rank','matches','monthly','top5','players','highlights','records','zero','parcerias','warm'])+'</nav><section id="groupDetail154" hidden></section><div id="groupForm154"></div><details id="profile169"><summary>Meu perfil</summary><div id="profileFields169"></div></details><script>'+helpers+'\n'+zero+'\n'+stub+'\n'+nav+'\n'+engine+'\n'+detail+'\n'+profile+'\nwindow.test.show("g");</script></body></html>'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('AION_CHROMIUM') or None,args=['--no-sandbox']);page=b.new_page();page.set_default_timeout(3000);err=[];page.on('pageerror',lambda e:err.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content(html)
 page.wait_for_selector('#admins193 summary');assert not page.locator('#admins193').get_attribute('open');page.locator('#admins193 summary').click();assert page.locator('#admins193 [data-role163]').count()==2
 assert 'Chico' in page.locator('#admins193').inner_text();assert 'Nicolas' in page.locator('#admins193').inner_text();assert page.locator('[data-role163="u1"]').count()==0
 page.locator('[data-role163="u2"]').click();page.wait_for_function('test.store.get("groups/g/members/u2").role==="admin"');page.wait_for_selector('#admins193 [data-role163="u2"]');assert page.locator('[data-role163="u2"]').inner_text()=='Retirar poderes';assert page.locator('#newOwner184 option').count()==2
 page.locator('[data-role163="u2"]').click();page.wait_for_function('test.store.get("groups/g/members/u2").role==="player"');assert page.locator('[data-role163="u2"]').inner_text()=='Tornar administrador'
 page.locator('[data-role163="u3"]').click();page.wait_for_function('test.store.get("groups/g/members/u3").role==="admin"');assert page.locator('[data-role163="u3"]').inner_text()=='Retirar poderes';
 # Stale role rejected; ownership cannot be changed by this function.
 assert page.evaluate('async()=>{try{await changeRole193(c,g,"u3","player");return false}catch(e){return true}}')
 assert page.evaluate('async()=>{try{await changeRole193(c,g,"u1","admin");return false}catch(e){return true}}')
 # Nonowner has no delegation panel and function rejects writes to other group.
 page.evaluate('test.show("h")');page.wait_for_selector('#homeTiles169');assert page.locator('#admins193').count()==0
 assert page.evaluate('async()=>{try{await changeRole193(c,g2,"u2","player");return false}catch(e){return true}}')
 page.evaluate('()=>{store.delete("groups/g/members/u2");store.delete("groups/g/members/u3");return test.show("g")}');page.wait_for_selector('#admins193 summary');page.locator('#admins193 summary').click();assert 'Nenhuma outra conta' in page.locator('#admins193').inner_text();assert page.locator('[data-role163]').count()==0
 assert not err,err;assert not page.evaluate('test.errors');print('PASS: owner delegation, linked/unlinked accounts, revoke, stale role, no self demotion, player cannot delegate, empty state.');b.close()

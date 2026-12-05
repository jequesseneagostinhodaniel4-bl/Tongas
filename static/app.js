let token=localStorage.getItem('tongas_token')||'', me=null, products=[], cart=[];
const $=id=>document.getElementById(id);
const api=(p,opt={})=>fetch(p,{...opt,headers:{'Content-Type':'application/json','Authorization':'Bearer '+token,...(opt.headers||{})}}).then(r=>r.json().then(j=>{if(!r.ok) throw new Error(j.detail||'Erro');return j}));
function show(v){
  document.querySelectorAll('.view').forEach(e=>{ e.classList.add('hidden'); e.style.display='none'; });
  const el=$('view-'+v); if(el){ el.classList.remove('hidden'); el.style.display='block'; }
}
function nav(){document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{show(b.dataset.view); if(b.dataset.view==='dash') loadDash(); if(b.dataset.view==='vendas') loadFin(); if(b.dataset.view==='produtos') loadProdAdmin(); if(b.dataset.view==='pessoas') loadPessoas(); if(b.dataset.view==='meus') loadMeus(); if(b.dataset.view==='painel') loadPainel(); if(b.dataset.view==='fornecedores') loadForn();})}
function aplicarPermissoes(){
  const isAdmin=me.is_admin, isFunc=me.tipo==='Funcionário';
  document.querySelectorAll('.admin').forEach(e=>e.style.display=isAdmin?'':'none');
  document.querySelectorAll('.staff').forEach(e=>e.style.display=(isAdmin||isFunc)?'':'none');
  document.querySelectorAll('.nav-cliente').forEach(e=>e.style.display='');
}
// TEMA PRETO / BRANCO - funciona nos 2 botões, com e sem login
function aplicarTemaVisual(tema){
  document.body.dataset.tema=tema;
  const txt=tema==='branco'?'☀️ Branco':'🌙 Escuro';
  if($('btnTemaTop')) $('btnTemaTop').textContent=txt;
  if($('btnTema')) $('btnTema').textContent=txt;
  localStorage.setItem('tongas_tema',tema);
}
async function trocarTema(){
  const novo=document.body.dataset.tema==='branco'?'preto':'branco';
  aplicarTemaVisual(novo);
  if(me){ try{ await api('/api/tema?tema='+novo,{method:'POST'}); }catch(e){} }
}
if($('btnTemaTop')) $('btnTemaTop').onclick=trocarTema;
if($('btnTema')) $('btnTema').onclick=trocarTema;
(function(){ const s=localStorage.getItem('tongas_tema'); if(s) aplicarTemaVisual(s); })();

// 3 TELAS: 1 Login / 2 Boas-vindas com nome / 3 Sistema
async function loadMe(){
  if(!token){
    if($('auth')){ $('auth').classList.remove('hidden'); $('auth').style.display='flex'; }
    if($('nav')) $('nav').style.display='none';
    if($('telaBoasVindas')) $('telaBoasVindas').style.display='none';
    document.body.classList.remove('logado');
    return;
  }
  try{
    me=await api('/api/me');
    document.body.classList.add('logado');
    if($('auth')){ $('auth').classList.add('hidden'); $('auth').style.display='none'; }
    if($('nav')) $('nav').style.display='none';
    if($('btnLogout')) $('btnLogout').classList.remove('hidden');
    if(me.tema) aplicarTemaVisual(me.tema);
    aplicarPermissoes();
    // TELA 2 - só boas-vindas, esconde tudo
    document.querySelectorAll('.view').forEach(e=>{ e.classList.add('hidden'); e.style.display='none'; });
    if($('telaBoasVindas')){ $('telaBoasVindas').classList.remove('hidden'); $('telaBoasVindas').style.display='flex'; }
    if($('boasNome')) $('boasNome').textContent=`Bem-vindo(a), ${me.nome}! 🍔`;
    if($('boasFoto')){
      if(me.foto){ $('boasFoto').src=me.foto; $('boasFoto').style.display='block'; }
      else $('boasFoto').style.display='none';
    }
    if($('perfilInfo')) $('perfilInfo').innerHTML=`<p><b>${me.nome}</b> - ${me.telefone} - ${me.tipo} - ${me.bairro}</p>`;
    if(me.foto && $('perfilFoto')){ $('perfilFoto').src=me.foto; $('perfilFoto').style.display='block'; }
    if($('pFoto') && me.foto) $('pFoto').value=me.foto;
    loadProducts();
  }catch(e){ token=''; localStorage.removeItem('tongas_token'); document.body.classList.remove('logado'); if($('auth')){ $('auth').classList.remove('hidden'); $('auth').style.display='flex'; } if($('nav')) $('nav').style.display='none'; if($('telaBoasVindas')) $('telaBoasVindas').style.display='none'; }
}
if($('btnEntrarSistema')) $('btnEntrarSistema').onclick=()=>{
  if($('telaBoasVindas')){ $('telaBoasVindas').classList.add('hidden'); $('telaBoasVindas').style.display='none'; }
  if($('nav')){ $('nav').classList.remove('hidden'); $('nav').style.display='flex'; }
  show('menu');
};
if($('btnSairBoas')) $('btnSairBoas').onclick=()=>{ token=''; localStorage.removeItem('tongas_token'); location.reload(); };

// FOTOS CERTAS + MANUAL
const FOTO_FALLBACK={"Água":"https://images.unsplash.com/photo-1548839140-29a749e1cf4d?w=600","Batatas Fritas":"https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=600","Batatas":"https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=600","Bolo":"https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600","Bolo de Chocolate":"https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600","Batido":"https://images.unsplash.com/photo-1553787499-6f9133860278?w=600","Batido Pulso Runner":"https://images.unsplash.com/photo-1553787499-6f9133860278?w=600","Sumo Cappy":"https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=600","Sumo":"https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=600","Sumo Natural":"https://images.unsplash.com/photo-1613478223719-2ab802602423?w=600","Hambúrguer":"https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600","Coca-Cola Lata":"https://images.unsplash.com/photo-1554866585-cd94860890b7?w=600","Prego":"https://images.unsplash.com/photo-1521390188846-e2a3a97453a0?w=600","Sanduíche / Sando":"https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=600","Sando":"https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=600","Frango":"https://images.unsplash.com/photo-1569058242253-92a9c755a0ec?w=600","Frango Assado":"https://images.unsplash.com/photo-1598103442097-8b74394b95c6?w=600","Pizza":"https://images.unsplash.com/photo-1513104890138-7c749659a591?w=600","Cachorro":"https://images.unsplash.com/photo-1612392062631-94dd858cba88?w=600","Churrasco":"https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=600"};
function fotoFix(p){ if(p.foto) return p.foto; for(const k of Object.keys(FOTO_FALLBACK).sort((a,b)=>b.length-a.length)){ if(p.nome.toLowerCase().includes(k.toLowerCase())) return FOTO_FALLBACK[k]; } return "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600"; }
async function loadProducts(){ try{ products=await api('/api/products'); }catch(e){ return; } const q=(($('busca')&&$('busca').value)||'').toLowerCase(); if(!$('grid')) return; $('grid').innerHTML=products.filter(p=>p.nome.toLowerCase().includes(q)).map(p=>`<div class="prod"><img src="${fotoFix(p)}" onerror="this.onerror=null;this.src='https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600'"><h3>${p.nome}</h3><p>${p.categoria}</p><p class="price">${p.preco} MT</p><button onclick="addCart(${p.id})" ${!p.disponivel?'disabled':''}>Adicionar</button></div>`).join(''); }
function addCart(id){ const p=products.find(x=>x.id===id); const ex=cart.find(x=>x.produto_id===id); if(ex) ex.qtd++; else cart.push({produto_id:id,qtd:1}); renderCart(); alert(p.nome+' adicionado'); }
function renderCart(){ if(!$('cartCount')) return; $('cartCount').textContent=cart.reduce((s,x)=>s+x.qtd,0); if(!$('cartList')) return; let tot=0; $('cartList').innerHTML=cart.map((it,i)=>{const p=products.find(x=>x.id===it.produto_id); if(!p) return ''; tot+=p.preco*it.qtd; return `<p>${p.nome} x ${it.qtd} = ${p.preco*it.qtd} MT <button onclick="cart.splice(${i},1);renderCart()">Remover</button></p>`}).join('')||'<p>Carrinho vazio</p>'; if($('cartTotal')) $('cartTotal').innerHTML=`<b>Total: ${tot} MT</b>`; }
if($('busca')) $('busca').oninput=loadProducts;
if($('tabEntrar')){ $('tabEntrar').onclick=()=>{ $('tabEntrar').classList.add('active'); $('tabCriar').classList.remove('active'); $('formEntrar').classList.remove('hidden'); $('formCriar').classList.add('hidden'); }; $('tabCriar').onclick=()=>{ $('tabCriar').classList.add('active'); $('tabEntrar').classList.remove('active'); $('formCriar').classList.remove('hidden'); $('formEntrar').classList.add('hidden'); }; const hoje=new Date(); const meses=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro']; if($('authData')) $('authData').textContent=hoje.getDate()+' de '+meses[hoje.getMonth()]+' de '+hoje.getFullYear(); }
if($('btnVerSenha')) $('btnVerSenha').onclick=()=>{ const i=$('aSenha'); i.type=i.type==='password'?'text':'password'; $('btnVerSenha').textContent=i.type==='password'?'Ver':'Esconder'; };
if($('btnVerSenha2')) $('btnVerSenha2').onclick=()=>{ const i=$('aSenha2'); i.type=i.type==='password'?'text':'password'; $('btnVerSenha2').textContent=i.type==='password'?'Ver':'Esconder'; };
if($('btnLogout')) $('btnLogout').onclick=()=>{token='';localStorage.removeItem('tongas_token');location.reload()};
if($('btnLogin')) $('btnLogin').onclick=async()=>{ if(!$('aTel').value||!$('aSenha').value){ $('authMsg').textContent='Mete número + senha.'; return; } try{ const r=await api('/api/login',{method:'POST',body:JSON.stringify({telefone:$('aTel').value,password:$('aSenha').value})}); token=r.token; localStorage.setItem('tongas_token',token); loadMe(); }catch(e){ $('authMsg').textContent=e.message } };
if($('btnRegister')) $('btnRegister').onclick=async()=>{ const senhaCriar=$('aSenha2').value; const telCriar=$('aTel2').value; const msgEl=$('authMsg2'); if(!$('aNome').value||!telCriar||!senhaCriar){ msgEl.textContent='Preenche Nome, Número e Senha.'; return; } try{ const r=await api('/api/register',{method:'POST',body:JSON.stringify({nome:$('aNome').value,telefone:telCriar,email:$('aEmail').value,bairro:$('aBairro').value,tipo:$('aTipo').value,password:senhaCriar})}); token=r.token; localStorage.setItem('tongas_token',token); loadMe(); }catch(e){ msgEl.textContent=e.message; if(e.message.includes('Já tens conta')){ alert('Já tens conta! Vai para Entrar.'); $('tabEntrar').click(); } } };
if($('btnConfirmar')) $('btnConfirmar').onclick=async()=>{ if(!cart.length) return alert('Carrinho vazio'); try{ const r=await api('/api/pedidos',{method:'POST',body:JSON.stringify({itens:cart,pagamento:$('pagamento').value})}); if($('cartMsg')) $('cartMsg').textContent=r.msg; alert(r.msg); window.open('/api/recibo/venda/'+r.venda_id+'?token='+token,'_blank'); cart=[]; renderCart(); loadProducts(); }catch(e){ if($('cartMsg')) $('cartMsg').textContent=e.message } };
async function loadMeus(){ try{ const l=await api('/api/pedidos/meus'); $('meusList').innerHTML=l.map(x=>`<p>Pedido #${x.id} - ${x.itens} = ${x.total} MT - ${x.pagamento} - ${x.estado} - ${x.data} ✅ Confirmado</p>`).join('')||'<p>Sem pedidos</p>'; }catch(e){} }

// FOTO MANUAL - PRODUTO + PERFIL (galeria)
let fotoProdManual='';
if($('prFotoFile')) $('prFotoFile').onchange=(e)=>{ const f=e.target.files[0]; if(!f) return; const r=new FileReader(); r.onload=()=>{ fotoProdManual=r.result; if($('prFotoPreview')){ $('prFotoPreview').src=r.result; $('prFotoPreview').style.display='block'; } }; r.readAsDataURL(f); };
if($('pFotoFile')) $('pFotoFile').onchange=(e)=>{ const f=e.target.files[0]; if(!f) return; const r=new FileReader(); r.onload=()=>{ $('pFoto').value=r.result; if($('perfilFoto')){ $('perfilFoto').src=r.result; $('perfilFoto').style.display='block'; } }; r.readAsDataURL(f); };
if($('btnSalvarPerfil')) $('btnSalvarPerfil').onclick=async()=>{ try{ const r=await api('/api/me',{method:'PUT',body:JSON.stringify({nome:$('pNome').value,bairro:$('pBairro').value,email:$('pEmail').value,foto:$('pFoto').value})}); if($('perfilMsg')) $('perfilMsg').textContent=r.msg; loadMe(); }catch(e){ if($('perfilMsg')) $('perfilMsg').textContent=e.message } };
if($('btnTrocarSenha')) $('btnTrocarSenha').onclick=async()=>{ try{ const r=await api('/api/me/senha',{method:'POST',body:JSON.stringify({antiga:$('senhaAntiga').value,nova:$('senhaNova').value})}); if($('perfilMsg')) $('perfilMsg').textContent=r.msg; }catch(e){ if($('perfilMsg')) $('perfilMsg').textContent=e.message } };
async function loadDash(){ try{ const d=await api('/api/dashboard'); const total7=d.grafico.reduce((s,x)=>s+x.vendas,0); const avg=d.hoje.n?Math.round(d.hoje.vendas/d.hoje.n):0; if($('dbTotal')) $('dbTotal').textContent=total7+' MT'; if($('dbAvg')) $('dbAvg').textContent='Avg '+avg+' MT / pedido'; const meses=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']; if($('dbMonths')) $('dbMonths').innerHTML=meses.map((m,i)=>`<button class="chip-v">${m}</button>`).join(''); const maxQ=Math.max(...d.mais_vendidos.map(x=>x.qtd),1); const nomes=['Hambúrguer','Prego','Sando','Batatas Fritas','Sumo','Coca-Cola Lata']; if($('dbGauges')) $('dbGauges').innerHTML=nomes.map(n=>{ const f=d.mais_vendidos.find(x=>x.produto.includes(n.split(' ')[0]))||{qtd:0}; const pct=Math.round(f.qtd/maxQ*100); return `<div class="db-gauge"><div class="donut" style="--p:${pct}%"><span>${pct}%</span></div><p>${n}</p></div>`; }).join(''); if($('dbByBairro')) $('dbByBairro').innerHTML=d.mais_vendidos.slice(0,5).map(x=>`<div class="db-bar"><span style="width:70px">${x.produto}</span><div class="track"><div class="fill" style="width:${x.qtd/maxQ*100}%"></div></div><b>${x.qtd}</b></div>`).join('')||'<p>Sem dados</p>'; const h1=Math.round(total7*0.3),h2=Math.round(total7*0.45),h3=total7-h1-h2; if($('dbByHora')) $('dbByHora').innerHTML=`<div class="db-bar"><span style="width:70px">Morning</span><div class="track"><div class="fill y" style="width:30%"></div></div><b>${h1} MT</b></div><div class="db-bar"><span style="width:70px">Mid-Day</span><div class="track"><div class="fill y" style="width:45%"></div></div><b>${h2} MT</b></div><div class="db-bar"><span style="width:70px">Evening</span><div class="track"><div class="fill y" style="width:25%"></div></div><b>${h3} MT</b></div>`; if($('dbByPag')) $('dbByPag').innerHTML=Object.entries(d.por_pagamento||{}).map(([k,v])=>`<div class="db-bar"><span style="width:70px">${k}</span><div class="track"><div class="fill" style="width:50%"></div></div><b>${v} MT</b></div>`).join('')||'<p>Sem dados</p>'; if($('dbWeekBars')) $('dbWeekBars').innerHTML=`<div class="db-weekbars">${d.grafico.map(x=>`<div style="height:${Math.max(10,x.vendas/Math.max(...d.grafico.map(y=>y.vendas),1)*60)}px"></div>`).join('')}</div>`; if($('recentes')) $('recentes').innerHTML=d.recentes.map(x=>`<div class="db-row"><span>${x.data} • <b>${x.cliente}</b> • ${x.produto} x${x.qtd}</span><span><b>${x.total} MT</b> • <a href="/api/recibo/venda/${x.id}?token=${token}" target="_blank">Recibo</a></span></div>`).join('')||'<p>Sem vendas</p>'; const c=$('chart').getContext('2d'); c.clearRect(0,0,520,110); const max=Math.max(...d.grafico.map(x=>x.vendas),1); c.strokeStyle='#7a1f3d'; c.lineWidth=2; c.beginPath(); d.grafico.forEach((x,i)=>{ const px=20+i*70, py=95-(x.vendas/max*70); if(i===0) c.moveTo(px,py); else c.lineTo(px,py); }); c.stroke(); d.grafico.forEach((x,i)=>{ const px=20+i*70, py=95-(x.vendas/max*70); c.fillStyle='#7a1f3d'; c.beginPath(); c.arc(px,py,4,0,7); c.fill(); }); }catch(e){} }
async function loadFin(){ try{ const f=await api('/api/financeiro'); if($('finResumo')) $('finResumo').innerHTML=`<div style="display:flex;gap:10px;flex-wrap:wrap"><div style="background:#1f1f1f;padding:14px;border-radius:12px;flex:1">Entradas<br><b>${f.resumo.entradas} MT</b></div><div style="background:#1f1f1f;padding:14px;border-radius:12px;flex:1">Saídas<br><b>${f.resumo.saidas} MT</b></div><div style="background:#ff6a00;padding:14px;border-radius:12px;flex:1">Dívidas<br><b>${f.resumo.dividas} MT</b></div></div>`; if($('vendaForm')) $('vendaForm').innerHTML=products.map(p=>`<div class="venda-card"><img src="${fotoFix(p)}" onerror="this.src='https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400'"><div class="info"><b>${p.nome}</b><span>${p.preco} MT • Stock: ${p.stock}</span></div><button onclick="vender(${p.id})">Vender</button></div>`).join(''); if($('finDividas')){ const divs=f.vendas.filter(v=>v.estado==='Dívida'); $('finDividas').innerHTML=divs.length? divs.map(v=>`<div class="venda-card"><div class="info"><b>${v.cliente}</b><span>${v.produto} • ${v.total} MT</span></div><button onclick="pagarDivida(${v.id})">Pagar</button></div>`).join('') : '<p class="muted">Sem dívidas ✅</p>'; } }catch(e){} }
async function pagarDivida(id){ if(!confirm('Marcar esta dívida como Paga?')) return; await api('/api/vendas/'+id+'/pagar',{method:'POST'}); alert('Dívida paga!'); loadFin(); }
async function vender(id){ const cliente=prompt('Nome cliente','Cliente Balcão'); const tel=prompt('Telemovel',''); const pago=prompt('Valor pago',''); try{ const r=await api('/api/vendas',{method:'POST',body:JSON.stringify({produto_id:id,qtd:1,cliente:cliente||'Cliente Balcão',cliente_tel:tel||'',pagamento:'Dinheiro',valor_pago:parseFloat(pago||0)})}); alert('Venda OK: '+r.total+' MT'); window.open('/api/recibo/venda/'+r.venda_id+'?token='+token,'_blank'); loadProducts(); loadFin(); }catch(e){ alert(e.message)} }
if($('btnDespesa')) $('btnDespesa').onclick=async()=>{ await api('/api/despesas',{method:'POST',body:JSON.stringify({descricao:$('dDesc').value,valor:parseFloat($('dValor').value||0)})}); alert('Despesa guardada'); loadFin(); };
if($('btnAddProd')) $('btnAddProd').onclick=async()=>{ const fotoFinal=fotoProdManual||$('prFoto').value||''; await api('/api/products',{method:'POST',body:JSON.stringify({nome:$('prNome').value,categoria:$('prCat').value||'Comida',preco:parseFloat($('prPreco').value||0),custo:parseFloat($('prCusto').value||0),stock:parseInt($('prStock').value||0),foto:fotoFinal})}); alert('Produto criado!'); fotoProdManual=''; if($('prFotoPreview')) $('prFotoPreview').style.display='none'; if($('prFoto')) $('prFoto').value=''; loadProducts(); loadProdAdmin(); };
async function loadProdAdmin(){ if(!$('prodAdmin')) return; $('prodAdmin').innerHTML=products.map(p=>`<div class="prod-admin"><img src="${fotoFix(p)}"><div style="flex:1;min-width:140px"><b>${p.nome}</b><br><span class="muted">${p.preco} MT • Stock ${p.stock}</span></div><input id="preco-${p.id}" type="number" placeholder="Novo preço"><button onclick="mudarPreco(${p.id})">Preço</button><input id="stock-${p.id}" type="number" placeholder="+ Stock"><button onclick="addStock(${p.id})">+ Stock</button><button onclick="delProd(${p.id})" style="background:#333">Apagar</button></div>`).join(''); }
async function mudarPreco(id){ const v=parseFloat($('preco-'+id).value); if(!v) return alert('Mete novo preço'); const r=await api('/api/products/'+id+'/preco',{method:'POST',body:JSON.stringify({preco:v})}); alert(r.msg); loadProducts(); loadProdAdmin(); }
async function addStock(id){ const v=parseInt($('stock-'+id).value||0); if(!v) return alert('Mete quantidade'); await api('/api/products/'+id+'/stock',{method:'POST',body:JSON.stringify({qtd:v})}); alert('Stock atualizado'); loadProducts(); loadProdAdmin(); }
async function delProd(id){ if(confirm('Apagar produto?')){ await api('/api/products/'+id,{method:'DELETE'}); loadProducts(); loadProdAdmin(); } }
async function loadPessoas(){ try{ const l=await api('/api/pessoas'); $('pessoasList').innerHTML=l.map(x=>`<p>${x.nome} (${x.telefone}) - ${x.tipo} - ${x.active?'Ativo ✅':'Demitido / Bloqueado ❌'} <button onclick="demitir(${x.id})">Demitir</button> <button onclick="reativar(${x.id})">Reativar</button></p>`).join(''); }catch(e){} }
async function demitir(id){ if(!confirm('Demitir esta pessoa? Ela não vai conseguir entrar.')) return; const r=await api('/api/pessoas/'+id+'/demitir',{method:'POST'}); alert(r.msg); loadPessoas(); }
async function reativar(id){ await api('/api/pessoas/'+id+'/reativar',{method:'POST'}); alert('Reativado'); loadPessoas(); }
async function loadPainel(){ try{ const h=await api('/api/historico'); if($('histVendas')) $('histVendas').innerHTML=h.vendas.map(v=>`<p>${v.data} - ${v.cliente} - ${v.produto} x${v.qtd} = ${v.total} MT - ${v.pagamento} - ${v.estado} - Vendedor: ${v.vendedor}</p>`).join('')||'<p>Sem vendas</p>'; if($('histPedidos')) $('histPedidos').innerHTML=h.pedidos.map(p=>`<p>Pedido #${p.id} - ${p.data} - ${p.cliente} - ${p.itens} = ${p.total} MT</p>`).join('')||'<p>Sem pedidos</p>'; if($('histCompras')) $('histCompras').innerHTML=(h.compras||[]).map(c=>`<p>${c.data} - Comprou ${c.qtd}x ${c.produto} de ${c.fornecedor} = ${c.total} MT</p>`).join('')||'<p>Sem compras</p>'; if($('histLogs')) $('histLogs').innerHTML=h.logs.map(l=>`<p>${l.data} - ${l.quem} (${l.tipo}) - ${l.acao} - ${l.detalhe}</p>`).join(''); }catch(e){} }
if($('btnLimparHist')) $('btnLimparHist').onclick=async()=>{ if(!confirm('Limpar TODA história? Vendas, Pedidos, Compras, Logs vão apagar.')) return; await api('/api/historico/limpar',{method:'POST'}); alert('História limpa!'); loadPainel(); };
if($('btnAddForn')) $('btnAddForn').onclick=async()=>{ await api('/api/fornecedores',{method:'POST',body:JSON.stringify({nome:$('fNome').value,telefone:$('fTel').value,produto:$('fProd').value,preco_compra:parseFloat($('fPreco').value||0)})}); alert('Fornecedor adicionado'); loadForn(); };
async function loadForn(){ try{ const l=await api('/api/fornecedores'); $('fornList').innerHTML=l.map(x=>`<p>${x.nome} - ${x.telefone} - Fornece: ${x.produto} - ${x.preco_compra} MT <button onclick="delForn(${x.id})">Apagar</button></p>`).join('')||'<p>Sem fornecedores</p>'; }catch(e){} }
async function delForn(id){ await api('/api/fornecedores/'+id,{method:'DELETE'}); loadForn(); }
if($('btnAddCompra')) $('btnAddCompra').onclick=async()=>{ const forn=$('cForn').value, prod=$('cProd').value, qtd=parseInt($('cQtd').value||0), val=parseFloat($('cValor').value||0); if(!forn||!prod||!qtd) return alert('Preenche Fornecedor, Produto e Quantidade'); const r=await api('/api/compras',{method:'POST',body:JSON.stringify({fornecedor:forn,produto:prod,qtd:qtd,valor_total:val})}); alert(r.msg||'Compra registada'); loadProducts(); loadPainel(); };
if($('btnFecho')) $('btnFecho').onclick=async()=>{ try{ const r=await api('/api/fecho-diario',{method:'POST'}); if($('fechoResult')) $('fechoResult').innerHTML=`<p>Fecho ${r.data}: Vendas ${r.vendas_total} MT, Pedidos ${r.n_pedidos}, Despesas ${r.despesas_total} MT, Resultado ${r.resultado} MT</p>`; }catch(e){ alert(e.message)} };
if($('btnExcel')) $('btnExcel').onclick=()=>{ window.open('/api/export/excel?token='+token) };
nav(); loadMe(); renderCart();

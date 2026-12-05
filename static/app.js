let token=localStorage.getItem('tongas_token')||'', me=null, products=[], cart=[];
const $=id=>document.getElementById(id);
const api=(p,opt={})=>fetch(p,{...opt,headers:{'Content-Type':'application/json','Authorization':'Bearer '+token,...(opt.headers||{})}}).then(r=>r.json().then(j=>{if(!r.ok) throw new Error(j.detail||'Erro');return j}));
function show(v){document.querySelectorAll('.view').forEach(e=>e.classList.add('hidden')); $('view-'+v).classList.remove('hidden');}
function nav(){document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{show(b.dataset.view); if(b.dataset.view==='dash') loadDash(); if(b.dataset.view==='vendas') loadFin(); if(b.dataset.view==='produtos') loadProdAdmin(); if(b.dataset.view==='pessoas') loadPessoas(); if(b.dataset.view==='meus') loadMeus();})}
async function loadMe(){
 if(!token) return;
 try{ me=await api('/api/me'); $('auth').classList.add('hidden'); $('nav').classList.remove('hidden'); $('btnLogout').classList.remove('hidden');
 document.body.dataset.tema=me.tema||'preto'; $('btnTema').textContent=me.tema==='branco'?'Tema Preto':'Tema Branco';
 document.querySelectorAll('.staff').forEach(e=>e.style.display=(me.is_admin||me.tipo==='Funcionário')?'':'none');
 document.querySelectorAll('.admin').forEach(e=>e.style.display=me.is_admin?'':'none');
 $('perfilInfo').innerHTML=`<p>${me.nome} - ${me.telefone} - ${me.tipo} - ${me.bairro}</p>`;
 show('menu'); loadProducts(); }catch(e){ token=''; localStorage.removeItem('tongas_token'); }
}
const FOTO_FALLBACK = {
  "Água": "https://images.unsplash.com/photo-1548839140-29a749e1cf4d?w=400",
  "Batatas Fritas": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=400",
  "Batido Pulso Runner": "https://images.unsplash.com/photo-1553787499-6f9133860278?w=400",
  "Sumo Cappy": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=400",
  "Hambúrguer": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400",
  "Coca-Cola Lata": "https://images.unsplash.com/photo-1554866585-cd94860890b7?w=400",
  "Sumo Natural": "https://images.unsplash.com/photo-1613478223719-2ab802602423?w=400",
  "Prego": "https://images.unsplash.com/photo-1521390188846-e2a3a97453a0?w=400",
  "Sanduíche / Sando": "https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=400",
  "Sumo": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=400"
};
function fotoFix(p){
  if(!p.foto || p.foto.includes("/static/img/")) return FOTO_FALLBACK[p.nome] || "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400";
  return p.foto;
}
async function loadProducts(){
 products=await api('/api/products'); const q=($('busca').value||'').toLowerCase();
 $('grid').innerHTML=products.filter(p=>p.nome.toLowerCase().includes(q)).map(p=>{
   const foto = fotoFix(p);
   return `<div class="prod"><img src="${foto}" onerror="this.onerror=null;this.src='https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400'"><h3>${p.nome}</h3><p>${p.categoria} | Stock: ${p.stock} ${p.stock<=p.stock_minimo?' - A ACABAR':''}</p><p class="price">${p.preco} MT</p><button onclick="addCart(${p.id})" ${!p.disponivel||p.stock<=0?'disabled':''}>${p.disponivel&&p.stock>0?'Adicionar':'Indisponível'}</button></div>`
 }).join('');
}
function addCart(id){ const p=products.find(x=>x.id===id); const ex=cart.find(x=>x.produto_id===id); if(ex) ex.qtd++; else cart.push({produto_id:id,qtd:1}); renderCart(); alert(p.nome+' adicionado'); }
function renderCart(){ $('cartCount').textContent=cart.reduce((s,x)=>s+x.qtd,0); let tot=0; $('cartList').innerHTML=cart.map((it,i)=>{const p=products.find(x=>x.id===it.produto_id); tot+=p.preco*it.qtd; return `<p>${p.nome} x ${it.qtd} = ${p.preco*it.qtd} MT <button onclick="cart.splice(${i},1);renderCart()">Remover</button></p>`}).join('')||'<p>Carrinho vazio</p>'; $('cartTotal').innerHTML=`<b>Total: ${tot} MT</b>`; }
$('busca').oninput=loadProducts;
$('btnTema').onclick=async()=>{ if(!me) return; const novo=document.body.dataset.tema==='branco'?'preto':'branco'; await api('/api/tema?tema='+novo,{method:'POST'}); document.body.dataset.tema=novo; $('btnTema').textContent=novo==='branco'?'Tema Preto':'Tema Branco'; };
$('btnLogout').onclick=()=>{token='';localStorage.removeItem('tongas_token');location.reload()};
$('btnLogin').onclick=async()=>{
  if(!$('aTel').value || !$('aSenha').value){ $('authMsg').textContent='Para entrar só precisas de número + senha.'; return; }
  try{ const r=await api('/api/login',{method:'POST',body:JSON.stringify({telefone:$('aTel').value,password:$('aSenha').value})}); token=r.token; localStorage.setItem('tongas_token',token); loadMe(); }catch(e){ $('authMsg').textContent=e.message }
};
$('btnRegister').onclick=async()=>{
  if(!$('aNome').value || !$('aTel').value || !$('aSenha').value){ $('authMsg').textContent='Preenche Nome, Telefone e Senha para criar conta.'; return; }
  try{
    const r=await api('/api/register',{method:'POST',body:JSON.stringify({nome:$('aNome').value,telefone:$('aTel').value,email:$('aEmail').value,bairro:$('aBairro').value,tipo:$('aTipo').value,password:$('aSenha').value})});
    token=r.token; localStorage.setItem('tongas_token',token); loadMe();
  }catch(e){
    $('authMsg').textContent=e.message;
    if(e.message.includes('Já tens conta')){ alert('Já tens conta! Só mete número + senha e clica Entrar.'); }
  }
};
$('btnConfirmar').onclick=async()=>{ if(!cart.length) return alert('Carrinho vazio'); try{ const r=await api('/api/pedidos',{method:'POST',body:JSON.stringify({itens:cart,pagamento:$('pagamento').value})}); $('cartMsg').textContent=r.msg; window.open('/api/recibo/venda/'+r.venda_id+'?token='+token,'_blank'); cart=[]; renderCart(); loadProducts(); }catch(e){ $('cartMsg').textContent=e.message } };
async function loadMeus(){ try{ const l=await api('/api/pedidos/meus'); $('meusList').innerHTML=l.map(x=>`<p>Pedido #${x.id} - ${x.itens} = ${x.total} MT - ${x.pagamento} - ${x.estado} - ${x.data}</p>`).join('')||'<p>Sem pedidos</p>'; }catch(e){} }
$('btnSalvarPerfil').onclick=async()=>{ const r=await api('/api/me',{method:'PUT',body:JSON.stringify({nome:$('pNome').value,bairro:$('pBairro').value,email:$('pEmail').value})}); $('perfilMsg').textContent=r.msg; loadMe(); };
$('btnTrocarSenha').onclick=async()=>{ try{ const r=await api('/api/me/senha',{method:'POST',body:JSON.stringify({antiga:$('senhaAntiga').value,nova:$('senhaNova').value})}); $('perfilMsg').textContent=r.msg; }catch(e){ $('perfilMsg').textContent=e.message } };
async function loadDash(){ try{ const d=await api('/api/dashboard'); $('dashCards').innerHTML=`<div>Vendas Hoje<br><b>${d.hoje.vendas} MT</b></div><div>Pedidos Hoje<br><b>${d.hoje.n}</b></div><div>Produtos<br><b>${d.totais.produtos}</b></div><div>Indisponíveis<br><b>${d.totais.indisponiveis}</b></div><div>Funcionários<br><b>${d.totais.funcionarios}</b></div><div>Lucro Líquido<br><b>${d.totais.lucro_liquido} MT</b></div><div>Dívidas<br><b>${d.totais.dividas} MT</b></div>`; $('maisVendidos').innerHTML=d.mais_vendidos.map(x=>`<p>${x.produto} - ${x.qtd}</p>`).join(''); $('recentes').innerHTML=d.recentes.map(x=>`<p>${x.data} - ${x.cliente} - ${x.produto} x${x.qtd} = ${x.total} MT (${x.pagamento}/${x.estado}) <a href="/api/recibo/venda/${x.id}?token=${token}" target="_blank">Imprimir Recibo</a></p>`).join(''); $('alertas').innerHTML=d.alertas.map(x=>`<p>${x}</p>`).join('')||'<p>Sem alertas</p>'; const c=$('chart').getContext('2d'); c.clearRect(0,0,700,140); const max=Math.max(...d.grafico.map(x=>x.vendas),1); d.grafico.forEach((x,i)=>{c.fillStyle='#ff6a00'; c.fillRect(i*90+10,110-(x.vendas/max*90),40,x.vendas/max*90); c.fillStyle=document.body.dataset.tema==='branco'?'#111':'#fff'; c.fillText(x.label,i*90+10,125);}); }catch(e){} }
async function loadFin(){ try{ const f=await api('/api/financeiro'); $('finResumo').innerHTML=`Entradas: ${f.resumo.entradas} MT | Saídas: ${f.resumo.saidas} MT | Dívidas: ${f.resumo.dividas} MT`; $('vendaForm').innerHTML=products.map(p=>`<p>${p.nome} - ${p.preco} MT (Stock ${p.stock}) <button onclick="vender(${p.id})">Vender 1</button></p>`).join(''); }catch(e){} }
async function vender(id){ const cliente=prompt('Nome cliente','Cliente Balcão'); const tel=prompt('Telemovel cliente',''); const pago=prompt('Valor pago (MT) - deixa vazio = total',''); try{ const r=await api('/api/vendas',{method:'POST',body:JSON.stringify({produto_id:id,qtd:1,cliente:cliente||'Cliente Balcão',cliente_tel:tel||'',pagamento:'Dinheiro',valor_pago:parseFloat(pago||0)})}); alert('Venda OK: '+r.total+' MT'); window.open('/api/recibo/venda/'+r.venda_id+'?token='+token,'_blank'); loadProducts(); loadFin(); }catch(e){ alert(e.message)} }
$('btnDespesa').onclick=async()=>{ await api('/api/despesas',{method:'POST',body:JSON.stringify({descricao:$('dDesc').value,valor:parseFloat($('dValor').value||0)})}); alert('Despesa guardada'); loadFin(); };
$('btnAddProd').onclick=async()=>{ await api('/api/products',{method:'POST',body:JSON.stringify({nome:$('prNome').value,categoria:$('prCat').value||'Comida',preco:parseFloat($('prPreco').value||0),custo:parseFloat($('prCusto').value||0),stock:parseInt($('prStock').value||0),foto:$('prFoto').value})}); alert('Produto criado'); loadProducts(); loadProdAdmin(); };
async function loadProdAdmin(){ $('prodAdmin').innerHTML=products.map(p=>`<p>${p.nome} - ${p.preco} MT - Stock ${p.stock} <button onclick="delProd(${p.id})">Apagar</button></p>`).join(''); }
async function delProd(id){ if(confirm('Apagar produto?')){ await api('/api/products/'+id,{method:'DELETE'}); loadProducts(); loadProdAdmin(); } }
async function loadPessoas(){ try{ const l=await api('/api/pessoas'); $('pessoasList').innerHTML=l.map(x=>`<p>${x.nome} (${x.telefone}) - ${x.tipo} - ${x.active?'Ativo':'Suspenso'}</p>`).join(''); }catch(e){} }
$('btnFecho').onclick=async()=>{ try{ const r=await api('/api/fecho-diario',{method:'POST'}); $('fechoResult').innerHTML=`<p>Fecho ${r.data}: Vendas ${r.vendas_total} MT, Pedidos ${r.n_pedidos}, Despesas ${r.despesas_total} MT, Resultado ${r.resultado} MT</p>`; }catch(e){ alert(e.message)} };
$('btnExcel').onclick=()=>{ window.open('/api/export/excel?token='+token) };
nav(); loadMe(); renderCart();

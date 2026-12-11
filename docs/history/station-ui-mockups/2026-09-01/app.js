
const qs=s=>document.querySelector(s), qsa=s=>[...document.querySelectorAll(s)];
qsa('.nav').forEach(b=>b.addEventListener('click',()=>{
 qsa('.nav').forEach(x=>x.classList.remove('active')); b.classList.add('active');
 qsa('.view').forEach(v=>v.classList.remove('active')); qs('#'+b.dataset.view).classList.add('active');
}));
qsa('.folder[data-folder]').forEach(b=>b.addEventListener('click',()=>{
 qsa('.folder').forEach(x=>x.classList.remove('active')); b.classList.add('active');
 if(b.dataset.folder==='available'){qs('#inboxView').classList.add('hidden');qs('#transferView').classList.add('hidden');qs('#availableView').classList.remove('hidden');}
 else if(b.dataset.folder==='outbox'){qs('#inboxView').classList.add('hidden');qs('#availableView').classList.add('hidden');qs('#transferView').classList.remove('hidden');}
 else {qs('#availableView').classList.add('hidden');qs('#transferView').classList.add('hidden');qs('#inboxView').classList.remove('hidden');}
}));
qs('#transfersBtn').onclick=()=>{qs('#inboxView').classList.add('hidden');qs('#availableView').classList.add('hidden');qs('#transferView').classList.remove('hidden');};
qsa('.seg').forEach(b=>b.onclick=()=>{
 qsa('.seg').forEach(x=>x.classList.remove('active'));b.classList.add('active');
 qs('#transferDirection').textContent=b.dataset.dir.toUpperCase();
 document.querySelector('.transfer-title').textContent=b.dataset.dir==='incoming'?'Charts update ← Partner Vessel':'Engine parts → Partner Vessel';
});
qs('#composeBtn').onclick=()=>qs('#composeModal').classList.remove('hidden');
qs('#emergencyBtn').onclick=()=>qs('#emergencyModal').classList.remove('hidden');
qsa('.modal .close').forEach(b=>b.onclick=()=>b.closest('.modal').classList.add('hidden'));
qsa('.modal').forEach(m=>m.addEventListener('click',e=>{if(e.target===m)m.classList.add('hidden')}));
qs('#unlockBtn').onclick=()=>alert('Prototype: account unlock would request Casey’s password.');
qsa('.message-row').forEach(r=>r.onclick=()=>{qsa('.message-row').forEach(x=>x.classList.remove('selected'));r.classList.add('selected')});

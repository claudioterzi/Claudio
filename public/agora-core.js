/* CORE ∞ — a bounded mission drafting and evidence desk. No automatic commands. */
(function () {
  'use strict';
  const modes = Object.freeze({
    eden: {label:'EDEN', criterion:'Una conclusione con fonti pubbliche datate, fatti separati dalle ipotesi e almeno una spiegazione alternativa.', step:'Selezionare un solo segnale e verificare fonte, popolazione, data e limiti.', risk:'Nessun profilo privato, accusa senza prove o certezza inventata.', question:'Verifica fonti pubbliche, controprove e limiti; indica una mossa reversibile.'},
    risorse: {label:'Risorse', criterion:'Una proposta con costi, domanda verificabile, margine ipotetico e criterio di arresto.', step:'Validare la domanda con una ricerca documentale e un test a costo minimo.', risk:'Nessuna spesa, investimento o promessa di rendimento automatica.', question:'Confronta domanda, costi, rischi e un test economico. Non promettere rendimenti.'},
    officina: {label:'Officina', criterion:'Un prototipo o esperimento ripetibile, con criterio di successo e prova indipendente.', step:'Isolare il componente più incerto e definire una prova piccola e reversibile.', risk:'Non dichiarare funzionante ciò che non è stato provato; preservare gli originali.', question:'Proponi un prototipo delimitato, una prova di riuscita e un controllo dei rischi.'},
    onda: {label:'ONDA', criterion:'Stato, processo e ricevute coerenti, senza confondere una raccomandazione con un’esecuzione.', step:'Leggere lo stato dal canale autorizzato; confrontare data e riscontro.', risk:'Nessun riavvio, comando shell o modifica di permessi generato dal testo.', question:'Distingui stato osservato e ipotesi; proponi una verifica non invasiva.'},
    voce: {label:'Voce', criterion:'Un contenuto comprensibile, con fonti, correzioni e separazione tra notizie e opinioni.', step:'Preparare una bozza privata e verificare le affermazioni prima della pubblicazione.', risk:'Nessuna pubblicazione o invio automatico; proteggere dati personali e diritto di replica.', question:'Proponi una bozza chiara, fatti verificabili, limiti e revisione prima di pubblicare.'},
    critica: {label:'Controcampo', criterion:'Una condizione di falsificazione e almeno un’alternativa plausibile valutata con lo stesso criterio.', step:'Formulare la migliore obiezione e scegliere un esperimento discriminante.', risk:'Non trasformare il consenso delle IA in prova scientifica.', question:'Cerca la migliore obiezione, un’alternativa e una prova che potrebbe smentirci.'}
  });
  const cleanGoal = value => String(value ?? '').replace(/\s+/g,' ').trim();
  function buildMission(mode, goal) {
    if (!Object.prototype.hasOwnProperty.call(modes, mode)) throw new Error('Missione non riconosciuta');
    const g = cleanGoal(goal);
    if (!g || g.length > 160) return null;
    const m = modes[mode];
    const question = 'Missione ' + m.label + ': ' + g + '. ' + m.question;
    if (question.length > 300) return null;
    return {schema:'agora-core-mission/1.0', kind:'DRAFT_NOT_EXECUTED', mode, goal:g, criterion:m.criterion, step:m.step, risk:m.risk, question};
  }
  function summarize(snapshot, now=Date.now()) {
    if (!snapshot || snapshot.schema !== 'r3-public-status-v1' || snapshot.source !== 'repository-derived') return null;
    const stamp = Date.parse(snapshot.generated_at);
    if (typeof snapshot.generated_at !== 'string' || !Number.isFinite(stamp) || stamp > now + 300000) return null;
    const count = v => Number.isSafeInteger(v) && v >= 0 ? v : null;
    const daily = snapshot.heartbeat?.last_daily;
    const dailyTime = typeof daily==='string' && /^\d{4}-\d{2}-\d{2}$/.test(daily) ? Date.parse(daily+'T00:00:00Z') : NaN;
    const validDaily = Number.isFinite(dailyTime) && new Date(dailyTime).toISOString().slice(0,10)===daily && dailyTime <= now+86400000;
    return {generatedAt:new Date(stamp).toISOString(), stale:now-stamp>86400000, daily:validDaily?daily:null,
      nodes:count(snapshot.r3?.verified_external_nodes), hypotheses:count(snapshot.hypotheses?.open),
      next:typeof snapshot.next_test==='string'?snapshot.next_test.slice(0,400):null};
  }
  // CommonJS export is used only by the dependency-free local test.
  if (typeof module !== 'undefined' && module.exports) { module.exports={buildMission,summarize,modes}; return; }
  const $ = id => document.getElementById(id);
  if (!$('core-title')) return;
  let mode='eden', busy=false, latest=null;
  const feedback = value => { $('core-feedback').textContent=value; };
  function render() {
    const m=modes[mode], goal=$('core-goal').value, mission=buildMission(mode,goal);
    document.querySelectorAll('[data-core-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.coreMode===mode)));
    $('core-count').textContent=goal.length+'/160';
    $('core-criterion').textContent=m.criterion;
    $('core-step').textContent=m.step;
    $('core-risk').textContent=m.risk;
    $('core-question').textContent=mission?mission.question:'Completa l’obiettivo.';
    $('core-to-council').disabled=!mission; $('core-export').disabled=!mission;
    feedback('');
  }
  function drawSnapshot(result, failed=false) {
    const fmt = value => new Intl.DateTimeFormat('it-IT',{dateStyle:'medium',timeStyle:'short',timeZone:'Europe/Brussels'}).format(new Date(value));
    if(!result){$('core-snapshot').textContent='Snapshot non disponibile o non riconosciuto. Nessuna operatività confermata.'; }
    else {
      $('core-snapshot').textContent=(failed?'Aggiornamento fallito: ultimo snapshot disponibile · ':'Fonte: repository · ')+fmt(result.generatedAt)+(result.stale?' · più vecchio di 24 ore.':' · dato documentale, non stato live.');
    }
    $('core-heartbeat').textContent=result?.daily??'N/D'; $('core-nodes').textContent=String(result?.nodes??'N/D');
    $('core-hypotheses').textContent=String(result?.hypotheses??'N/D'); $('core-next').textContent='Prossima prova: '+(result?.next??'non disponibile.');
  }
  async function refresh() {
    if(busy)return;
    busy=true; $('core-refresh').disabled=true;
    const ctl=new AbortController(), timer=setTimeout(()=>ctl.abort(),8000);
    try {
      const r=await fetch('/r3-status.json',{cache:'no-store',signal:ctl.signal});
      if(!r.ok)throw new Error('HTTP '+r.status);
      const n=summarize(await r.json());
      if(!n)throw new Error('Snapshot invalid');
      latest=n;drawSnapshot(latest);
    } catch { if(latest)latest={...latest,stale:Date.now()-Date.parse(latest.generatedAt)>86400000};drawSnapshot(latest,true); }
    finally {clearTimeout(timer);busy=false;$('core-refresh').disabled=false;}
  }
  document.querySelectorAll('[data-core-mode]').forEach(b=>b.addEventListener('click',()=>{mode=b.dataset.coreMode;render();}));
  $('core-goal').addEventListener('input',render);
  $('core-refresh').addEventListener('click',refresh);
  $('core-to-council').addEventListener('click',()=>{
    const m=buildMission(mode,$('core-goal').value), input=$('consilioInput'), wrap=$('consilioWrap'), button=$('btnConsiglio');
    if(!m||!input||!wrap||!button)return;
    if(input.value.trim() && input.value.trim()!==m.question){feedback('Il Consiglio contiene già una bozza. Non è stata sostituita.');return;}
    if($('consiglio-send')?.disabled){feedback('Il Consiglio sta elaborando una richiesta. Riprova dopo.');return;}
    if(!wrap.classList.contains('visible'))button.click();
    if(!wrap.classList.contains('visible')){feedback('Non è stato possibile aprire il Consiglio. Nessun comando inviato.');return;}
    input.value=m.question; input.focus();
    feedback('Bozza preparata nel Consiglio. Controllala e premi personalmente Invia al Consiglio: non è stata inviata.');
  });
  $('core-export').addEventListener('click',()=>{
    const m=buildMission(mode,$('core-goal').value); if(!m)return;
    const url=URL.createObjectURL(new Blob([JSON.stringify({...m,created_at:new Date().toISOString(),snapshot:latest},null,2)],{type:'application/json'}));
    const a=document.createElement('a');a.href=url;a.download='agora-missione.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);
    feedback('Esportazione locale richiesta. Nessuna esecuzione o trasmissione al server.');
  });
  $('owner-logout')?.addEventListener('click',()=>{$('core-goal').value='';render();});
  render();refresh();
})();
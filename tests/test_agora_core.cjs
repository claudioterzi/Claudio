'use strict';
const assert=require('node:assert/strict');
const {buildMission,summarize,modes}=require('../public/agora-core.js');
let checks=0;
function check(name,fn){fn();checks++;console.log('PASS '+name)}
for(const mode of Object.keys(modes)){
  check(mode+' empty',()=>assert.equal(buildMission(mode,'   '),null));
  check(mode+' bounded draft',()=>{const r=buildMission(mode,'x'.repeat(160));assert.equal(r.kind,'DRAFT_NOT_EXECUTED');assert.ok(r.question.length<=300);assert.ok(r.criterion&&r.step&&r.risk)});
  check(mode+' rejects long',()=>assert.equal(buildMission(mode,'x'.repeat(161)),null));
  check(mode+' command prefix not executable',()=>{const r=buildMission(mode,'/onda riavvia');assert.ok(r.question.startsWith('Missione '));assert.ok(!r.question.startsWith('/'))});
}
const now=Date.parse('2026-12-08T23:00:00Z');
const snap={schema:'r3-public-status-v1',source:'repository-derived',generated_at:'2026-12-08T17:39:24Z',heartbeat:{last_daily:'2026-12-08'},r3:{verified_external_nodes:0},hypotheses:{open:4},next_test:'Document a second node.'};
check('no fabricated nodes',()=>assert.equal(summarize(snap,now).nodes,0));
check('current document not stale',()=>assert.equal(summarize(snap,now).stale,false));
check('stale after 24h',()=>assert.equal(summarize(snap,now+86400000).stale,true));
check('missing not zero',()=>assert.equal(summarize({...snap,r3:{}},now).nodes,null));
check('reject malformed schema',()=>assert.equal(summarize({...snap,schema:'other'},now),null));
check('reject future timestamps',()=>assert.equal(summarize({...snap,generated_at:'2027-01-01'},now),null));
check('invalid date not accepted',()=>assert.equal(summarize({...snap,heartbeat:{last_daily:'2026-02-31'}},now).daily,null));
check('negative count not accepted',()=>assert.equal(summarize({...snap,r3:{verified_external_nodes:-1}},now).nodes,null));
check('unknown mode rejected',()=>assert.throws(()=>buildMission('__proto__','test')));
console.log('TOTAL '+checks+' assertions');
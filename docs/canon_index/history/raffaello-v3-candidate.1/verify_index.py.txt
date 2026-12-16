"""Offline structural check; optional --online recomputes Git blob SHA-1 over public raw bytes. No credentials."""
import argparse,hashlib,json,pathlib,re,urllib.request,urllib.parse,sys
p=argparse.ArgumentParser();p.add_argument('index',nargs='?',default=str(pathlib.Path(__file__).with_name('CANON_INDEX_v3_RAFFAELLO_CANDIDATE.json')));p.add_argument('--online',action='store_true');a=p.parse_args();d=json.loads(pathlib.Path(a.index).read_text(encoding='utf-8'));errors=[]
def check(ok,msg):
 if not ok:errors.append(msg)
items=d['documents'];ids={x['id'] for x in items}; check(len(ids)==len(items),'duplicate ID');check(len({(x['repository'].lower(),x['path'],x['commit']) for x in items})==len(items),'duplicate source');check(len(items)==d['counts']['sources'],'count mismatch');check(d['counts']['primary_repository']+d['counts']['external_repository']==len(items),'repository count mismatch');check(len(d['claims'])==d['counts']['claims'],'claim count mismatch');check(len(d['missing'])==d['counts']['missing'],'missing count mismatch');check(d['status']=='CANDIDATE_LOCAL_NOT_PUBLISHED','unexpected promotion')
for x in items:
 for k in ['commit','blob_sha1']:check(bool(re.fullmatch('[0-9a-f]{40}',x[k])),f'{x["id"]}: invalid {k}')
 check(x['source_url']==f'https://github.com/{x["repository"]}/blob/{x["commit"]}/{x["path"]}',f'{x["id"]}: source URL mismatch');check(x['index_status']=='CANDIDATE',f'{x["id"]}: promotion')
for c in d['claims']:check(set(c['source_ids'])<=ids,c['id']+': unknown source');check(c['canonical_promotion'] is False,c['id']+': promotion')
print(f'Offline check: {len(items)} references, {len(d["claims"])} claims, {len(d["missing"])} recovery items; errors={len(errors)}')
if a.online and not errors:
 for x in items:
  try:
   u='https://raw.githubusercontent.com/'+x['repository']+'/'+x['commit']+'/'+urllib.parse.quote(x['path'],safe='/'); req=urllib.request.Request(u,headers={'User-Agent':'R3-canon-verifier/1.0'}); b=urllib.request.urlopen(req,timeout=15).read(); h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();check(h==x['blob_sha1'],x['id']+': blob mismatch')
  except Exception as e:errors.append(x['id']+': network error '+type(e).__name__)
 print('Online raw-byte verification errors:',len(errors))
else:print('Online raw-byte verification: NOT RUN')
for e in errors:print('ERROR:',e)
sys.exit(bool(errors))

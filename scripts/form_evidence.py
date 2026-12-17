"""Collect ESPN regulation-time results only for independently identified pairs."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from urllib.request import urlopen
import json, hashlib, re

BASE = 'https://site.api.espn.com/apis/site/v2/sports/soccer/'
IDS = {'贝红星':2290,'特拉布宗':997,'特温特':152,'阿拉木图':2528,'中日德兰':572,'斯海杜克':489,
       '亚特兰大':105,'米亚尔比':20301,'北西兰':3101,'库奥皮奥':8169,'摩纳哥':174,'红色小鬼':17856,
       '根特':3611,'布兰':620,'阿贾克斯':139,'赫塔费':2922,'利物浦':364,'曼联':360,'阿森纳':359,
       '曼城':382,'切尔西':363,'热刺':367,'皇马':86,'巴萨':83,'巴黎圣日尔曼':160}
def fetch(path):
    with urlopen(BASE+path,timeout=12) as r:
        raw=r.read(2500001)
        if len(raw)>2500000 or not r.geturl().startswith(BASE): raise ValueError('invalid response')
    return json.loads(raw),hashlib.sha256(raw).hexdigest()

def sides(c):
    return {i['homeAway']:i for i in c['competitors']}

def history(tid,cut):
    rows={}
    season=cut.year-(cut.month<7)
    for y in (cut.year,season,cut.year-1) if season!=cut.year else (season,season-1):
        path=f'all/teams/{tid}/schedule?season={y}'
        try:
            data,digest=fetch(path)
            if int(data['team']['id'])!=tid: continue
            for e in data['events']:
                c=e['competitions'][0]
                st=c['status']
                league=e['league']['slug']
                if not re.fullmatch(r'[a-z]{3}\.1|uefa\.(?:champions|europa|europa\.conf)(?:_qual)?',league): continue
                if st['type']['name']!='STATUS_FULL_TIME' or st['type']['detail']!='FT' or not st['type']['completed'] or st['period']!=2: continue
                when=datetime.fromisoformat(e['date'].replace('Z','+00:00'))
                if not cut-timedelta(days=365)<when<cut-timedelta(hours=3): continue
                pair=sides(c)
                h,a=pair['home'],pair['away']
                if tid not in (int(h['id']),int(a['id'])): continue
                goals=[i['score']['value'] for i in (h,a)]
                if not all(isinstance(g,(int,float)) and 0<=g<=50 and int(g)==g for g in goals): continue
                rows[e['id']]=[e['id'],e['date'],league,int(h['id']),int(a['id']),*map(int,goals),y,digest]
        except Exception as exc:
            print('ESPN',tid,y,type(exc).__name__)
        if len(rows)>=8:break
    return sorted(rows.values(),key=lambda r:r[1],reverse=True)[:8]

def enrich(payload):
    cut=datetime.fromisoformat(payload['observed_at'])
    pairs=[]
    for m in payload['matches']:
        h,a=IDS.get(m['home']),IDS.get(m['away'])
        if h and a: pairs.append((m,h,a))
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs={t:pool.submit(history,t,cut) for t in sorted({t for _,h,a in pairs for t in (h,a)})}
        for m,h,a in pairs:
            m['form']={'ids':[h,a],'rows':[jobs[h].result(),jobs[a].result()]}
    print('ESPN FT8',[(m['match_num'],[len(x) for x in m['form']['rows']]) for m,_,_ in pairs])

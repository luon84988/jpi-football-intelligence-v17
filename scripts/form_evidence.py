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

# Exact provider names only. Resolve both sides in one league directory.
DIRECTORIES = {
    'por.1': {'阿尔维卡': ('Alverca', 'FC Alverca', 'F.C. Alverca', 'Alverca FC', 'FC Alverca SAD'),
              '卡萨皮亚': ('Casa Pia', 'Casa Pia AC', 'Casa Pia A.C.'),
              '马里迪莫': ('Marítimo', 'Maritimo', 'CS Marítimo', 'CS Maritimo'),
              '吉维森特': ('Gil Vicente', 'Gil Vicente FC'), '阿罗卡': ('Arouca', 'FC Arouca'),
              '葡国民': ('Nacional', 'CD Nacional', 'Nacional de Madeira', 'Nacional da Madeira', 'Nacional (Madeira)',
                      'Nacional Madeira', 'Nacional Funchal', 'C.D. Nacional', 'CD Nacional Madeira',
                      'CD Nacional de Madeira', 'Clube Desportivo Nacional'),
              '圣克拉拉': ('Santa Clara', 'CD Santa Clara'),
              '阿马多拉': ('Estrela', 'Estrela Amadora', 'Estrela da Amadora', 'CF Estrela Amadora', 'Estrela de Amadora'),
              '布拉加': ('Braga', 'SC Braga', 'Sporting Braga'),
              '维塞乌': ('Académico Viseu', 'Académico de Viseu', 'Académico de Viseu FC', 'Académico Viseu FC',
                       'Academico Viseu', 'Academico de Viseu', 'Academico Viseu FC', 'Academico de Viseu FC'),
              '里斯本': ('Sporting CP', 'Sporting Lisbon', 'Sporting Clube de Portugal'),
              '埃斯托里': ('Estoril', 'Estoril Praia', 'GD Estoril Praia'),
              '里奥阿维': ('Rio Ave', 'Rio Ave FC'), '本菲卡': ('Benfica', 'SL Benfica'),
              '法马利康': ('FC Famalicão', 'Famalicão', 'FC Famalicao', 'Famalicao'), '波尔图': ('FC Porto', 'Porto')},
    'jpn.1': {'水户蜀葵': ('Mito HollyHock', 'Mito Hollyhock'), '东京FC': ('FC Tokyo',),
              '长崎航海': ('V-Varen Nagasaki',), '浦和红钻': ('Urawa Red Diamonds', 'Urawa Reds'),
              '神户胜利': ('Vissel Kobe',), '横滨水手': ('Yokohama F. Marinos', 'Yokohama F Marinos'),
              '川崎前锋': ('Kawasaki Frontale',), '柏太阳神': ('Kashiwa Reysol',)},
    'aus.1': {'中央海岸': ('Central Coast Mariners FC', 'Central Coast Mariners'),
              '墨尔本城': ('Melbourne City FC', 'Melbourne City'), '墨胜利': ('Melbourne Victory',),
              '西悉尼': ('Western Sydney Wanderers', 'Western Sydney Wanderers FC'),
              '麦克阿瑟': ('Macarthur FC',), '惠灵顿': ('Wellington Phoenix',)},
    'eng.1': {'曼联': ('Manchester United',), '桑德兰': ('Sunderland',),
              '水晶宫': ('Crystal Palace',), '阿森纳': ('Arsenal',),
              '伊普斯': ('Ipswich Town',), '利物浦': ('Liverpool', 'Liverpool FC'),
              '诺丁汉': ('Nottingham Forest',), '埃弗顿': ('Everton',),
              '切尔西': ('Chelsea',), '维拉': ('Aston Villa',),
              '布伦特': ('Brentford',), '纽卡斯尔': ('Newcastle United',),
              '伯恩茅斯': ('AFC Bournemouth', 'Bournemouth'), '考文垂': ('Coventry City',),
              '利兹联': ('Leeds United',), '富勒姆': ('Fulham',),
              '曼城': ('Manchester City',), '赫尔城': ('Hull City',)},
    'esp.1': {'巴列卡诺': ('Rayo Vallecano',), '马拉加': ('Málaga', 'Malaga', 'Málaga CF', 'Malaga CF'),
              '毕尔巴鄂': ('Athletic Club', 'Athletic Bilbao'), '贝蒂斯': ('Real Betis', 'Real Betis Balompié'),
              '塞尔塔': ('Celta Vigo', 'Celta de Vigo'), '马竞': ('Atlético Madrid', 'Atletico Madrid', 'Atlético de Madrid'),
              '塞维利亚': ('Sevilla', 'Sevilla FC'), '桑坦德': ('Racing Santander', 'Racing de Santander'),
              '奥萨苏纳': ('Osasuna', 'CA Osasuna'), '比利亚雷': ('Villarreal', 'Villarreal CF')},
    'ned.1': {'SBV精英': ('Excelsior', 'Excelsior Rotterdam'), '阿尔克马': ('AZ Alkmaar',)},
    'fra.1': {'尼斯': ('Nice', 'OGC Nice'), '图卢兹': ('Toulouse', 'Toulouse FC')},
    'ita.1': {'国际米兰': ('Internazionale', 'Inter Milan', 'Inter', 'FC Internazionale Milano'),
              '威尼斯': ('Venezia', 'Venezia FC'), '蒙扎': ('Monza', 'AC Monza'),
              '都灵': ('Torino', 'Torino FC'), '卡利亚里': ('Cagliari', 'Cagliari Calcio'),
              'AC米兰': ('AC Milan',), '科莫': ('Como', 'Como 1907'),
              '罗马': ('AS Roma', 'Roma'), '尤文图斯': ('Juventus',),
              '弗洛西诺': ('Frosinone', 'Frosinone Calcio'), '拉齐奥': ('Lazio', 'SS Lazio')},
    'ger.1': {'弗赖堡': ('SC Freiburg', 'Freiburg'), '斯图加特': ('VfB Stuttgart', 'Stuttgart'),
              '柏林联合': ('1. FC Union Berlin', 'Union Berlin'), '霍芬海姆': ('TSG Hoffenheim', 'TSG 1899 Hoffenheim', 'Hoffenheim'),
              '沙尔克04': ('Schalke 04', 'FC Schalke 04'), '门兴': ('Borussia Mönchengladbach', 'Borussia Monchengladbach'),
              '美因茨': ('Mainz', 'Mainz 05', '1. FSV Mainz 05'), '科隆': ('FC Cologne', '1. FC Köln', 'FC Köln'),
              '埃沃斯堡': ('SV Elversberg', 'Elversberg'), '汉堡': ('Hamburg SV', 'Hamburger SV'),
              '莱红牛': ('RB Leipzig',), '多特蒙德': ('Borussia Dortmund',),
              '拜仁': ('Bayern Munich', 'Bayern München', 'FC Bayern München'),
              '不来梅': ('Werder Bremen', 'SV Werder Bremen')},
    'usa.1': {'温哥华': ('Vancouver Whitecaps FC', 'Vancouver Whitecaps'),
              '新英格兰': ('New England Revolution',)},
}


def directory(league):
    try:
        data, digest = fetch(league + '/teams?limit=100')
        entries = data['sports'][0]['leagues'][0]
        if entries.get('slug') != league:
            return {}
        names = DIRECTORIES[league]
        teams = [x['team'] for x in entries['teams']]
        verified = {}
        for label, aliases in names.items():
            ids = {int(t['id']) for t in teams if t.get('displayName') in aliases}
            if len(ids) == 1 and min(ids) > 0:
                verified[label] = min(ids)
        if len(verified) < len(names):
            print('ESPN unmapped directory names', league, [t.get('displayName') for t in teams
                  if str(t.get('id')) not in {str(i) for i in verified.values()}][:30])
        print('ESPN directory', league, verified, digest)
        return verified
    except Exception as exc:
        print('ESPN directory unavailable', league, type(exc).__name__)
        return {}


def resolved_pairs(matches):
    needed = {league for league, names in DIRECTORIES.items()
              for m in matches if m['home'] in names and m['away'] in names}
    with ThreadPoolExecutor(max_workers=4) as pool:
        mappings = [IDS, *pool.map(directory, sorted(needed))]
    for m in matches:
        pairs = {(d[m['home']], d[m['away']]) for d in mappings
                 if m['home'] in d and m['away'] in d and d[m['home']] != d[m['away']]}
        if len(pairs) == 1:
            yield (m, *pairs.pop())


def enrich(payload):
    cut=datetime.fromisoformat(payload['observed_at'])
    pairs=list(resolved_pairs(payload["matches"]))
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs={t:pool.submit(history,t,cut) for t in sorted({t for _,h,a in pairs for t in (h,a)})}
        for m,h,a in pairs:
            m['form']={'ids':[h,a],'rows':[jobs[h].result(),jobs[a].result()]}
    print('ESPN FT8',[(m['match_num'],[len(x) for x in m['form']['rows']]) for m,_,_ in pairs])

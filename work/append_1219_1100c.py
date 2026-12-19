import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='[지몽드부부] 베트남 골프여행｜한국인은 왜 하노이의 산속에 골프장을 만들었을까? 직접 경험한 피닉스CC (+구독자 이벤트)',
      prize='데이비드 2세대 우디치퍼 1명 · 데이비드 고반발 골프공 P1 20구 3명 (총 4명)',
      deadline='2026-12-19', url='https://www.youtube.com/watch?v=26cMXwF7pzk',
      keys=['yt:26cMXwF7pzk','title:지몽드부부베트남골프여행피닉스CC'],
      announcedAt='2026-12-21',
      note='지몽드부부 구독(기존)·좋아요 612→613 · "우디치퍼가 필요한 이유" 댓글 0초 전 노출 확인 · 폼 없음 · 발표 12/21 본 영상 댓글'),
 dict(platform='유튜브', title='이 가격에 이 무게가 가능하다고? 가성비 뜰채의 끝판왕! [시청자 이벤트]',
      prize='크레이지앵글러스 캐치프로 뜰채 1인 1대 (3명)',
      deadline='2026-12-19', url='https://www.youtube.com/watch?v=XjtKaFhGanU',
      keys=['yt:XjtKaFhGanU','title:가성비뜰채의끝판왕캐치프로'],
      announcedAt='2026-12-20',
      note='낚시에 미치다 구독(기존)·좋아요 319→320 · 고정댓글 조건대로 희망 사이즈 550 포함 응원 댓글 0초 전 노출 확인 · 폼 없음 · 발표 12/20 고정댓글'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup', e['title']); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-19'; e['result']='대기'; e['announcedAt']=e.get('announcedAt',''); e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':e.get('announcedAt','')}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['won']=sum(1 for x in d['entries'] if x.get('result')=='당첨'); s['lost']=sum(1 for x in d['entries'] if x.get('result')=='미당첨'); s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-19T11:37:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

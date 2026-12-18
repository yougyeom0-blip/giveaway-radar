import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='[용산구청] 용산설화 EP.2 다시 걷는 청파동의 새벽 댓글 이벤트', prize='CJ 통합 기프트카드 4만원권(3명)·쿠팡 포인트 5천원권(30명)·용산동행 담요(25명) (58명)', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=WlK8Xf-uYMw',
      keys=['yt:WlK8Xf-uYMw','url:youtube.com/watch?v=WlK8Xf-uYMw'],
      note='용산구청 구독 기존(알림 맞춤)·좋아요 표시 시도(aria 미반영, 구독만 필수) · 겨울 자전거 미끄러짐 경험+안전 습관 댓글 @jangbagunirob 0초 전 · 폼 없음(댓글만) · 발표 12/28', announcedAt='2026-12-28'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':e.get('announcedAt','')}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)
for x in d['entries'][-10:]: print(x['no'], x['title'][:55])

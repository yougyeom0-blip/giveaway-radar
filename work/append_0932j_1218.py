import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='세계는요지경 X 놀이의발견 구독자 댓글 이벤트 (해운대 빛축제)', prize='놀이의발견 포인트 5만원 (10명)', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=AWsnV-Zsdb8',
      keys=['yt:AWsnV-Zsdb8','url:youtube.com/watch?v=AWsnV-Zsdb8'],
      note='세계는요지경 신규 구독·좋아요 9,730 유지 · "가보고 싶은 축제"로 부산 해운대 빛축제 댓글 @jangbagunirob 0초 전 · 폼 없음 · 포인트 지급 12/28 이후'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-28'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-28'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T10:25:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

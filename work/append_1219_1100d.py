import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='인스타그램', title='[14F 일사에프] 연말 파티 지원금 받을 100명 구합니다', prize='배달의민족 상품권 5만원권 10명 · 3만원권 20명 · 1만원권 70명 (100명)',
      deadline='2026-12-20', url='https://www.instagram.com/p/Dg6zLwRpUrg/',
      keys=['insta:Dg6zLwRpUrg','title:14F연말파티지원금'],
      announcedAt='2026-12-21',
      note='@14f.view 신규 팔로우·좋아요 5021→5022 · 댓글 "연말 파티 지원금 받고 싶어요! ..." 게시 후 새로고침 7초 전 노출 확인(3540→3541) · 스토리 공유 선택은 미참여 · 폼 없음 · 발표 12/21 개별 DM'),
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
d['generatedAt']='2026-12-19T11:57:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

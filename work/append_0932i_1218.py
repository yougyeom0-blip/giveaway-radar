import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='대한항공 점보스 응원 댓글 이벤트 (친애하는 소년이여 - hump back)', prize='여행용 캐리어 (5명)', deadline='2026-12-19',
      url='https://www.youtube.com/watch?v=nd9nRWRVGRI',
      keys=['yt:nd9nRWRVGRI','url:youtube.com/watch?v=nd9nRWRVGRI'],
      note='KE_JUMBOS 신규 구독·좋아요 339→340 · hump back 편집·어깨 두드리는 선수들·블로킹 슬로모션 응원 댓글 @jangbagunirob 0초 전 · 폼 없음 · 개별 발표'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T10:20:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

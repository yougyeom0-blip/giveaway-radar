import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='나니까 NANNIKA 댓글 이벤트 (우리 집 냄새 빌런 고발)', prize='대용량 고체 퍼퓸 탈취제 850g (5명)', deadline='2026-12-22',
      url='https://www.youtube.com/watch?v=j6lIV92aAmU',
      keys=['yt:j6lIV92aAmU','url:youtube.com/watch?v=j6lIV92aAmU'],
      note='나니까 NANNIKA 신규 구독·좋아요 161→162 · "우리 집 냄새 빌런" 사연 댓글 @jangbagunirob 등록(1초 전) · 폼 없음 · 발표 12/22 공구 마감 때'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-22'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-22'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T10:10:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

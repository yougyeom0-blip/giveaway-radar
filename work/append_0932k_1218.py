import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='시선너머 X 랩노쉬 구독자 댓글 이벤트 (괴담을 보다 EP.97)', prize='랩노쉬 프로틴 드링크 퍼펙트 6개입 (10명)', deadline='2026-12-19',
      url='https://www.youtube.com/watch?v=OCwe2HrCLvU',
      keys=['yt:OCwe2HrCLvU','url:youtube.com/watch?v=OCwe2HrCLvU'],
      note='시선너머 신규 구독·좋아요 2,866→2,867 · 영혼결혼식·그림자놀이 소감/응원 댓글 @jangbagunirob 1초 전 · 폼 없음 · 12/12~12/19 댓글 이벤트'),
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
d['generatedAt']='2026-12-18T10:30:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

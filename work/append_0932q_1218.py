import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='부산영어방송 Be-FM 연말 3대 이벤트 1탄 "내가 꿈꾸던 Christmas" 댓글 이벤트', prize='피자 10판 또는 치킨 10마리 (20명)', deadline='2026-12-20',
      url='https://www.youtube.com/post/UgkxKaxlvf12v4q3aYl11FW4mLolp0MG0yMf',
      keys=['gform:1FAIpQLSd5bnupzjobwPQMT0TWfHjxtaheiVoQEgcm7YK_6y_IqBwUmw','url:youtube.com/post/UgkxKaxlvf12v4q3aYl11FW4mLolp0MG0yMf'],
      note='부산영어방송 구독(오늘 신규)·게시물 좋아요 기존 · 어릴 적 받고 싶던 선물(게임기)+사연 댓글 @jangbagunirob 0초 전 · 구글폼(이메일 기록·동의·@jangbagunirob·이진호·01058555709) → "Thanks for submitting your contact info!"'),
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
d['generatedAt']='2026-12-18T11:00:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

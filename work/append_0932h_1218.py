import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='부산영어방송 <김조한의 처음 듣는 이야긴데!> EP.4 국립수산과학관 댓글 이벤트', prize='커피 쿠폰 (30명)', deadline='2026-12-27',
      url='https://www.youtube.com/watch?v=C6nv68y1-og',
      keys=['yt:C6nv68y1-og','gform:1FAIpQLSesr8cE3ZM5guExn31MTFqULLkVtY3ckyNi_R46xvNm6ktfcw','url:youtube.com/watch?v=C6nv68y1-og'],
      note='부산영어방송 신규 구독·좋아요 1,027→1,028 · 퀴즈 정답 댓글(1인당 연간 수산물 소비량 58.4kg·마지막 물고기 30cm 얼룩통구멍 + 응원 메시지) @jangbagunirob 0초 전 · 구글폼(이메일 기록·동의·@jangbagunirob·이진호·01058555709) → "Thanks for submitting your contact info!" · 발표 12/29 커뮤니티'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-29'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-29'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T10:15:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

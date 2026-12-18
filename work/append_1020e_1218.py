import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='네이버폼', title='경기도 뉴스레터 퀴즈 미션 4주차 정답 제출 (나의 경기도 핫)', prize='네이버페이 포인트 5천원 (매주 50명·총 200명)', deadline='2026-12-21',
      url='https://form.naver.com/response/Ls7MXaHMEvA',
      keys=['nform:Ls7MXaHMEvA','url:form.naver.com/response/Ls7MXaHMEvA'],
      note='경기도 뉴스레터 이벤트 페이지(event26.do) → 정답 제출 폼 무로그인 열림 · 제5차 국가ㅊㄷㅁ 구축계획 → 정답 "철도망" · 구독 이메일란은 미구독이라 비움 · 01058555709 · 개인정보 2건 동의 → "답변이 제출되었습니다" · 발표 12/30', announcedAt='2026-12-30'),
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

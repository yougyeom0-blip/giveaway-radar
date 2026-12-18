import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='구글폼', title='2026 한국건강가정진흥원 온라인 홍보 채널 만족도 조사', prize='커피 쿠폰 5,000원 (60명)', deadline='2026-12-21',
      url='https://docs.google.com/forms/d/e/1FAIpQLSckTg4P-j-m53CzVL_O4E5pl30ZHOp3b-mGJ0uLkjnYrqIEAQ/viewform',
      keys=['gform:1FAIpQLSckTg4P-j-m53CzVL_O4E5pl30ZHOp3b-mGJ0uLkjnYrqIEAQ','title:한국건강가정진흥원온라인홍보채널만족도조사2026'],
      note='무로그인 구글폼 17문항(구독안함·기관/사업 정보 목적·유튜브 선호·보통이다 2·가족정책/가족센터 정보 도움·다양한 이벤트 마련·기억 콘텐츠 3개(가족유형테스트·달이숏폼·이벤트)·달이 처음·사업 모른다·유튜브 경로·남·30~39세·가구 응답안함) + 이진호·010-5855-5709·동의 → "응답이 기록되었습니다" · 조사 ~12/21 12:00'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']='12:00'
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T10:40:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

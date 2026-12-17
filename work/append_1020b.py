import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
no=max(e['no'] for e in d['entries'])
new=[
 dict(platform='구글폼', title='사이버진로교육센터 강의명 초성 퀴즈 이벤트', prize='컴포즈커피 핫 아메리카노 (600명)', deadline='2026-12-20',
      url='https://docs.google.com/forms/d/e/1FAIpQLScIisgsHO3sm58PfM0y_kZIuxIs-qqfWbW5styFbaO-AFb4ng/viewform',
      keys=['gle:X1JEV7Hh7F7SMjYb7','gform:1FAIpQLScIisgsHO3sm58PfM0y_kZIuxIs-qqfWbW5styFbaO-AFb4ng'],
      note='정답 "진로의사결정"·인스타 yougyeom0·이진호·010-5855-5709·동의 → "응답이 기록되었습니다". 인스타 게시물 좋아요는 미실행'),
 dict(platform='자체사이트', title='2026 충남TV 콘텐츠 어워드 BEST 콘텐츠 투표', prize='에어팟 프로3 1명·편의점상품권 5천원 250명', deadline='2026-12-21',
      url='https://promotionon.kr/',
      keys=['url:promotionon.kr'],
      note='충남TV 구독(기존)+5.드론으로 본 충남 좋아요(282→283) 캡처 2장 업로드 + 이진호·010-5855-5709·동의 → "투표가 완료되었습니다"'),
 dict(platform='유튜브', title='젠스파크 흥신소 EP.3 댓글 이벤트 (하루를 25시간처럼 쓰는 앱 아이디어)', prize='젠스파크 2,000 크레딧 (50명)', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=IHJ8tnS8lfw',
      keys=['yt:IHJ8tnS8lfw','url:youtube.com/watch?v=ihj8tns8lfw'],
      note='구독 유지·앱 아이디어 댓글 0초 전(@jangbagunirob). 폼 없음'),
]
for i,e in enumerate(new,1):
    e['no']=no+i; e['appliedAt']='2026-12-17'; e['result']='대기'
    e.setdefault('announcedAt',''); e.setdefault('deadlineTime','')
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for e in d['entries'] if e.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], max(e['no'] for e in d['entries']))

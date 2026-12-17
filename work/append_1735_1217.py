import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='스토리테일러 홍보신3 EP.19 숫자로 세어본 2026 홍보신 이색 랭킹 댓글 이벤트', prize='신세계상품권 3만원권 (3명)', deadline='2026-12-23',
      url='https://www.youtube.com/watch?v=cXm2C4YVmV0',
      keys=['yt:cXm2C4YVmV0'],
      note='스토리테일러 구독·본편 좋아요 기존 유지(구독/좋아요 상태 확인) · 20개 직무 체험·이동거리 3,212km·촬영 165시간 언급한 소감 댓글 0초 전(@jangbagunirob)'),
 dict(platform='구글폼', title='[지방시대위원회 국민 의견 수렴 설문] 우리 지역, 어떤 미래를 꿈꾸나요?', prize='우수 응답 상금 30만원(1명)·10만원(3명)·5만원(6명) + 네이버페이 5천원(10명)', deadline='2026-12-20',
      url='https://forms.gle/y8seVd2prmHmaRTo9',
      keys=['gshort:y8seVd2prmHmaRTo9','gform:1FAIpQLSeqrH33vvJrhuV5UdAc7SXZPtKx8pthxKqvuTk0Tvs08Ptkmw'],
      note='4페이지 완주 · 남성·30대·부울경(부산·울산·경남)·자영업·일자리·경제·위원회 인지도 "아니오" · 5극3특 "매우 찬성" · 의견 3건 작성(일자리·교육의료·청년소상공인 지원) · 010-5855-5709·동의 → "설문에 응해주셔서 감사합니다" 확인'),
 dict(platform='구글폼', title='2026년 경기도농수산진흥원 10대 사업 선정 및 2027년 사업 수요조사', prize='메가MGC커피 아메리카노 (50명)', deadline='2026-12-21',
      url='https://docs.google.com/forms/d/e/1FAIpQLSf9y29lrsF2QpPkBiu3j5f0kwpPaRRD6vOjMYAcI4tF80yqEg/viewform',
      keys=['gform:1FAIpQLSf9y29lrsF2QpPkBiu3j5f0kwpPaRRD6vOjMYAcI4tF80yqEg'],
      note='Q1 사업 5선(할인쿠폰·천원의아침밥·먹거리광장·친환경학교급식·취약계층꾸러미)·Q2 이유 3선·Q3~Q5 각 3선·Q6 의견(사용처 확대·원산지 표시) · 30대·남성·거주지 기타=경상남도 진주시(사실대로)·이진호·010-5855-5709·동의 → "설문에 참여해 주셔서 감사합니다" 확인'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-17'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-17T18:47:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

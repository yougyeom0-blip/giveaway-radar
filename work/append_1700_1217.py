import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='구글폼', title='자동차주행거리통계 대국민 의견 설문조사 (자동차 주행거리 통계에 이런 항목이 생겼으면!)', prize='경품 표기 없음 · 100명 추첨(한국교통안전공단)', deadline='2026-12-18',
      url='https://docs.google.com/forms/d/e/1FAIpQLSdC2MxpVigjskfRGYDJH-iuMQombZXOLEFo3luyyHajUh0K5Q/viewform',
      keys=['gform:1FAIpQLSdC2MxpVigjskfRGYDJH-iuMQombZXOLEFo3luyyHajUh0K5Q','title:자동차주행거리통계대국민의견설문조사'],
      note='영상 퀴즈 정답 ②37.8km(TS 2025년 자동차 1대당 일평균 주행거리 37.8km 확인) · 희망 항목 3개(시·군·구별/구간별 차량 비율/월별·계절별) + 의견 + 이진호·010-5855-5709·동의 → 응답 기록'),
 dict(platform='유튜브+구글폼', title='Life-D 라잎디 《미드나잇 트레인》 구독자 이벤트', prize='도서 《미드나잇 트레인》 (5명)', deadline='2026-12-17',
      url='https://www.youtube.com/watch?v=LzZ2Y1xH8Ag',
      keys=['yt:LzZ2Y1xH8Ag','gle:KWA1had3M5Gsf46v8','gform:1FAIpQLSdMtXltd0g9dpU_FjJW36dVjfuQg9jz9ws7WfkdjtD_nQrQUw'],
      note='구독 신규·좋아요 254→255 · 하트(💚)로 시작하는 소감 댓글 0초 전 등록(이벤트 조건: 하트 맨앞) 후 댓글 수정으로 💚 추가 · 폼(@jangbagunirob·이진호·010-5855-5709·주소) → 응답 기록'),
 dict(platform='유튜브+구글폼', title='시온이야 X 달바 연말 구독자 이벤트 (어드벤트 캘린더)', prize='달바 비타토닝 3종(미스트·세럼·크림) (5명)', deadline='2026-12-17',
      url='https://www.youtube.com/watch?v=G6vm7nOs4UU',
      keys=['yt:G6vm7nOs4UU','gle:UxWtgUq1XAnSc9cG6','gform:1FAIpQLSduPDv4Y90xUm_sp__N1bJD3acNs3FK6R3_92-xPqTrZJ6tGA'],
      note='구독 신규·좋아요 420→421 · 가장 궁금한 제품(미스트) 댓글 0초 전 · 폼(@jangbagunirob·이진호·010-5855-5709·주소·52779) → 응답 기록'),
 dict(platform='유튜브', title='사연잇는사이 EP1 | 자립준비청년의 진짜 자립 (국가아동권리보장원)', prize='올리브영 1만원권·네이버페이 3천 (120명)', deadline='2026-12-30',
      url='https://www.youtube.com/watch?v=auYjzOKlK0k',
      keys=['yt:auYjzOKlK0k','title:자립준비청년응원댓글이벤트'],
      note='구독 신규·좋아요 1.4천 · 첫 자취 계약 경험 소감 댓글 0초 전(@jangbagunirob, 폼 없음)'),
 dict(platform='유튜브', title='동원TV 세상의 필요에 답하는 사람들 EP.22 아무 일도 없으면 칭찬 받는 직업', prize='커피 기프티콘 10명·치킨 기프티콘 10명', deadline='2026-12-27',
      url='https://www.youtube.com/watch?v=DYGghDyXUdA',
      keys=['yt:DYGghDyXUdA','title:세상의필요에답하는사람들EP.22'],
      note='구독 신규(맞춤 알림 설정됨)·좋아요 기존 622 유지 · 퇴근 전 점검 습관 댓글 0초 전(@jangbagunirob, 폼 없음)'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-17'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

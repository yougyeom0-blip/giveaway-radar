import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='2026 국토교통부 연말결산 인기영상 TOP5 댓글 이벤트', prize='아웃백 기프트카드 5만원권 (15명)', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=Q_L8loQmXtc',
      keys=['yt:Q_L8loQmXtc','url:www.youtube.com/watch?v=q_l8loqmxTc'],
      note='국토교통부 구독·좋아요 기존(1.4천) · 겨울 도로 살얼음 편 소감 + 2027 국도 위험구간 콘텐츠 요청 댓글 0초 전 확인. 폼 없음'),
 dict(platform='구글폼', title='한국광해광업공단 도전! 광업 골든벨 퀴즈 이벤트', prize='1만원 커피쿠폰 (다득점자 중 25명)', deadline='2026-12-18',
      url='https://forms.gle/hfq8ZMkPV4eq1f8r6',
      keys=['gform:1FAIpQLSebkfHZ0LBfUFfdbgPGJCgOKxMQyjkelrEjsurqVpAWXiHe9Q','form:hfq8ZMkPV4eq1f8r6'],
      note='O/X 2문항 + 객관식 3문항(정답 O·X·석회석·핵심광물·광업법) + 이름·010-5855-5709 + 동의 → 응답 기록'),
 dict(platform='구글폼', title='식약처 안심패밀리 GMO 완전표시제 OX퀴즈', prize='편의점 모바일 상품권 5천원권 (60명)', deadline='2026-12-17',
      url='https://docs.google.com/forms/d/e/1FAIpQLSfqhGpzJ4-7TtEMEN5UFD3PDBD8iHcHmfr3t9rkuNxVTe9P4A/viewform',
      keys=['gform:1FAIpQLSfqhGpzJ4-7TtEMEN5UFD3PDBD8iHcHmfr3t9rkuNxVTe9P4A','form:1FAIpQLSfqhGpzJ4-7TtEMEN5UFD3PDBD8iHcHmfr3t9rkuNxVTe9P4A'],
      note='5페이지: 동의 → OX 4문항(O·O·X·X)+확인 → 개인정보 동의 → 인스타 @jangbagunirob·이진호·010-5855-5709 → 응모 완료 화면'),
 dict(platform='유튜브', title='과학기술정보통신부 모두의 AI 출시 기념 댓글 이벤트', prize='네이버페이 포인트 5천원 (10명)', deadline='2026-12-17',
      url='https://www.youtube.com/watch?v=5re0rCRV1ac',
      keys=['yt:5re0rCRV1ac','url:www.youtube.com/watch?v=5re0rcrv1ac'],
      note='과기정통부 구독 · 지방 관공서 서류/주말 약국 기능 기대 댓글 0초 전 확인. 폼 없음'),
 dict(platform='유튜브', title='김승수의 사연식탁 EP.08 댓글 이벤트 (족발신선생)', prize='족발신선생 2만원 외식상품권 (10명)', deadline='2027-01-08',
      url='https://www.youtube.com/watch?v=0m6HW6v-DB4',
      keys=['yt:0m6HW6v-DB4','url:www.youtube.com/watch?v=0m6hw6v-db4'],
      note='구독·좋아요 774→775 · 원장님들 응원 댓글 0초 전 확인. 폼 없음'),
 dict(platform='구글폼', title='HOYA(호야렌즈코리아) 인스타 팔로우 이벤트', prize='아웃백 10만원권(10명)·스타벅스 아메리카노(100명)', deadline='2026-12-20',
      url='https://forms.gle/TyKqXcDnCNguUNny7',
      keys=['gform:1FAIpQLSeo82craizMOCtQS21Vx37ewcH2zdgXcuqIfHuTItg6TfPUgw','form:TyKqXcDnCNguUNny7'],
      note='@hoyalenskorea 팔로우 상태 확인(이미 팔로잉) → 폼(동의·@jangbagunirob·이진호·010-5855-5709) 응답 기록'),
 dict(platform='구글폼', title='광주환경공단 웹진 「함께 green 광주」 고객 만족도 조사', prize='모바일 커피 쿠폰 (40명)', deadline='2026-12-19',
      url='https://docs.google.com/forms/d/e/1FAIpQLScI7sdMZ9F9cwUbOLk0XOLB9KFsLIz9JpUIKHdvoY1fS7m1NA/viewform',
      keys=['gform:1FAIpQLScI7sdMZ9F9cwUbOLk0XOLB9KFsLIz9JpUIKHdvoY1fS7m1NA'],
      note='경로(네이버 블로그)·구독 여부 + 7문항 만족도(개선 의견 1건) + 남·30대·경남 + 이름·연락처 → 응답 기록'),
 dict(platform='유튜브', title='SOS 고민말하자 시즌2 댓글이벤트3 (말자할매)', prize='치킨+콜라 기프티콘 (5명)', deadline='2026-12-17',
      url='https://www.youtube.com/watch?v=S7hbaJXnKkI',
      keys=['yt:S7hbaJXnKkI','url:www.youtube.com/watch?v=s7hbajxnkki'],
      note='생보사 구독 기존 · 고정 댓글 질문(회사는 좋은데 일이 안 맞는 느낌)에 경험담 답글 댓글 0초 전 확인. 폼 없음'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-17'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', max(x['no'] for x in d['entries']))

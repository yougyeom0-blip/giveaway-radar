import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='자체사이트', title='식생활교실 홈페이지 리뉴얼 기념 FLTI 식생활 유형 찾기 이벤트 (aT 한국농수산식품유통공사)', prize='신세계상품권 1만원권 (300명)', deadline='2026-12-23',
      url='https://www.instagram.com/p/Dg9JvJSPrcM/',
      keys=['insta:Dg9JvJSPrcM','url:foodlife-edu.or.kr/flti/diagnosis'],
      note='FLTI 진단 20문항 실제 완료(결과: 즉흥 미식 탐험가 FTEI) → 결과 화면 캡처를 이벤트 게시판 온라인 폼(formlow)에 업로드 + 이진호·010-5855-5709·인스타그램 경로·동의 → 접수번호 26934531'),
 dict(platform='인스타그램+구글폼', title='국민권익위원회 110 로고송 챌린지 나의 원픽을 찾아라 이벤트', prize='CGV 영화관람권 3만원·교촌치킨 세트·투썸 음료권 (100명)', deadline='2026-12-22',
      url='https://www.instagram.com/p/Dg9rqzFpSBx/',
      keys=['insta:Dg9rqzFpSBx','gform:1FAIpQLSdTN0si4iPmqiEiVfR4eBaNaJQ_0A1dQSXXsZsg2E99de_RlQ'],
      note='acrc0229 팔로우·게시물 좋아요 196→197 · 6번 원픽 댓글 0초 전 · 폼(6번·인스타그램·yougyeom0·이진호·010-5855-5709·동의) 응답 기록'),
 dict(platform='구글폼', title='대한어머니회중앙회 계란 공급·안전관리·가격 인식조사 설문 이벤트', prize='커피 기프티콘 선착순 800명 + 추첨 200명', deadline='2026-12-19',
      url='https://docs.google.com/forms/d/e/1FAIpQLSflt9B2Tdy_DjK0qUqZIw4R7YQPcEzkNZV6sGl6FqLWhj8KQw/viewform',
      keys=['gshort:qfMacQre4qAkziS49','gform:1FAIpQLSflt9B2Tdy_DjK0qUqZIw4R7YQPcEzkNZV6sGl6FqLWhj8KQw'],
      note='32문항 6페이지(인식·구매·안전관리·가격·정책) 완주 · 30대·1명 가구·직접 구매·동네마트·동의 · 010-5855-5709 → 응답 기록'),
 dict(platform='인스타그램', title='NH농협 올원 연말 감사제 댓글 이벤트', prize='반클리프 스위트 알함브라 펜던트 (2126명)', deadline='2026-12-31',
      url='https://www.instagram.com/p/DgqxiTFgnDm/',
      keys=['insta:DgqxiTFgnDm'],
      note='nh.nonghyupbank.official 팔로우·게시물 좋아요 1295→1296 · 올 한 해 다독임 + 친구 1명 태그(@jubi0514) 댓글 0초 전'),
 dict(platform='인스타그램', title='2026년 양주시 BEST 소식을 뽑아주세요', prize='투썸플레이스 떠먹는 스초생 쿠폰 (20명)', deadline='2026-12-20',
      url='https://www.instagram.com/p/Dgwp4WxmBm8/',
      keys=['insta:Dgwp4WxmBm8'],
      note='yangju_city 팔로우·게시물 좋아요 575 유지 · 항목별 1개씩 3선(생활안전보험·천일홍 가을페스타·양주사랑상품권 첫 출시) + 친구 1명 태그(@jubi0514) 댓글 0초 전'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-17'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-17T18:05:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

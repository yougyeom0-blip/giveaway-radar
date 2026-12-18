import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='대구누수연구소 구독자 이벤트 4차 (메가커피 선착순 50잔)', prize='메가MGC커피 아메리카노 선착순 50잔', deadline='2026-12-18',
      url='https://docs.google.com/forms/d/e/1FAIpQLSflxCg4lde0lGIOr1tagyyAPkLihECCLDwEhYSMRkRXmVhcaQ/viewform',
      keys=['yt:AzwgXN4SyNU','url:youtube.com/watch?v=AzwgXN4SyNU','gform:1FAIpQLSflxCg4lde0lGIOr1tagyyAPkLihECCLDwEhYSMRkRXmVhcaQ','gshort:UNwBrE6iVhL98oRg7'],
      announcedAt='',
      note='대구누수연구소 신규 구독 · 난징 국제 배관 박람회 업체별 내시경 카메라 비교 감상 댓글 @jangbagunirob 0초 전 · 폼(닉네임 세상의 모든 실화·구독 체크·이진호·010-5855-5709·동의) → "응답이 기록되었습니다" · 선착순 50잔'),
 dict(platform='유튜브+구글폼', title='[오케롯캐] 부탁캐요 EP.03 댓글 이벤트 (청량리 롯데캐슬 SKY-L65)', prize='롯데백화점 모바일교환권 1만원 (10명)', deadline='2026-12-20',
      url='https://docs.google.com/forms/d/e/1FAIpQLSdhtXQmv9XJHifxnyvCKrARdlPYL9uVbbj6PfY_4oNoFvZmgg/viewform',
      keys=['yt:cEgjHEyFOOY','url:youtube.com/watch?v=cEgjHEyFOOY','gform:1FAIpQLSdhtXQmv9XJHifxnyvCKrARdlPYL9uVbbj6PfY_4oNoFvZmgg','gshort:d5jjQCiQqmrXoo9K6'],
      announcedAt='2026-12-24',
      note='오케롯캐 신규 구독 · 좋아요 608→609 · "청량리 편에서 어르신 헬스 보조부터 돌잔치 축하까지…다음 심부름은 경남 진주에서!" 댓글 @jangbagunirob 0초 전 · 폼(확인 체크·@jangbagunirob·댓글 수정/삭제 메뉴 포함 인증샷 butak_comment_edit·채널 벨+좋아요 609 인증샷 butak_sub_like 업로드) → "응답이 기록되었습니다" · 발표 12/24'),
 dict(platform='유튜브', title='김숙티비 홍윤화&구독자 투어 (망원동 먹투어) 댓글 이벤트', prize='비피젠 퓨어 비피더스 프리미엄 1개월분 30개입 (10명)', deadline='2026-12-20',
      url='https://www.youtube.com/watch?v=KhG14zZE1iE',
      keys=['yt:KhG14zZE1iE','url:youtube.com/watch?v=KhG14zZE1iE'],
      announcedAt='2026-12-22',
      note='김숙티비 신규 구독 · 좋아요 4,691 표시 · "망원동 10군데를 3시간 만에 도는 윤화 투어…" 댓글 @jangbagunirob 0초 전 · 폼 없음 · 발표 12/22(더보기란·개별 댓글)'),
 dict(platform='유튜브', title='코코바로 코스트코 할인정보 12/15 구독자 이벤트 (농심 스낵모음 할인금액 퀴즈)', prize='네이버페이 5,000원 (10명)', deadline='2026-12-20',
      url='https://www.youtube.com/watch?v=elzm94MaVYA',
      keys=['yt:elzm94MaVYA','url:youtube.com/watch?v=elzm94MaVYA'],
      announcedAt='2026-12-21',
      note='코코바로 신규 구독 · 좋아요 303→304 · 정답 "농심 스낵모음 1080G 3,200원 할인(15,790원)" 포함 댓글 @jangbagunirob 0초 전 · 폼 없음 · 발표 12/21 고정댓글'),
 dict(platform='유튜브', title='NH농협상호금융 NH지갑찬견 3편 댓글 이벤트 (잔고의 목마른 사람들)', prize='투썸플레이스 아메리카노 R (100명)', deadline='2026-12-31',
      url='https://www.youtube.com/watch?v=_XHOlzfp_4Y',
      keys=['yt:_XHOlzfp_4Y','url:youtube.com/watch?v=_XHOlzfp_4Y'],
      announcedAt='2027-01-04',
      note='NH농협상호금융 구독 기존(알림 설정) · 좋아요 41→42 · "줄이고 싶은 지출은 밤마다 습관처럼 들르는 편의점 야식·간식비…" 댓글 @jangbagunirob 0초 전 · 폼 없음(당첨자 개인정보 별도 안내) · 발표 2027-01-04'),
 dict(platform='유튜브+구글폼', title='국민권익위원회 110 로고송 챌린지 원픽 투표 이벤트 (노을과 함께하는)', prize='CGV 영화관람권 3만원(20명)+교촌치킨 세트 2.6만원(20명)+투썸 음료권 1만원(20명) 총 60명', deadline='2026-12-22',
      url='https://www.youtube.com/watch?v=vlmZWW_PmMk',
      keys=['yt:vlmZWW_PmMk','url:youtube.com/watch?v=vlmZWW_PmMk','gform:1FAIpQLSdTN0si4iPmqiEiVfR4eBaNaJQ_0A1dQSXXsZsg2E99de_RlQ','gshort:zHdFxKXixj6TedqGA'],
      announcedAt='2026-12-24',
      note='국민권익위원회 권익비전 신규 구독 · 좋아요 표시(1,676) · "1번! 초등학생 팀이…" 최애 챌린저 1번 응원 댓글 @jangbagunirob 0초 전 · 폼(1번·플랫폼 유튜브·@jangbagunirob·동의·이진호·010-5855-5709) → "응답이 기록되었습니다" · 발표 12/24'),
 dict(platform='유튜브', title='KT 스카이라이프 미국인 비니 Ep.02 댓글 이벤트 (TV로 공부해서 한국어 시험 보는 미국인)', prize='조선호텔 블랙 초코 케이크 (5명)', deadline='2026-12-27',
      url='https://www.youtube.com/watch?v=KDMZd53jIhw',
      keys=['yt:KDMZd53jIhw','url:youtube.com/watch?v=KDMZd53jIhw'],
      announcedAt='',
      note='KT 스카이라이프 신규 구독 · 좋아요 163→164 · 커플에게 영화 한 편 추천 댓글("은평구 새집에서 맞는 첫 연말, 두 분께 영화 \'라디오 스타\'를 추천합니다…") @jangbagunirob 0초 전 · 폼 없음 · 기간 12/17~12/27'),
 dict(platform='유튜브+네이버폼', title='현대그린푸드 위플맨 EP.3 더현대 서울 직원식당 편 댓글 이벤트', prize='크리스마스 베즐리 케이크 (추첨)', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=LdF6fvdn44I',
      keys=['yt:LdF6fvdn44I','url:youtube.com/watch?v=LdF6fvdn44I','nform:Hit5Izb9lGw'],
      announcedAt='',
      note='현대그린푸드 위플 신규 구독 · 좋아요 182→183 · "더현대 서울 직원식당이 갤러리처럼…" 댓글 @jangbagunirob 0초 전 · 폼 form.naver.com/response/Hit5Izb9lGw 무로그인 열림(동의·@jangbagunirob·소속 개인·이진호(010-5855-5709)) → "답변이 제출되었습니다" · 폼 안내상 기간 12.04~12.18'),
 dict(platform='유튜브', title='휴넷TV 고인물 고지식 EP.3 크리에이터 웨이비즘 편 댓글 이벤트', prize='메가MGC커피 아메리카노 교환권 (20명, 레이더 공지)', deadline='2026-12-20',
      url='https://www.youtube.com/watch?v=a662bkFMNoQ',
      keys=['yt:a662bkFMNoQ','url:youtube.com/watch?v=a662bkFMNoQ'],
      announcedAt='',
      note='휴넷TV 신규 구독 · 좋아요 354→355 · 고정댓글 조건대로 17:50 \'광고도 내 영상처럼\' 장면 소감+내가 콘텐츠로 만들고 싶은 이야기("아쉬운 점을 솔직하게 짚는 30초 리뷰") 댓글 @jangbagunirob · 폼 없음'),
 dict(platform='유튜브', title='배민외식업광장 배민쪽집게 Ep.6 주문취소 막는법 댓글 이벤트', prize='커피 상품권 1만원권 (10명)', deadline='2026-12-25',
      url='https://www.youtube.com/watch?v=juWgYEt90z8',
      keys=['yt:juWgYEt90z8','url:youtube.com/watch?v=juWgYEt90z8'],
      announcedAt='',
      note='배민외식업광장 신규 구독 · 좋아요 147→148 · 손님 입장 시청 소감 댓글(주문취소 2회 시 영업 중단·\'바쁨\' 상태로 조리시간 10~20분 조정, 6:26 요약 정리) @jangbagunirob 0초 전 · 폼 없음(설문 이벤트는 파트너 비즈회원 로그인 전용이라 미참여) · 기간 12/18~12/25, 대댓글 개별 공지'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']):
        print('skip dup', e['title']); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']=e.get('announcedAt',''); e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':e.get('announcedAt','')}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['won']=sum(1 for x in d['entries'] if x.get('result')=='당첨')
s['lost']=sum(1 for x in d['entries'] if x.get('result')=='미당첨')
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T12:30:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

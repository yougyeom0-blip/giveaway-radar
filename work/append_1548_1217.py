import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='기술사TV 선한 댓글 이벤트 (홍종철 기술사 10관왕)', prize='커피 쿠폰 (10명)', deadline='2026-12-17',
      url='https://www.youtube.com/watch?v=JLemgRz8U5E',
      keys=['yt:JLemgRz8U5E','title:기술사tv선한댓글이벤트'],
      note='구독 기존 · 16년 9개월 도전·10관왕 소감 댓글 0초 전(@jangbagunirob), 폼 없음'),
 dict(platform='유튜브', title='[일동제약그룹] 요리할건강 EP.4 연말 홈파티 구독자 이벤트', prize='치킨 기프티콘 (5명)', deadline='2026-12-17',
      url='https://www.youtube.com/watch?v=NpfMw2d6Tyw',
      keys=['yt:NpfMw2d6Tyw','title:요리할건강ep4연말홈파티'],
      note='구독·본 영상 시청 · 연말 계획(가족과 저녁, 티톡티 칵테일) 댓글 0초 전, 폼 없음'),
 dict(platform='유튜브', title='강원랜드 X GKL 사랑도 베팅이 되나요 EP.1 댓글 이벤트', prize='롯데리아 모바일 금액권 1만원 (5명)', deadline='2026-12-17',
      url='https://www.youtube.com/watch?v=Vt8UsfA1r7c',
      keys=['yt:Vt8UsfA1r7c','title:사랑도베팅이되나요ep1'],
      note='예상 커플 매칭(이상국·박소영) 댓글 0초 전, 공유는 선택이라 생략'),
 dict(platform='구글폼', title='2026 남원 IC 명칭 변경 시민 의견 수렴 이벤트', prize='다이소 모바일 금액권 5천원권(55명)·메가커피 아메리카노(100명)', deadline='2026-12-21',
      url='https://forms.gle/344j7YEDPpdFkzAeA',
      keys=['gle:344j7YEDPpdFkzAeA','gform:1FAIpQLSfBu5zyvQTdu1umH9byqRknjWbYyJOuUHhq6Mm-Q6PMef2qoA'],
      note='찬성(국보 승격 기념·길찾기 편의) 선택 + 표지·내비 안내 의견 · 거주지 경상남도 진주시 사실대로 → 응답 기록'),
 dict(platform='인스타그램', title='하겐다즈 크리스마스 한정판 소원 댓글 이벤트', prize='크리스마스 케이크 등 (5명)', deadline='2026-12-17',
      url='https://www.instagram.com/p/DgzWvi0yhBT/',
      keys=['insta:DgzWvi0yhBT'],
      note='@hagendazskr 팔로우·게시물 좋아요(2,562) · 새해 소원 댓글 0초 전, 태그는 선택이라 생략'),
 dict(platform='구글폼', title='월간 [통상] 12월 퀴즈 EVENT', prize='커피 기프티콘 (10명)', deadline='2026-12-31',
      url='https://forms.gle/XLTfK7MViU1tvqmx5',
      keys=['gle:XLTfK7MViU1tvqmx5','gform:1FAIpQLScOnW3xys3HdnMbbLmEPsfjemUeR-AeHGpK2WkqHhEvIYTkGw'],
      note='낱말퍼즐 가로 탄소국경조정제도(CBAM)/세로 탄소누출 · 4지선다 ➍(미국산 철강·알루미늄 수입 확대) · 동의 2건 → 응답 기록'),
 dict(platform='구글폼', title='2026 용인문화재단 5대사업을 뽑아주세요!', prize='이디야 밀크티 (50명)', deadline='2026-12-22',
      url='https://docs.google.com/forms/d/e/1FAIpQLSfP2EzC7thLffWeKJUJoIiLKqKFC65vWmEn-yoJP9_5awKNBg/viewform',
      keys=['gform:1FAIpQLSfP2EzC7thLffWeKJUJoIiLKqKFC65vWmEn-yoJP9_5awKNBg'],
      note='2026 조아용 시민퍼레이드 선택 · 이진호·010-5855-5709·3자 동의 → "참여해주셔서 감사합니다"'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-17'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
# 보완 기록
for e in d['entries']:
    if e['no']==861:
        e['note']=e['note'].replace('인스타 게시물 좋아요는 미실행','')+' | 12/17 보완: @cyberedu_keis 이벤트 게시물(Dg6KmKCztIZ) 좋아요 완료'
    if e['no']==844:
        e['note']=e['note'].replace('인스타 팔로우 조건 미이행','')+' | 12/17 보완: 인스타 핸들 @gobchanggo_official 확인 후 팔로우 완료'
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', max(x['no'] for x in d['entries']), s)

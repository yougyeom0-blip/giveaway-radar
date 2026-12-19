import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='[박한별하나 ParkHanByul] 제주 동백마을에서 만난 특별한 파스타🌺(+구독자 이벤트🎁)',
      prize='하루나 ABC 팩클렌저 · 글로우 크림&세럼 세트 (10명)',
      deadline='2026-12-20', url='https://www.youtube.com/watch?v=DoqApklEiRY',
      keys=['yt:DoqApklEiRY','title:박한별하나제주동백마을특별한파스타'],
      announcedAt='',
      note='박한별하나 신규 구독·좋아요 235→236 · 고정댓글 조건대로 기억에 남은 장면(방앗간에서 동백씨 기름 짜는 장면) 댓글 @jangbagunirob 0초 전 노출 확인 · 폼 없음 · 발표 미확인'),
 dict(platform='유튜브', title='🎄 크리스마스 잠옷 선물 증정 🎁 마리끄 구독자 댓글 이벤트',
      prize='마리끄 뤼르 스트라이프 기모 파자마 (2명)',
      deadline='2026-12-20', url='https://www.youtube.com/watch?v=Wz4FVBODPHc',
      keys=['yt:Wz4FVBODPHc','title:마리끄크리스마스잠옷선물증정'],
      announcedAt='2026-12-21',
      note='마리끄 신규 구독·좋아요 422→423 · 크리스마스 쇼츠에서 가장 마음에 드는 점(엄마·아들 같은 스트라이프 잠옷) 댓글 새로고침 0초 전 노출 확인 · 폼 없음 · 발표 12/21 고정댓글·게시글'),
 dict(platform='유튜브', title='[EVENT] 바다의 다꾸 첫 번째 구독자 감사 이벤트🎁',
      prize='다꾸 선물 세트 (2명)',
      deadline='2026-12-20', url='https://www.youtube.com/watch?v=9skf3m-1Sqw',
      keys=['yt:9skf3m-1Sqw','title:바다의다꾸첫번째구독자감사이벤트'],
      announcedAt='2026-12-21',
      note='바다의 다꾸 신규 구독·좋아요 166→167 · [이벤트 참여]+보고 싶은 테마(겨울 새벽 바다 다꾸) 댓글 0초 전 노출 확인 · 폼 없음 · 발표 12/21 커뮤니티'),
 dict(platform='유튜브', title='Ori오리의 소비로그 연말룩 댓글 구독자 이벤트 (~12/20)',
      prize='연말룩 소개 품목(프라다·샤넬 등) 선물 공지 참고',
      deadline='2026-12-20', url='https://www.youtube.com/watch?v=kFxtHQqlNPY',
      keys=['yt:kFxtHQqlNPY','title:Ori오리연말룩댓글구독자이벤트'],
      announcedAt='2026-12-20',
      note='Ori오리의 소비로그 신규 구독·좋아요 213→214 · 오늘 연말룩 원픽(누베르 스트라이프 니트×메이스 코듀로이 팬츠) 댓글 0초 전 노출 확인 · 폼 없음 · 발표 12/20 커뮤니티'),
 dict(platform='유튜브+구글폼', title='먹방브이로그) 일본갔다와서 터진입 틀어막기 힘들었다..! + 댓글이벤트 있음! (가오니의 메뉴판×작심닭)',
      prize='다이슨 에어스트레이트 1명 · 작심통살 3팩+작심통밥 3팩 10명 (11명)',
      deadline='2026-12-20', url='https://www.youtube.com/watch?v=jTrMO9Auo9k',
      keys=['yt:jTrMO9Auo9k','gform:1FAIpQLScNH5Dcznm8uyYluwXMvl0ezj-Nha_ABlj-T1jenERKM5cSQg','url:forms.gle/LP8hRaTwK9RJFHfd6'],
      announcedAt='2026-12-22',
      note='가오니의 메뉴판 신규 구독·좋아요 2,471→2,472 · [기대평] 누룽지백숙맛 원픽 댓글 @jangbagunirob 0초 전 노출 확인 · 구글폼(유튜브 @jangbagunirob·이진호·010-5855-5709·52779 주소·동의) → "응답이 기록되었습니다" · 발표 12/22 개별 문자'),
 dict(platform='인스타그램', title='사조펫 유튜브 구독자 1,000명 돌파 기념 EVENT',
      prize='네이버페이 3만원 · 다이소 상품권 1만원 · 사조펫 벤티 케어 오메가3 (100명)',
      deadline='2026-12-20', url='https://www.instagram.com/p/DguJ6X3n0AZ/',
      keys=['insta:DguJ6X3n0AZ','title:사조펫유튜브구독자천명돌파기념'],
      announcedAt='',
      note='@sajopet 신규 팔로우·게시글 좋아요 1945→1946 · 구독자 천 명 돌파 축하 댓글 새로고침 0초 전 노출 확인(1015→1016) · 폼 없음'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup', e['title']); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-19'; e['result']='대기'; e['announcedAt']=e.get('announcedAt',''); e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':e.get('announcedAt','')}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['won']=sum(1 for x in d['entries'] if x.get('result')=='당첨'); s['lost']=sum(1 for x in d['entries'] if x.get('result')=='미당첨'); s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-19T11:33:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

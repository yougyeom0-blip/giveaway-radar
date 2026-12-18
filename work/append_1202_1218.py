import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='[성평등가족부] <레드:Scene> 1화 초성퀴즈 이벤트 (드라마 ｢로스쿨｣편)', prize='메가커피 1만 원권 (10명)', deadline='2026-12-20',
      url='https://docs.google.com/forms/d/e/1FAIpQLSeY6knqpLZpU9etGJZSWJ5S1anHWNUAcJa7Z3ayP94z6VKK7A/viewform',
      keys=['gform:1FAIpQLSeY6knqpLZpU9etGJZSWJ5S1anHWNUAcJa7Z3ayP94z6VKK7A','yt:9qspTjPkGK8'],
      announcedAt='2026-12-23',
      note='성평등가족부 신규 구독(벨) · 좋아요 171 · 정답 "레드플래그" 포함 시청 소감 댓글 @jangbagunirob 0초 전(최신순 목록 노출 확인) · 구글폼 2페이지(댓글 캡처·구독 캡처 업로드·유튜브 아이디 @jangbagunirob·이진호·(전화번호)·유의사항/개인정보 동의) → "응답이 기록되었습니다" · ⚠ 숫자가 들어간 첫 댓글은 게시 직후 목록에서 사라져(스팸 필터 추정) 숫자 없는 문장으로 재게시함 · 발표 12/23'),
 dict(platform='유튜브', title='아쿠아플라넷 신입사원 애칭 공모 이벤트 [SeeSeaTV x 아쿠아플라넷]', prize='메가MGC커피 딸기요거트 마카롱 (10명)', deadline='2026-12-20',
      url='https://www.youtube.com/watch?v=3hNb6rSh7gI',
      keys=['yt:3hNb6rSh7gI','url:youtube.com/watch?v=3hNb6rSh7gI'],
      announcedAt='',
      note='SeeSeaTV 씨씨티비 x 아쿠아플라넷 신규 구독(벨) · 좋아요 24→25 · 애칭 제안 댓글("새 식구 애칭으로 \'뽀득이\'를 제안해요…") @jangbagunirob 0초 전 · 폼 없음 · 참여조건 댓글에 애칭 제안(미팔로워 당첨 제외) · 당첨 12/21 개별 안내'),
 dict(platform='유튜브', title='[🎁댓글 이벤트] 양과자 X 건기남 - 건기남의 올레유러핀 댓글 나눔', prize='건기남의 올레유러핀 1박스 (총 30명)', deadline='2026-12-23',
      url='https://www.youtube.com/watch?v=1-_yXnwfdDQ',
      keys=['yt:1-_yXnwfdDQ','url:youtube.com/watch?v=1-_yXnwfdDQ'],
      announcedAt='',
      note='영양과학자 양과자·건기남TV 신규 구독(공동작업자 다이얼로그에서 두 채널 각각) · 좋아요 254→255 · 참여조건 "혈압" 포함 댓글 게시(유통기한·원산지 표기·시험 성적서 관련 소감) @jangbagunirob 0초 전 · 폼 없음 · 당첨자 커뮤니티 공지'),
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
d['generatedAt']='2026-12-18T12:55:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

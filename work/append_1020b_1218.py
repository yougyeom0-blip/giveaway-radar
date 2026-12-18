import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='[인문360] 유튜브 〈인문의 순간〉 감상평 이벤트 (#1 삶을 건네는 회고록)', prize='투썸플레이스 HOT 아메리카노 R 모바일 상품권 (10명)', deadline='2026-12-20',
      url='https://www.youtube.com/watch?v=W7Shic5QXLk',
      keys=['gform:1FAIpQLSdb5xyvzYZQ6rbhB4EY1NKmQ6bVCZREio9yEVpApXG0Twwdlw','yt:W7Shic5QXLk','url:youtube.com/watch?v=W7Shic5QXLk'],
      note='인문360 신규 구독(벨)·좋아요 107→108 · 〈인문의 순간〉 #1 삶을 건네는 회고록(10:18) 감상 댓글 @jangbagunirob 0초 전("40년 전에 쓰신 모과를 다시 꺼내 읽으시는 장면") · 폼(유튜브 @jangbagunirob·#1 체크·이진호·010-5855-5709·동의) → "응답이 기록되었습니다" · 발표 12/22', announcedAt='2026-12-22'),
 dict(platform='구글폼', title='2026년 사학연금 홈페이지 설문 조사', prize='CU 모바일상품권 5,000원권 (100명)', deadline='2026-12-26',
      url='https://docs.google.com/forms/d/e/1FAIpQLSfVSeYPOrABWDn0Dhf2a95o6TTPILGi37gvE3tTfShE99QkCQ/viewform',
      keys=['gform:1FAIpQLSfVSeYPOrABWDn0Dhf2a95o6TTPILGi37gvE3tTfShE99QkCQ'],
      note='무로그인 19페이지 설문 · 소속 기타(일반인(비가입자))·남자·30대·휴대폰·방문 1회·구글 검색 유입·홈페이지 미이용(본 적 없음) 분기로 3→9→15→18→19페이지 · 홈페이지 기대사항·개선의견 주관식 · 성명 이진호·010-5855-5709 제출 → 기록 완료 · 발표 12/29', announcedAt='2026-12-29'),
 dict(platform='구글폼', title='초성으로 만나는 버추얼 새만금 퀴즈 이벤트', prize='스타벅스 e카드 교환권 1만원권 (25명)', deadline='2026-12-20',
      url='https://forms.gle/5p1mWZrfA6e1KXrL6',
      keys=['gform:1FAIpQLSdd1h8A5NpWHbSsxkAY1lDa3kyrNvzK6pRlFIbAQuq74N-v2g'],
      note='초성 ㅁㄹㅇ ㅅㅁㄱ → "미래의 새만금" 제출 · 이진호·010-5855-5709·인스타 yougyeom0·동의 → "응답이 기록되었습니다"'),
 dict(platform='유튜브+구글폼', title='[광명시] 댕냥이도 반한 돔구장, 광명으로! 응원 댓글 이벤트 (네이버페이 1만원)', prize='네이버페이 포인트 1만원권 (38명)', deadline='2026-12-25',
      url='https://www.youtube.com/watch?v=O-hUScoNUL8',
      keys=['gform:1FAIpQLScT2Ik7cLqOcoxcYq1NuxhYAk60z0NZiR168z8trfoUBgReRw','yt:O-hUScoNUL8','url:youtube.com/shorts/O-hUScoNUL8'],
      note='광명시 신규 구독(벨)·좋아요 기존 · 댕냥이 돔구장 쇼츠 응원 댓글 @jangbagunirob 0초 전 · 폼(동의·@jangbagunirob·이진호·010-5855-5709·댓글 캡처 gwangmyeong_comment·구독 캡처 gwangmyeong_sub 업로드) → "응답이 기록되었습니다" · 발표 12/29', announcedAt='2026-12-29'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup', e['title'][:30]); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'
    e.setdefault('announcedAt',''); e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':e.get('announcedAt','')}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T11:50:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

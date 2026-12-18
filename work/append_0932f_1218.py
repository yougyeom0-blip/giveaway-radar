import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='[재정경제부] 경제 놀이터 OX 퀴즈 (2027 지역사랑상품권 5%p 특별할인)', prize='커피 쿠폰 (10명)', deadline='2026-12-23',
      url='https://www.youtube.com/post/UgkxQONXOvmb3jIBGWzTQ762kCejYVdnI76h',
      keys=['url:youtube.com/post/UgkxQONXOvmb3jIBGWzTQ762kCejYVdnI76h'],
      note='재정경제부 구독(오늘 신규) · 문제 "2027년부터 설·추석 기간 지역사랑상품권 5%p 특별할인 추가?" → 정답 O(정책브리핑 확인: 설·추석 각 1개월 5%p 추가, 권역별 최대 19%) · 정답·소감 댓글 @jangbagunirob 0초 전 · 발표 12/28 커뮤니티'),
 dict(platform='유튜브', title='[재정경제부] 경제 놀이터 초성퀴즈 (국내생산세액공제)', prize='커피 쿠폰 (10명)', deadline='2026-12-23',
      url='https://www.youtube.com/post/Ugkx7lR9KAuA6qcBSNsBKsTKsDDn_lP-AiDw',
      keys=['url:youtube.com/post/Ugkx7lR9KAuA6qcBSNsBKsTKsDDn_lP-AiDw'],
      note='초성 ㄱㄴㅅㅅㅅㅇㄱㅈ → 정답 국내생산세액공제(전략 품목 국내 생산·판매 기업 세액공제) · 정답 댓글 @jangbagunirob 0초 전 · 게시물에 기간 표기 없음(시리즈 12/17~12/23·발표 12/28 공지 형식) · 구독 조건은 오늘 신규 구독으로 충족'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-28'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-28'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T10:05:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

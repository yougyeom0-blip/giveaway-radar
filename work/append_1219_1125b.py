import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='인스타그램', title='애큐온캐피탈 캘린더 & 슈몽이 증정 EVENT (소중한 사람에게 따뜻한 한 줄 안부)',
      prize='2027 애큐온 캘린더 + 슈몽이 인형 키링 세트 (100명)',
      deadline='2026-12-20', url='https://www.instagram.com/p/Dg7By63hGeb/',
      keys=['insta:Dg7By63hGeb','title:애큐온캐피탈캘린더슈몽이증정'],
      announcedAt='',
      note='@acuon_capital 신규 팔로우·게시글 좋아요 450→451 · 고마운 지인 1명(@mychoinki_88) 태그 + 따뜻한 안부 댓글 게시 후 0초 전 노출 확인(540→541) · 태그 조건 이벤트라 최소 1명만 · 폼 없음'),
 dict(platform='유튜브+구글폼', title='집순이의 겨울일상 ...🧣, 보늬밤, 다이어리 셋업, 홈카페 그리고 소소한 구독자 이벤트 (인마이블루)',
      prize='ip-che 다이어리+직접만든 키링 또는 소장책+소품 세트 택1 (인원 미기재)',
      deadline='2026-12-20', url='https://www.youtube.com/watch?v=8MYc39LkDME',
      keys=['yt:8MYc39LkDME','gform:1FAIpQLScpod5el-6y3MwWWRFL0DHdGyZ6b-l2t3Nw3vC-68h75-mP3Q','url:docs.google.com/forms/d/e/1FAIpQLScpod5el-6y3MwWWRFL0DHdGyZ6b-l2t3Nw3vC-68h75-mP3Q'],
      announcedAt='2026-12-21',
      note='인마이블루 신규 구독·좋아요 46→47 · 구글폼(성함 이진호·주소 경상남도 진주시 상대로143번길 6 대명원룸 301호·010-5855-5709·희망 구성 선택1) → "응답이 기록되었습니다" · 댓글 조건 없음 · 발표 12/21 게시판'),
 dict(platform='인스타그램', title='소소선 연말결산 미션 댓글 (뱅크잇)',
      prize='[투썸플레이스] 떠먹는 스트로베리 초콜릿 생크림 기프티콘 (100명)',
      deadline='2026-12-20', url='https://www.instagram.com/p/DhCAGeyo-0-/',
      keys=['insta:DhCAGeyo-0-','title:소소선연말결산미션댓글'],
      announcedAt='',
      note='@bankit_official 팔로우(기존)·게시글 좋아요 2612→2613 · 소소선 미션 중 기억에 남은 것(일상 속 작은 수고에도 감사하기) 댓글 0초 전 노출 확인(2303→2304) · 폼 없음'),
 dict(platform='인스타그램', title='고객이 선택하는 올해의 SNS 철도크루 콘텐츠 (코레일 대구본부)',
      prize='배달의민족 5만원권 등 (75명)',
      deadline='2026-12-20', url='https://www.instagram.com/p/Dgv2LGAk1sS/',
      keys=['insta:Dgv2LGAk1sS','title:고객이선택하는올해의SNS철도크루콘텐츠'],
      announcedAt='',
      note='@korail_daegu_ 신규 팔로우·게시글 좋아요 1721→1722 · 요청 형식대로 1) 원픽 ⑭ 코레일+ 숨은 서비스 편 2) 바라는 콘텐츠 답한 댓글 0초 전 노출 확인(2466→2467) · 폼 없음'),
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
d['generatedAt']='2026-12-19T11:46:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='[나눔 이벤트] 대한민국에서 호신용품을 만든다는 것 (랫택 RATTAC × 호넷디펜스)', prize='슈아파이어 사이드킥 10개 + 호넷디펜스 스타일렛 비즈니스 1개', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=nuoLcGSR8bM',
      keys=['yt:nuoLcGSR8bM','url:youtube.com/watch?v=nuoLcGSR8bM'],
      announcedAt='',
      note='랫택 RATTAC·EDC LIFE 구독 · 좋아요 851 · 고정댓글 조건대로 받고 싶은 제품(스타일렛 비즈니스)+소감 댓글 @jangbagunirob 0초 전 · 폼 없음 · 기간 ~12/18'),
 dict(platform='유튜브+구글폼', title='[스쿨로그인 EP.4] 인천디자인고 패션디자인과 퀴즈 댓글 이벤트 (인천광역시교육청)', prize='GS25 모바일 상품권 5,000원 (총 20명)', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=3EuYTnYcsKQ',
      keys=['yt:3EuYTnYcsKQ','url:youtube.com/watch?v=3EuYTnYcsKQ','gform:1FAIpQLSe9yAaZiyAwIkmvdiZcQ0W2FLwKDOTqyfUGGvDy6RWqjAcibA'],
      announcedAt='2026-12-23',
      note='인천광역시교육청 신규 구독(벨)·좋아요 447→448 · 정답 "파우치" 포함 감상 댓글 @jangbagunirob 0초 전 · 구독 인증(종 아이콘)·댓글 캡처 2장 업로드 · 이름 이진호·(전화번호)·동의 → "기록되었습니다" · 발표 12/23'),
 dict(platform='유튜브', title='[🎁댓글이벤트] 서해리 vs 유다인 눈호강 골프 [핸디단속반] 아름다운cc', prize='신세계 상품권 5만원권 2명 (이벤트1) 외', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=h6DeidrNfWA',
      keys=['yt:h6DeidrNfWA','url:youtube.com/watch?v=h6DeidrNfWA'],
      announcedAt='',
      note='핸디단속반+릴수튜디오+골프천재오세인 구독(공동작업 다이얼로그에서 개별 구독) · 좋아요 555→556 · 응원 댓글 @jangbagunirob 0초 전 · 폼 없음 · ※하이프 버튼이 노출되지 않아 하이프 미실행 · 12/18 라이브 추첨'),
 dict(platform='유튜브', title='[추성웅] 가성비 끝판왕 레제 피규어 2종 리뷰 무료나눔 (본편)', prize='체인소맨 레제 피규어 (카페 레제) 1명', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=cTSW320ZwYs',
      keys=['yt:cTSW320ZwYs','url:youtube.com/watch?v=cTSW320ZwYs','yt:UL92U_G9zls'],
      announcedAt='2026-12-20',
      note='추성웅 구독 · 좋아요 222→223 · 고정댓글 지정 문구 "2번 가질래요" 정확히 입력(1인 1개) · 발표 12/20 밤 대댓글 · 쇼츠 UL92U_G9zls 고정댓글 안내로 본편에서 참여'),
 dict(platform='유튜브', title='"ADHD다! 공부 시키고 싶다!" 소아정신과 전문의 훈육법 책 나눔 (교집합 스튜디오)', prize='도서 『ADHD 어린이를 위한 일상생활 도감』 (10명)', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=itTi7jpfyQo',
      keys=['yt:itTi7jpfyQo','url:youtube.com/watch?v=itTi7jpfyQo'],
      announcedAt='2026-12-19',
      note='교집합 스튜디오 신규 구독 + 알림 전체 설정 · 좋아요 362→363 · 정답 "칭찬" 포함 감상 댓글 0초 전 · 폼 없음 · 발표 12/19 게시물'),
 dict(platform='유튜브', title='[Muk-log] 리센느 PULSE 앨범 크리스마스 나눔 이벤트 (먹테이블)', prize='리센느 PULSE 스탠다드 앨범 + 포토카드 3종 세트 (총 5세트)', deadline='2026-12-20',
      url='https://www.youtube.com/watch?v=Oj6g6TPD0qc',
      keys=['yt:Oj6g6TPD0qc','url:youtube.com/watch?v=Oj6g6TPD0qc'],
      announcedAt='2026-12-21',
      note='먹테이블 신규 구독·좋아요 72→73 · 조건대로 댓글 맨 앞 [원이] + 크리스마스 응원 메시지 1초 전(1인 1댓글) · CU 반값택배 수령 가능 · 폼 없음 · 발표 12/21 18:00 고정댓글'),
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
d['generatedAt']='2026-12-18T14:50:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

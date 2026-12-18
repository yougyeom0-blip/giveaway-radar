import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='삼성바이오로직스 2027년 맞이 새해 목표 댓글 이벤트 (프로들의 이중생활 Ep.5)', prize='아이스 아메리카노 기프티콘 (추첨)', deadline='2026-12-22',
      url='https://www.youtube.com/watch?v=aN2Y8L4sE78',
      keys=['yt:aN2Y8L4sE78','url:youtube.com/watch?v=aN2Y8L4sE78'],
      announcedAt='2026-12-23',
      note='삼성바이오로직스 신규 구독 · 좋아요 298→299 · 새해 목표 댓글(2027 정보처리기사 실기 도전 + 진주 남강 자전거길 주말 완주) @jangbagunirob 0초 전 · 폼 없음 · 참여조건 구독+새해 목표 댓글, ※공개 구독 설정 요구(계정 공개 설정은 변경하지 않음) · 발표 12/23'),
 dict(platform='유튜브', title='CH.이노엔 걸으니기부니좋다 EP.8 퀴즈 이벤트 (인왕산·김해준)', prize='세븐일레븐 모바일 상품권 5,000원권 (10명)', deadline='2026-12-22',
      url='https://www.youtube.com/watch?v=G8M0V7BvHUg',
      keys=['yt:G8M0V7BvHUg','url:youtube.com/watch?v=G8M0V7BvHUg'],
      announcedAt='2026-12-24',
      note='CH.이노엔 구독 기존(맞춤설정 알림) · 좋아요 192→193 · 정답 "1번 날개" + 시청 소감 댓글 @jangbagunirob 1초 전 · 폼 없음 · 발표 12/24 개별 답글, 경품 발송 27.1.13~15'),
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
d['generatedAt']='2026-12-18T13:10:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

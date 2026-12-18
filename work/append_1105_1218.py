import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='이순채 [Q가 없는 QnA 그리고 구독자 이벤트] 댓글 이벤트', prize='이삭토스트 1만 원 금액권 (총 100명 = 랜덤 90명 + 순채 PICK 10명)', deadline='2026-12-27',
      url='https://www.youtube.com/watch?v=r44nwfu18Nc',
      keys=['yt:r44nwfu18Nc','url:youtube.com/watch?v=r44nwfu18Nc'],
      announcedAt='2026-12-28',
      note='이순채 채널 신규 구독 · 좋아요 41,375 유지 · "이삭에서 오래 일하시는 모습…위생 챙기시는 손놀림까지 배울 게 많네요" 감상 댓글 @jangbagunirob 0초 전 확인 · 폼 없음 · 당첨 발표 12/28 커뮤니티, 발송 2027-01-08'),
 dict(platform='유튜브', title='교보증권 머니텐 [IT, 잘 보영] 8화 댓글 이벤트 (크리스마스 트리 조명 속 반도체)', prize='교보문고 기프트카드 (3명)', deadline='2026-12-23',
      url='https://www.youtube.com/watch?v=vpCKbJ8eudQ',
      keys=['yt:vpCKbJ8eudQ','url:youtube.com/watch?v=vpCKbJ8eudQ'],
      announcedAt='2026-12-24',
      note='머니텐 채널 신규 구독 · 좋아요 254→255 · 다음 편 주제 제안 댓글("형광체 섞어서 하얀 빛 색온도 맞춘다는 대목…다음 편은 인버터 가전이 전기 아끼는 원리로") @jangbagunirob 0초 전 · 폼 없음 · 당첨 발표 12/24 커뮤니티'),
 dict(platform='유튜브', title='BeFM Kids 전래동화·캐럴 댓글 이벤트 (팥죽할머니와 호랑이 / Let It Snow)', prize='선물 (경품 미표기, 추첨 / 댓글·실시간 채팅 청취평)', deadline='2026-12-22',
      url='https://www.youtube.com/watch?v=jBbOv3OtskI',
      keys=['yt:jBbOv3OtskI','url:youtube.com/watch?v=jBbOv3OtskI'],
      announcedAt='',
      note='BeFM Kids 신규 구독 · 좋아요 30 유지 · "팥죽할머니와 호랑이 이야기를 영어로 들으니 차분하게 잘 들리네요…밤에 아이랑 같이 듣기 딱이네요" 댓글 @jangbagunirob 0초 전 · 폼 없음 · 영상 설명에 당첨 발표일 미기재'),
 dict(platform='유튜브', title='교보문고 (핸드크림 증정) 2026 소설가 50인·시인 50인이 뽑은 올해의 소설&시', prize='핸드크림 (50명)', deadline='2027-01-10',
      url='https://www.youtube.com/watch?v=ir0T9IpP2bw',
      keys=['yt:ir0T9IpP2bw','url:youtube.com/watch?v=ir0T9IpP2bw'],
      announcedAt='',
      note='교보문고 구독 기존(알림 설정 상태) · 좋아요 228→229 · "판매 순위가 아니라 동료 작가들이 서로의 책을 읽고 고른 목록이라…" 감상 댓글 @jangbagunirob 0초 전 · 폼 없음'),
 dict(platform='유튜브', title='교보문고 (이벤트) 시인은 책에 어떤 밑줄을 그을까? 유희경 시인 리드윗미', prize='경품 미표기 (교보문고 이벤트, 25명 추첨)', deadline='2026-12-27',
      url='https://www.youtube.com/watch?v=ucjVuNmDsNs',
      keys=['yt:ucjVuNmDsNs','url:youtube.com/watch?v=ucjVuNmDsNs'],
      announcedAt='',
      note='교보문고 구독 기존 · 좋아요 522→523 (하이프 버튼 미노출) · "올해 읽은 책 중에서는 양귀자 작가의 『모순』이 가장 오래 남았습니다…" 댓글 @jangbagunirob 0초 전 · 폼 없음'),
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
d['generatedAt']='2026-12-18T12:50:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

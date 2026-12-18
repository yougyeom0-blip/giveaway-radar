import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='구글폼', title='2026 용인문화재단 5대사업을 뽑아주세요!', prize='이디야 밀크티 (50명)', deadline='2026-12-22',
      url='https://docs.google.com/forms/d/e/1FAIpQLSfP2EzC7thLffWeKJUJoIiLKqKFC65vWmEn-yoJP9_5awKNBg/viewform',
      keys=['gform:1FAIpQLSfP2EzC7thLffWeKJUJoIiLKqKFC65vWmEn-yoJP9_5awKNBg'],
      note='무로그인 구글폼 · 우수사업 "2026 조아용 시민퍼레이드" 선택 · 이진호·010-5855-5709·3자 개인정보 동의 → "참여해주셔서 감사합니다" · 발표 12/28', announcedAt='2026-12-28'),
 dict(platform='네이버폼', title='[이코노믹리뷰 1343호] 당신의 OTT 취향은? (MOA 설문 이벤트)', prize='MOA 1개월 프리미엄 이용권 30명 + 아메리카노 모바일 쿠폰 30명 (60명)', deadline='2026-12-22',
      url='https://form.naver.com/response/H4ImpvWfLKU',
      keys=['nform:H4ImpvWfLKU','url:form.naver.com/response/H4ImpvWfLKU'],
      note='무로그인 네이버폼 22문항 · 중드 옥점추·콘텐츠 보유+구독료 중시·버티컬OTT 경험없음·구독의향 3·구독료 5~7천원·중드 시청 없음·숏드라마는 유튜브로 시청(1~3분·세로형)·MOA 처음 들어봄 · 이진호·01058555709·동의 → "답변이 제출되었습니다" · 발표 12/28', announcedAt='2026-12-28'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':e.get('announcedAt','')}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

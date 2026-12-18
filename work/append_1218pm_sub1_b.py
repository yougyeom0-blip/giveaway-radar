import json
P='sub1_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='한국교통안전공단 자동차 주행거리 통계 대국민 의견 설문조사 (교통안전TV)', prize='네이버페이 포인트 5,000원 (100명)', deadline='2026-12-18',
      url='https://forms.gle/pNj9rxWJKGv9x2Hp7',
      keys=['gform:1FAIpQLSdC2MxpVigjskfRGYDJH-iuMQombZXOLEFo3luyyHajUh0K5Q','gshort:pNj9rxWJKGv9x2Hp7','yt:kkW9eJUKt9k','url:youtube.com/watch?v=kkW9eJUKt9k','ytpost:Ugkxral1t7X6sZwOppcwSI90sf33MiYlQMG5'],
      announcedAt='2026-12-24',
      note='허니팁(@허니팁들·wkdghals0) 계정 확인 후 구독중·좋아요 확인 · 설문 1페이지(37.8km 선택·원하는 통계 3개 선택·주관식 응답) + 성명·연락처·동의 제출 → "응답이 기록되었습니다" · 당첨 12/24 발표'),
 dict(platform='구글폼', title='닥터스 퀴즈 대잔치 (2027 닥터스 매트 CM송 빈칸 퀴즈)', prize='네이버페이 포인트 10,000원 (100명)', deadline='2026-12-20',
      url='https://forms.gle/PFr8MnCmLtoPSA7P9',
      keys=['gform:1FAIpQLSfZUDKGKBCWY06BFy14tF0TnBvgvgPmgNT5215XdH-VTNWqaQ','gshort:PFr8MnCmLtoPSA7P9','yt:2lqdN2cm-EQ','url:youtu.be/2lqdN2cm-EQ','title:닥터스퀴즈대잔치'],
      announcedAt='2026-12-24',
      note='닥터스 매트 공식 유튜브 구독중·좋아요 57 · CM송 자려고 누웠는데 영상 가사 확인 → 정답 "1미리"·"전기세"·"배터리" · 구글폼 제출 → "응답이 기록되었습니다" · 노래자랑 영상 부문은 얼굴·SNS 업로드 필요라 제외 · 당첨 12/24, 지급 2027-01-11경'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']):
        print('skip dup', e['title']); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'
    e.setdefault('deadlineTime',''); e.setdefault('announcedAt','')
    order=['no','appliedAt','platform','title','prize','deadline','deadlineTime','url','result','announcedAt','note','keys']
    d['entries'].append({k:e[k] for k in order})
    d['byKey']=d.get('byKey',{})
    for k in e['keys']: d['byKey'][k]=no
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['won']=sum(1 for x in d['entries'] if x.get('result')=='당첨')
s['lost']=sum(1 for x in d['entries'] if x.get('result')=='미당첨')
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T13:05:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

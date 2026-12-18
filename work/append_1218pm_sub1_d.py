import json
P='sub1_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='네이버폼', title='2026년 한국소비자원(KCA) 혁신과제 국민 체감도 설문조사', prize='디지털 온누리상품권 2만원권 (60명)', deadline='2026-12-23',
      url='https://form.naver.com/response/78Jo0sCkMwQ',
      keys=['naverform:78Jo0sCkMwQ','title:2026KCA혁신과제국민체감도조사'],
      note='30대·소비자원 인지 있음 · 5점 척도 30여 문항(대체로 4~5점) + 개선의견 2건 + 동의·이름·연락처 제출 완료'),
 dict(platform='구글폼', title='2026년 경기도농수산진흥원 10대 사업 선정 및 2027년 사업 수요조사', prize='메가MGC커피 아메리카노 기프티콘 (50명)', deadline='2026-12-21',
      url='https://docs.google.com/forms/d/e/1FAIpQLSf9y29lrsF2QpPkBiu3j5f0kwpPaRRD6vOjMYAcI4tF80yqEg/viewform',
      keys=['gform:1FAIpQLSf9y29lrsF2QpPkBiu3j5f0kwpPaRRD6vOjMYAcI4tF80yqEg','title:경기도농수산진흥원10대사업선정'],
      note='10대 사업 5개 선택·선정이유 3개·2027 중점분야 3개·추가지원 3개·개선점 3개·자유의견(경남 거주·30대·남) + 개인정보 동의 제출 → "설문에 참여해 주셔서 감사합니다"'),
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

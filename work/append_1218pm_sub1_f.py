import json
P='sub1_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+인스타그램+구글폼', title='2026년 신용보증재단중앙회 SNS 채널 이용자 만족도 조사', prize='네이버페이 포인트 10,000원 (500명)', deadline='2026-12-22',
      url='https://forms.gle/Dq1HSZrZS29YW9qcA',
      keys=['gform:1FAIpQLSfD_vhAOyhOeTG6XLBX1EEtLXCABK9q1mGhHM_Wc5ywz63zHg','gshort:Dq1HSZrZS29YW9qcA','yt:@koreg_tv','insta:koreg_official'],
      note='허니팁(@허니팁들)으로 신용보증재단중앙회(@koreg_tv) 신규 구독 + @jamesgyeom으로 인스타 @koreg_official 신규 팔로우, 화면 캡처 2장 업로드 · 만족도 설문 8페이지(30여 문항) + 이름·연락처 제출 → "응답이 기록되었습니다"'),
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
d['generatedAt']='2026-12-18T13:15:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

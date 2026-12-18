import json
P='sub1_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+네이버폼', title='2026 광진구시설관리공단 유튜브 "구독" 이벤트', prize='커피쿠폰 (70명)', deadline='2026-12-22',
      url='https://form.naver.com/response/5GyipdFuKe8',
      keys=['naverform:5GyipdFuKe8','yt:@gwangjinfmc','title:광진구시설관리공단유튜브구독이벤트'],
      note='허니팁 계정으로 광진구시설관리공단(@gwangjinfmc) 신규 구독(구독중 화면 캡처 업로드) + 이름·연락처·동의 2건 제출 → "답변이 제출되었습니다"'),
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
d['generatedAt']='2026-12-18T13:08:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

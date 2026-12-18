import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='구글폼', title='도전! 광업 골든벨 (광업인의 날 제정 기념 퀴즈)', prize='1만원 커피쿠폰 (다득점자 중 25명)', deadline='2026-12-18',
      url='https://docs.google.com/forms/d/e/1FAIpQLSebkfHZ0LBfUFfdbgPGJCgOKxMQyjkelrEjsurqVpAWXiHe9Q/viewform',
      keys=['gform:1FAIpQLSebkfHZ0LBfUFfdbgPGJCgOKxMQyjkelrEjsurqVpAWXiHe9Q'],
      note='무로그인 OX·객관식 5문항 · 1 O·2 X·3 석회석·4 핵심광물·5 광업법 → **채점 100/100(5문항 전부 맞음)** · 이진호·010-5855-5709 제출 · 문항당 20점'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

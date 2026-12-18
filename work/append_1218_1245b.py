import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='[굿즈 이벤트🎁] 2026 겨레말 소식통 (겨레말큰사전남북공동편찬사업회)', prize='겨레말 키캡 선물세트 7명 + 겨레말 선물세트 10명 (총 17명)', deadline='2026-12-27',
      url='https://www.youtube.com/watch?v=kDeWDIPWxkM',
      keys=['yt:kDeWDIPWxkM','url:youtube.com/watch?v=kDeWDIPWxkM'],
      announcedAt='2026-12-28',
      note='겨레말큰사전남북공동편찬사업회 신규 구독(벨)·좋아요 250→251 · 가장 기억에 남는 소식(《겨레말작은사전》 전자책)+시청 소감 댓글 @jangbagunirob 0초 전 · 폼 없음 · 발표 12/28 커뮤니티'),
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
d['generatedAt']='2026-12-18T16:05:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

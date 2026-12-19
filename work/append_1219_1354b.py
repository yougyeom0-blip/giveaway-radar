import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='인생 위로 트로트 1부 구독자 1,700명 감사 댓글 이벤트 (~12/30)',
      prize='모바일 커피 쿠폰 또는 파리바게뜨 5,000원권 · 5명', deadline='2026-12-30',
      url='https://www.youtube.com/watch?v=2XWT2gyR2Po',
      keys=['yt:2XWT2gyR2Po','title:인생위로트로트1부구독자1700명감사댓글이벤트'],
      announcedAt='2027-01-02',
      note='정직한시민 구독(기존) · "3번 흔적이 남았네" 한 줄 소감 댓글 @jangbagunirob 0초 전 확인 · 구독·좋아요 요구 없음(댓글만) · 폼 없음 · 참여 12/16~12/30 · 발표 2027/1/2 커뮤니티+고정댓글 · 2부 LXE7_jWv4J8 별도'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup', e['title']); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-19'; e['result']='대기'; e['announcedAt']=e.get('announcedAt',''); e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':e.get('announcedAt','')}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['won']=sum(1 for x in d['entries'] if x.get('result')=='당첨'); s['lost']=sum(1 for x in d['entries'] if x.get('result')=='미당첨'); s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
s['withAnnounce']=sum(1 for x in d['entries'] if x.get('announcedAt'))
today=d.get('today','2026-12-19')
s['announcePassed']=sum(1 for x in d['entries'] if x.get('announcedAt') and x['announcedAt']<today and x.get('result')=='대기')
d['entries'].sort(key=lambda x: -x['no'])
d['generatedAt']='2026-12-19T14:28:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

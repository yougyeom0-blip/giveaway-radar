import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='인스타그램', title='연말 문화행사 3곳 댓글로 컴포즈 만원 받자 이벤트 (제주인놀다)',
      prize='컴포즈커피 모바일 금액권 1만원권 (84명)',
      deadline='2026-12-21', url='https://www.instagram.com/p/DhCw1I9E1wa/',
      keys=['insta:DhCw1I9E1wa','title:제주인놀다연말문화행사3곳댓글'],
      announcedAt='2026-12-24',
      note='@jejunolda 신규 팔로우·게시글 좋아요 879→880 · 요청대로 연말에 보고 싶은 문화행사 3가지(김만덕, 기록이 되다·이순려 개인전 홈잉·제주 파빌리온 하나의 오름들) 댓글 0초 전 노출 확인(884→885) · 폼 없음 · 발표 12/24'),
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
d['generatedAt']='2026-12-19T12:02:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

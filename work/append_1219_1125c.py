import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='인스타그램', title='2026 얼박사 MIX&MAX 하이라이트 (박카스 얼박사)',
      prize='얼박사 또는 얼박사 제로 1박스(24개입) (100명)',
      deadline='2026-12-20', url='https://www.instagram.com/p/DgzQOVUiGYH/',
      keys=['insta:DgzQOVUiGYH','title:2026얼박사MIX&MAX하이라이트'],
      announcedAt='',
      note='얼박사(박카스) 인스타그램 신규 팔로우·게시글 좋아요 3409→3410 · 2027년 얼박사와 함께하고 싶은 순간 댓글 0초 전 노출 확인(2057→2058) · 폼 없음'),
 dict(platform='유튜브', title='(댓글이벤트🎁) 겨울느낌 청순 촉촉 메이크업 grwm | 차곡차곡 쌓아올리는 부드러운 핑크 안색 (장윤슬)',
      prize='뷰티시스 앰플 4종 트라이얼 키트 (10명)',
      deadline='2026-12-20', url='https://www.youtube.com/watch?v=C6fdzHUFnVo',
      keys=['yt:C6fdzHUFnVo','title:장윤슬겨울느낌청순촉촉메이크업grwm'],
      announcedAt='2026-12-21',
      note='장윤슬 Jang Yoonseul 신규 구독·좋아요 83→84 · 뷰티시스 앰플이 필요한 사연 댓글 @jangbagunirob 0초 전 노출 확인 · 폼 없음 · 발표 12/21 유튜브 커뮤니티'),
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
d['generatedAt']='2026-12-19T11:55:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='Sh수협은행 〈출근했수협〉 댓글 이벤트', prize='배달플랫폼 3만 원권 상품권 (3명)', deadline='2026-12-18',
      url='https://www.youtube.com/post/UgkxVk-ztG9yg_sEUiB30UufbaqCty5WkR3o',
      keys=['yt:imXivjzI5Nw','url:youtu.be/imXivjzI5Nw','url:youtube.com/post/UgkxVk-ztG9yg_sEUiB30UufbaqCty5WkR3o'],
      note='Sh수협은행 구독 기존·좋아요 624→625 · 커뮤니티 게시물 안내대로 본편 〈출근했수협〉 EP.02 양화갈매기(imXivjzI5Nw)에 타임라인(5:16 점장 "목소리 더 예쁘게"→창구 톤으로 "어서 오세요" 재연습)+감상평 댓글 @jangbagunirob 0초 전 · 폼 없음 · 당첨 발표 12/21(월) Sh수협은행 커뮤니티'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-21'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-21'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T09:40:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='[화성시] 2026 화성시 유튜브 채널 만족도조사 이벤트', prize='투썸플레이스 아이스 아메리카노 기프티콘 (50명)', deadline='2026-12-23',
      url='https://www.youtube.com/post/UgkxjoPn8HW3Am8pGoxr1iPCcYZGgit8VuL7',
      keys=['gform:1FAIpQLSfZVCAHtryHFDgpOGm1pAlaDXdMN5LVH0ZTsc4O640Oz-otLw','gshort:97qz8w3H4MkKfDMm7','url:youtube.com/post/UgkxjoPn8HW3Am8pGoxr1iPCcYZGgit8VuL7'],
      note='화성특례시·화성온TV 구독(신규)·게시물 좋아요 기존 · 만족도 조사 3페이지(010-5855-5709·남·30대·시정소식+화성 지식·정보형 쇼츠·신뢰 정보·대체로 만족·실용정보+숏폼·관광명소+생활밀착 정책·자유의견) → "응답이 기록되었습니다" · 게시물에 참여완료 댓글 @jangbagunirob 0초 전 · 발표일 미표기(12/23 이후)'),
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
d['generatedAt']='2026-12-18T09:58:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='인스타그램+자체사이트', title='[킨도] 꿈꾸는 소원트리 — 가족 모두 건강하게', prize='시그니엘 서울 더라운지 LOUNGE CLASSIC 2인 이용권 1명 · 메가커피 아이스아메리카노 기프티콘 300명 (331명)',
      deadline='2026-12-27', url='https://www.instagram.com/p/DgeAaodnAka/',
      keys=['insta:DgeAaodnAka','url:kindohwish.co.kr','title:킨도꿈꾸는소원트리'],
      announcedAt='2026-12-29',
      note='@kindoh_official_kr 신규 팔로우·좋아요 1075→1076 · kindohwish.co.kr에서 소원 등록(이진호·***-****-****·타이틀 "가족 모두 건강하게"·소원 89자) → "가족 모두 건강하게" 오너먼트 생성·목록 노출 확인 · 공유 이벤트(인스타 피드 게시·태그)는 미참여 · 발표 2026-12-29'),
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
d['generatedAt']='2026-12-19T11:19:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

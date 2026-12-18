import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='[재정경제부] 뉴스, 왜? 2화 영상 시청 이벤트', prize='생활용품 모바일 금액권 1만원 모바일쿠폰 (30명)', deadline='2026-12-22',
      url='https://www.youtube.com/post/Ugkxq0X9T-xTOdsouJ1nODQ5DdBs34-RT0gp',
      keys=['gform:1FAIpQLSeWVtUhsKGLkZlhBoxUdDV2LRrNhkdfFm0vB_92elaKLXIGtw','gshort:J4b3CJTqYxvBPsnJA','url:youtube.com/post/Ugkxq0X9T-xTOdsouJ1nODQ5DdBs34-RT0gp','yt:N6aWkJdTTus'],
      note='재정경제부 유튜브 구독(신규·구독중 캡처 moef_sub) · 영상 N6aWkJdTTus 좋아요 413→414 · 게시물에 "반도체 호황 온기가 모든 기업·일자리로 이어지지 않는다/서비스산업 육성" 감상 댓글 @jangbagunirob 0초 전(숫자 나열 첫 댓글은 게시 직후 목록에서 사라져 간결문으로 재등록·최신순 확인) · 폼 @jangbagunirob·010-5855-5709 + 구독샷·댓글샷 업로드·동의 2건 → "응답이 기록되었습니다" · 발표 12/28'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-28'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-28'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T09:45:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

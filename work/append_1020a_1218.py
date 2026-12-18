import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='[대구 남구청] 2026 웹드라마 시청 이벤트 - 시즌2 4편 (안지랑곱창골목)', prize='치킨·커피 교환권 (21명)', deadline='2026-12-21',
      url='https://www.youtube.com/watch?v=eYg1kNADN84',
      keys=['gform:1FAIpQLSeUJm2UiYACGYdcGN32KrTtosFN4Cc0CxZ3aCokrD86GzYEZw','yt:eYg1kNADN84','url:youtube.com/watch?v=eYg1kNADN84'],
      note='남다르게구석구석 신규 구독(알림 벨)·좋아요 279→280 · 안지랑곱창골목 4편 감상 댓글 @jangbagunirob 0초 전 · 구글폼(동의·이진호·010-5855-5709·@jangbagunirob·영상 시청 캡처·댓글 캡처 업로드) → "응답이 기록되었습니다"'),
 dict(platform='유튜브+구글폼', title='2026 우수기업 인터뷰 EP.3 블루타일랩편 유튜브 시청 & 응원 댓글 이벤트 (연구개발특구진흥재단)', prize='맘스터치 간장마늘 빅싸이순살 (15명)', deadline='2026-12-20',
      url='https://www.youtube.com/watch?v=i6eWyXK21sk',
      keys=['gform:1FAIpQLScl5MWZqlTMAXAAqg2J9gQf6uhbH7wldKjr6x_1530yKJBUDA','yt:i6eWyXK21sk','url:youtube.com/watch?v=i6eWyXK21sk'],
      note='연구개발특구진흥재단 신규 구독(벨)·좋아요 681→682 · 펨토초 레이저 국산화·멀티포톤 현미경 내용 담은 응원 댓글 @jangbagunirob 0초 전 · 폼(구독 캡처 bluetile_sub2·댓글 캡처 bluetile_comment 업로드·이진호·010-5855-5709·@jangbagunirob·동의) → "응답이 기록되었습니다" · 발표 12/23'),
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
d['generatedAt']='2026-12-18T11:50:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브', title='하이샷파크골프 아카데미 구독자 댓글 이벤트 — 엑트온 이지무브 V2 (~12/22)',
      prize='엑트온 이지무브 V2 파크골프화 · 5명', deadline='2026-12-22',
      url='https://www.youtube.com/watch?v=f_uoVrExBdU',
      keys=['yt:f_uoVrExBdU','title:하이샷파크골프아카데미구독자댓글이벤트엑트온이지무브V2'],
      announcedAt='2026-12-25',
      note='하이샷파크골프 아카데미 구독(기존)·좋아요 357→358 · 영상 속 숨은 키워드 세 가지 "엑트온 이지무브 V2, 경량화, 가성비" 포함 응원 댓글 @jangbagunirob 0초 전 확인 · 폼 없음 · 참여 12/08~12/22 · 발표 12/25 커뮤니티'),
 dict(platform='유튜브', title='대한민국정부 〈우리 아빠는〉 영상 댓글 이벤트 — 국가정상화 프로젝트 (~12/20)',
      prize='장보기상품권 3만원(5명)·문화상품권 1만원(10명)·커피상품권 3천원(100명)', deadline='2026-12-20',
      url='https://www.youtube.com/watch?v=puGIoK3RWOw',
      keys=['yt:puGIoK3RWOw','title:대한민국정부우리아빠는영상댓글이벤트국가정상화프로젝트'],
      announcedAt='2026-12-28',
      note='대한민국정부 구독(기존·맞춤설정 알림)·좋아요(기존 pressed) · 1:07 교복 가게 장면·부모님 모습·국가정상화 프로젝트와 공무원 응원 댓글 @jangbagunirob 0초 전 확인 · 폼 없음 · 참여 10/29~12/20 · 발표 12/28 고정댓글'),
 dict(platform='유튜브', title='IBK탐구생활 15탄 ATM 거울 댓글 이벤트 (~12/27)',
      prize='메가커피 골드망고스무디 · 5명', deadline='2026-12-27',
      url='https://www.youtube.com/watch?v=mC5USoRnsuw',
      keys=['yt:mC5USoRnsuw','title:IBK탐구생활15탄ATM거울댓글이벤트'],
      announcedAt='2026-12-28',
      note='IBK기업은행 구독(기존·맞춤설정 알림)·좋아요 532→533 · "본 적 있다!"+ATM 거울·키패드·훔쳐보기 방지 필름 소감 댓글 @jangbagunirob 0초 전 확인 · 폼 없음 · 참여 12/18~12/27 · 발표 12/28 대댓글'),
 dict(platform='유튜브', title='유보라TV 멜라니 아마로 콘서트 감상평 댓글 이벤트 (~12/28)',
      prize='스타벅스 아이스 아메리카노 Tall 기프티콘 · 10명', deadline='2026-12-28',
      url='https://www.youtube.com/watch?v=hcn8e0b-4yc',
      keys=['yt:hcn8e0b-4yc','title:유보라TV멜라니아마로콘서트댓글이벤트'],
      announcedAt='2026-12-29',
      note='유보라TV 구독(기존·맞춤설정 알림)·좋아요 183→184 · 멜라니 아마로 콘서트 감상평 댓글 @jangbagunirob 1초 전 확인 · 폼 없음 · 참여 12/18~12/28 · 발표 12/29 대댓글'),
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
d['generatedAt']='2026-12-19T14:20:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

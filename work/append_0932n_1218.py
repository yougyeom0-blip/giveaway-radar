import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='삼프로TV 리멤버앤컴퍼니 다큐멘터리 댓글&구독 이벤트 (채용 공고보다 커진 스카웃 시장)', prize='BBQ 황금올리브치킨+콜라 1.25L 쿠폰 (50명)', deadline='2026-12-20',
      url='https://www.youtube.com/watch?v=-gVr8yjOnhw',
      keys=['gform:1FAIpQLSeJ6nVHeTcbd3V0EbGDvWl3hLN1UCdPlXCjQsfi6i2WOYRI0A','gshort:48UimhkBBVWVizj28','yt:-gVr8yjOnhw','url:youtube.com/watch?v=-gVr8yjOnhw'],
      note='삼프로TV 3PROTV 신규 구독(구독중 캡처 3pro_channel_sub)·좋아요 691→692 · 닉네임 포함("세상의 모든 실화 @jangbagunirob") 스카우트 시장·프로필 A/B 소감 댓글 0초 전 · 폼(이진호·@jangbagunirob·010-5855-5709·구독 캡처 업로드·동의) → "응답이 기록되었습니다" · 1인 1회·경품 발송 최대 1달'),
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
d['generatedAt']='2026-12-18T10:45:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

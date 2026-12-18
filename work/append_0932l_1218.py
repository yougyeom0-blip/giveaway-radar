import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='틴즈 1주년 구독자 이벤트 (틴즈박스) - 여수람쥐 브이로그 감상 댓글', prize='틴즈박스 화장품 세트 60만원 상당 (20명)', deadline='2026-12-19',
      url='https://www.youtube.com/watch?v=kWaQKPh4n00',
      keys=['gform:1FAIpQLSdqjE9uiT7WeBNIF9wXwS2epEm_K6dV76a86PNWDthRy5uePA','gshort:RDnxGk16XZgjDUZS6','yt:kWaQKPh4n00','url:youtube.com/watch?v=kWaQKPh4n00'],
      note='틴즈 Tintz 신규 구독·좋아요 1,088→1,089 · 여수람쥐 브이로그 감상 소감 댓글 @jangbagunirob 0초 전 · 구글폼(동의·닉네임 "세상의 모든 실화"·핸들 @jangbagunirob·이진호·1993-04-28·010-5855-5709·진주 주소·52779) → "응답이 기록되었습니다" · 발표 12/21 고정 댓글 · 배송 2~14일'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-21'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-21'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T10:35:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

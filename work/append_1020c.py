import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
no=max(e['no'] for e in d['entries'])
e=dict(platform='유튜브', title='[영림] 영리한 외근 ep.06 도쿄 출장기 댓글 이벤트', prize='파리바게뜨 케이크 3만3천원 상당 (8명)', deadline='2026-12-23',
       url='https://www.youtube.com/watch?v=8x01Bie9HdQ',
       keys=['yt:8x01Bie9HdQ','url:youtube.com/watch?v=8x01bie9hdq'],
       note='YOUNGLIM 구독 유지·좋아요 261→262·가장 가보고 싶은 공간(OZONE) 댓글 1초 전. 폼 없음')
e['no']=no+1; e['appliedAt']='2026-12-17'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
d['entries'].append(e)
for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], max(x['no'] for x in d['entries']))

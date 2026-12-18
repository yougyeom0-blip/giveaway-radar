import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='산단공 브이로그 퀴즈 풀고 투썸커피 받자 이벤트 (한국산업단지공단)', prize='투썸플레이스 HOT 아메리카노 R (50명)', deadline='2026-12-22',
      url='https://www.youtube.com/post/UgkxGDjtpyXRxzZsuUZvdezpTAQ7NSINyc4u',
      keys=['gform:1FAIpQLSdWtcC7rtSN_wsCf21lG-5s1gtT9u1FfePBhTBJNmY_t07k8A','gshort:6CrmosfhMYQo7J166','url:youtube.com/post/UgkxGDjtpyXRxzZsuUZvdezpTAQ7NSINyc4u','yt:dXDqAqVF_lc','yt:NRxnwTv3cV0'],
      note='한국산업단지공단 신규 구독(구독중 캡처 kicox_sub) · 브이로그 1편(dXDqAqVF_lc 장혜원 주임)·2편(NRxnwTv3cV0 김진규 대리) 시청 · Q1 KICEF·Q2 구조고도화 + 이진호·010-5855-5709·동의 → 구독 인증샷 업로드 후 "응답이 기록되었습니다" · 발표 12/29'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-29'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-29'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T09:40:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='한국폴리텍대학 광주캠퍼스 SNS 이벤트 (유튜브 쇼츠 좋아요·저장)', prize='투썸플레이스 떠먹는 스초생+아메리카노R 2잔 (150명)', deadline='2026-12-18',
      url='https://www.youtube.com/shorts/y__8cP3wI28',
      keys=['gform:1FAIpQLSdR6Sz4Kwf4neN3FCoIcp_-wSIgBZvmnUQgdsMuGASvPFAKcA','yt:y__8cP3wI28','url:youtube.com/shorts/y__8cP3wI28'],
      note='유튜브 쇼츠 [낭만부부] 전액 무료 기술교육 영상 좋아요 612→613·저장됨 → 화면 캡처(polytech_shorts_crop) · 폼(유튜브 선택·캡처 업로드·이진호·010-5855-5709·동의 예) → "응답이 기록되었습니다" · 발표 12/21 문자'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-21'; e['deadlineTime']='23:59'
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-21'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T10:50:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

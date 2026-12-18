import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='교통보호국과 함께 만드는 안전한 길, 시청소감 이벤트 (한국교통안전공단 교통안전TV)', prize='배달의민족 모바일 상품권 1만원 (50명)', deadline='2026-12-20',
      url='https://www.youtube.com/post/UgkxC9Wm2ATejscy5QARafHpu3iTlo3dfI0B',
      keys=['gform:1FAIpQLSffKqO0AiOeOtHaaNj0lgZnbxZcaow-v-4F09cP3gXqi38MNg','gshort:gGgX1t5eMpQA5SHH9','url:youtube.com/post/UgkxC9Wm2ATejscy5QARafHpu3iTlo3dfI0B'],
      note='한국교통안전공단 교통안전TV 구독 상태 확인(구독합니다) · EP.4-1 스몸비 편 내용(이어폰 끼고 빨간불 횡단보도 건너는 장면·나단속 감독관) 감상 댓글 @jangbagunirob 0초 전 · 폼에 구독 인증샷(kotsa_sub)·댓글 인증샷(kotsa_comment2) 업로드 + 성명 이진호·@jangbagunirob·동의·확인 → "응답이 기록되었습니다" · 당첨 발표 12/22(연락처는 당첨 후 별도 폼)'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-22'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-22'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T09:40:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

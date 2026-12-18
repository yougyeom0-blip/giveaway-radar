import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='이용자 만족도 조사하고 도넛 기프티콘 받자 이벤트 (김포시)', prize='크리스피크림도넛 기프티콘 (30명)', deadline='2026-12-22',
      url='https://www.youtube.com/post/UgkxAkaDn1FvRx_smIHxItLL3VwlbVmVwP4M',
      keys=['gform:1FAIpQLScDsR5xUBzM_4FbQKb4pBB9NYgqqMe7vHIisDvXOvAzZmXUlw','gshort:ejXF7UcqiPTAzPMm6','url:youtube.com/post/UgkxAkaDn1FvRx_smIHxItLL3VwlbVmVwP4M'],
      note='김포시(@GimpoCity)·김포소식(@GimpoNews) 유튜브 신규 구독(구독중 2장 이어붙인 캡처 gimpo_sub_both) · 만족도 조사 7문항(30대·이번에 처음 시청·시청 경험 적어 판단 어려움·쇼츠 콘텐츠·2027 희망 관광/맛집+생활밀착 정보) + 휴대폰 010-5855-5709·동의 → "응답이 기록되었습니다" · 발표 12/23'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-23'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-23'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T09:50:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='인스타그램+구글폼', title='[별바다부산 × 버비] 별바다부산 산타우체국 | 2027 캘린더 증정 이벤트', prize='2027 탁상 캘린더 및 엽서 굿즈 (200명)',
      deadline='2026-12-28', url='https://www.instagram.com/p/Dg5y007kUVW/',
      keys=['insta:Dg5y007kUVW','gform:1FAIpQLSc45D0sW3pioP9DvzzHsMFi_hFIagvTnZXE9AGjl3N0emImBw','url:forms.gle/3edvCAvDXvEqHC42A','title:별바다부산산타우체국'],
      announcedAt='2027-01-06',
      note='@starrynightbusan 신규 팔로우·좋아요 349→350 · 댓글 "새해에는 부산 밤바다를 바라보며 소중한 사람들과 따뜻한 시간을 보내고 싶어요 🌊" 노출 확인 · 구글폼(yougyeom0·댓글 캡처 byeolbada_comment_proof.jpg·팔로우 캡처 byeolbada_follow_proof.jpg 업로드·이진호·***-****-****·경상남도 진주시 상대로143번길 6 대명원룸 301호·52779·동의) → "응답이 기록되었습니다" · 발표 2027-01-06'),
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
d['generatedAt']='2026-12-19T11:16:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max', no, s)

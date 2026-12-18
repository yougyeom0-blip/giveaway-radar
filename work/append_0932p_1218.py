import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='구글폼', title='2026년 함께학교 이용자 만족도 조사 (교육부·EBS)', prize='편의점 모바일 상품권 5,000원 (100명)', deadline='2026-12-21',
      url='https://docs.google.com/forms/d/e/1FAIpQLSdN4V48Uu7FZbzPlMogxyxXrI4RCx31qIGQZ5ve9L1_ZxNAsw/viewform',
      keys=['gform:1FAIpQLSdN4V48Uu7FZbzPlMogxyxXrI4RCx31qIGQZ5ve9L1_ZxNAsw'],
      note='무로그인 구글폼 11문항(일반·거의 이용하지 않음·정보/자료 활용 목적·보통·이용 경험 없음·2027 희망 3(정책제안·전문가상담·정책제안 공모전)·잘 모르겠음 2·편의성/의견수렴/콘텐츠 제공 강화·맞춤형 콘텐츠·현장 공유 공모전·개선 의견) + 010-5855-5709 → "설문이 제출되었습니다" · 발표 12/22 함께학교 공지'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']='2026-12-22'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':'2026-12-22'}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T10:55:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='네이버폼', title='"국가해양환경 온라인 교육센터(플랫폼)" 이용만족도 및 교육과정 설문조사 이벤트 (해양환경공단)', prize='투썸플레이스 케이크 10명 + 아메리카노 90명 (100명)', deadline='2026-12-29',
      url='https://form.naver.com/response/AfJ4VwFUBhq',
      keys=['nform:AfJ4VwFUBhq','url:form.naver.com/response/AfJ4VwFUBhq'],
      note='무로그인 네이버폼 25문항 한 페이지 · 플랫폼 이용경험 없음·소속 기타·경남·30~39세·일반자료 이용 · 사용성 14문항(그렇다/보통) · 2027 콘텐츠 형태 마이크로러닝 · 특강 주제 해양생물·갯벌·해양과학 · 주관식 갯벌 체험 일정 한눈에 제안 · 개인정보 2건 동의 · 이진호 / 010-5855-5709 → "답변이 제출되었습니다" · 발표 12/30', announcedAt='2026-12-30'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']): print('skip dup'); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':e.get('announcedAt','')}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

import json
P='sub1_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='네이버폼', title='12월 보훈문화 종합 포털 퀴즈 이벤트 (국가보훈부)', prize='모바일 상품권 (100명)', deadline='2026-12-22',
      url='https://form.naver.com/response/CkfCVXOWgEk',
      keys=['naverform:CkfCVXOWgEk','url:naver.me/GgUaxiw4','title:12월보훈문화종합포털퀴즈이벤트'],
      announcedAt='2026-12-23',
      note='Q1 초성 ㅂㅁㄱㅅ → 비밀결사(평양사단 학병 의거), Q2 초성 ㄱㅈㄷ → 김정득(흥남철수작전 영웅) · 개인정보·제3자 제공 동의, 이름·연락처 입력 제출 완료 · 발표 12/23'),
 dict(platform='유튜브+구글폼', title='찾아가는 양조장 유튜브 구독 이벤트', prize='올리브영 기프트카드 3만원(20명), 찾아가는 양조장 전용잔(50명) 추첨', deadline='2026-12-18',
      url='https://forms.gle/Y8Cbs5cMLHN6YB987',
      keys=['gform:1FAIpQLScCKeV1HJFHnMS8i1XMcCROj0U4LR5oI9SA1ca5zirl8h5UPw','gshort:Y8Cbs5cMLHN6YB987','yt:@visitksool'],
      note='허니팁(@허니팁들·wkdghals0) 계정으로 찾아가는양조장(@visitksool) 구독중 확인 · 구독중 화면 캡처 업로드 + 계정명 @허니팁들·동의 + 배송지 정보 제출 → "응답이 기록되었습니다"'),
]
no=max(e['no'] for e in d['entries'])
have={k for e in d['entries'] for k in e.get('keys',[])}
for e in E:
    if any(k in have for k in e['keys']):
        print('skip dup', e['title']); continue
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'
    e.setdefault('deadlineTime',''); e.setdefault('announcedAt','')
    order=['no','appliedAt','platform','title','prize','deadline','deadlineTime','url','result','announcedAt','note','keys']
    d['entries'].append({k:e[k] for k in order})
    d['byKey']=d.get('byKey',{})
    for k in e['keys']: d['byKey'][k]=no
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['won']=sum(1 for x in d['entries'] if x.get('result')=='당첨')
s['lost']=sum(1 for x in d['entries'] if x.get('result')=='미당첨')
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T13:10:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='네이버폼', title='[arte라이브러리] 디지털도서관 개편 만족도 조사 (한국문화예술교육진흥원)', prize='메가커피 아메리카노 100명 + 네이버페이 1만원 15명·5천원 50명 (165명)', deadline='2026-12-18',
      url='https://form.naver.com/response/GBYgnFB5Gql',
      keys=['nform:GBYgnFB5Gql','url:form.naver.com/response/GBYgnFB5Gql'],
      note='무로그인 네이버폼 5페이지 · 30대·남성·직업 기타(일반인)·경로 "이번 조사를 통해 처음 접함"·이용기간 일주일 이내·첫 방문·목적 최신 소식/트렌드 · 만족도 10문항(4·4·4·4·4·3·4·3·3·3) · 종합 4점·AI검색 "그렇다"·전자책 "보통"·개선 AI 정확성+일반 검색 편의성 · 주관식 "AI 검색 근거 원문 링크 표시·자료 유형 필터" · 이진호·01058555709 제출 → "답변이 제출되었습니다" · 발표 12/22', announcedAt='2026-12-22'),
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

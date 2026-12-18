import json
P='sub1_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='구글폼', title='2026년 함께학교 이용자 만족도 조사', prize='편의점 모바일 상품권 5,000원 (100명)', deadline='2026-12-21',
      url='https://forms.gle/SUYaGLNx97i1nQwBA',
      keys=['gform:1FAIpQLSdN4V48Uu7FZbzPlMogxyxXrI4RCx31qIGQZ5ve9L1_ZxNAsw','gshort:SUYaGLNx97i1nQwBA'],
      note='구글폼 11문항(신분 일반·이용빈도·만족도·개선의견 주관식) + 휴대전화 입력 → "설문이 제출되었습니다" 확인'),
 dict(platform='구글폼', title='제66회 통영한산대첩축제 개최시기 관련 시민 여론조사', prize='모바일 커피쿠폰 (30명)', deadline='2026-12-24',
      url='https://docs.google.com/forms/d/e/1FAIpQLSdtQtXfT4QWZrSIOwnGz47eZlPvrHZdhew5u0XGy1ewPqmVxw/viewform',
      keys=['gform:1FAIpQLSdtQtXfT4QWZrSIOwnGz47eZlPvrHZdhew5u0XGy1ewPqmVxw'],
      note='4페이지 설문(경남 거주·30대·축제 참여경험 없음·폭염안전/관람편의 고려·9월 개최·변경 필요·개인정보 동의) + 성함·연락처 제출'),
 dict(platform='구글폼', title='월간 통상 12월 퀴즈 이벤트', prize='커피 기프티콘 (10명)', deadline='2026-12-31',
      url='https://forms.gle/XLTfK7MViU1tvqmx5',
      keys=['gform:1FAIpQLScOnW3xys3HdnMbbLmEPsfjemUeR-AeHGpK2WkqHhEvIYTkGw','gshort:XLTfK7MViU1tvqmx5'],
      note='낱말퍼즐 가로 CBAM·세로 탄소누출, 4지선다 ④(캐나다의 미국산 철강·알루미늄 수입 확대 정책) 선택, 동의 2건·성함·연락처 제출'),
 dict(platform='구글폼', title='대한어머니회중앙회 계란 공급·안전관리·가격 인식조사 설문 이벤트', prize='3,000원 기프티콘 (2,000명)', deadline='2026-12-19',
      url='https://forms.gle/qfMacQre4qAkziS49',
      keys=['gform:1FAIpQLSflt9B2Tdy_DjK0qUqZIw4R7YQPcEzkNZV6sGl6FqLWhj8KQw','gshort:qfMacQre4qAkziS49'],
      note='6페이지 32문항 Likert·선택·주관식 제출(30대·1인가구·동네마트 구매·개인정보 동의·연락처). 1차 제출 때 로그인 끊겨 드래프트 충돌 → 재로그인 후 전체 재입력 제출'),
 dict(platform='구글폼', title='[AI 캠퍼스 이벤트] 프로그래머스와 역량(羊) 키우기', prize='배달의민족 5만원 상품권·투썸 아메리카노·전원 포트폴리오 가이드 (13명)', deadline='2027-01-10',
      url='https://forms.gle/V5ioHKCP2ZjtudUG6',
      keys=['gform:1FAIpQLScaT_mHxue-dUsG5zFV1b34nrAZHP5shSD8Sxtz64C3DDU-IA','gshort:V5ioHKCP2ZjtudUG6'],
      note='1페이지 폼(이름·연락처·이메일·실전 프로젝트 역량 선택·AI 풀스택 관심·역량 주관식·개인정보/마케팅 동의) 제출'),
 dict(platform='유튜브+구글폼', title='JTBC GOLF 라운디 일일 캐디 2부 구독자 댓글 이벤트', prize='휴버 시그니처 필드에디션 12만원 상당 (10명)', deadline='2026-12-18',
      url='https://forms.gle/QQ5Bk7FS5X6fJowM6',
      keys=['yt:a6QtRGieXzs','url:youtube.com/watch?v=a6QtRGieXzs','gform:1FAIpQLSdpjF0CdcPDzQZy21wSxPlEQJmj4_E6cYqTfvHDmG_MoLDpYA','gshort:QQ5Bk7FS5X6fJowM6'],
      announcedAt='2026-12-22',
      note='허니팁(@허니팁들·wkdghals0) 계정 확인 후 JTBC GOLF 구독중·좋아요 509·퍼팅 라이 대결 감상 댓글 @허니팁들 0초 전 노출 확인 · 구글폼에 핸들 @허니팁들·배송정보·남성 왼손 25호·동의 제출 → "응답이 기록되었습니다"'),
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
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T12:20:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='네이버폼', title='2026 농정원 인스타그램 채널 만족도 조사 (EPIS LAB)', prize='네이버페이 1,000원권(300명)·파리바게뜨 케이크(5명)', deadline='2026-12-20',
      url='https://form.naver.com/response/5Hz0mOuPEx2',
      keys=['naverform:5Hz0mOuPEx2','title:2026농정원인스타그램채널만족도조사'],
      note='무로그인 네이버폼(6단계) · 시청빈도 거의 매일·발견경로 2개·릴스 만족 5점×3·의견 2건 + 010-5855-5709·동의 → "답변이 제출되었습니다"'),
 dict(platform='구글폼', title='2026년 노년 자살예방 영상 「내 일상의 따뜻한 연결」 시청 및 퀴즈 참여', prize='다이소 모바일 5,000원 상품권 (300명)', deadline='2026-12-28',
      url='https://docs.google.com/forms/d/e/1FAIpQLSdxDsIQkrq0hI_2BnB-rZpNF4I8_rn1asyg1hw38zdCYm6gxA/viewform',
      keys=['gform:1FAIpQLSdxDsIQkrq0hI_2BnB-rZpNF4I8_rn1asyg1hw38zdCYm6gxA'],
      note='시청 O · 정답 ①(일상의 변화 살피고 서로 안부) · 생명사랑 마음이음TV 기존 구독 + 이진호·010-5855-5709 → 응답 기록'),
 dict(platform='구글폼', title='초성으로 만나는 버추얼 새만금', prize='스타벅스 e카드 1만원권 (25명)', deadline='2026-12-20',
      url='https://forms.gle/5p1mWZrfA6e1KXrL6',
      keys=['gle:5p1mWZrfA6e1KXrL6','gform:1FAIpQLSdd1h8A5NpWHbSsxkAY1lDa3kyrNvzK6pRlFIbAQuq74N-v2g'],
      note='정답 "미래의 새만금"(@영문3개 분야 중 하나 · virtualsmg.go.kr 확인) · 인스타 yougyeom0·이진호·010-5855-5709·동의 → 응답 기록'),
 dict(platform='구글폼', title='[서울특별시광역치매센터] SNS구독 꾹! 치매 인식 가치(같이) 바꾸기 이벤트', prize='메가커피 기프티콘 5,000원권 (100명)', deadline='2026-12-18',
      url='https://docs.google.com/forms/d/e/1FAIpQLSd0HvHgwRu3baZ2mjM_emIQsKfBFpQwhcIdKWqokzTOAxkkAg/viewform',
      keys=['gform:1FAIpQLSd0HvHgwRu3baZ2mjM_emIQsKfBFpQwhcIdKWqokzTOAxkkAg','insta:Dg_YMr6g2nQ'],
      note='@seouldementia 기존 팔로잉 + 이벤트 게시물(Dg_YMr6g2nQ) 응모완료 댓글 · 퀴즈 ④치매안심 재산관리 서비스 · 남·20~30대·4점×3 + 번호 → 응답 기록'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-17'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', max(x['no'] for x in d['entries']), s)

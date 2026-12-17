import json
P='sub1_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='인스타그램+카카오폼', title='[진주시] 2026 라스트 팡! 구독하고 올해 가장 기억에 남는 콘텐츠 꼽기', prize='배달상품권 1만원권 (100명)·하모 굿즈 (50명)', deadline='2026-12-20',
      url='https://www.instagram.com/p/Dg6-c7etiEo',
      keys=['insta:Dg6-c7etiEo','kakaoform:2026121010084689863'],
      note='@jamesgyeom 진주시 팔로우(팔로잉 캡처)·이벤트 게시물 댓글 기등록(1일 전, 캡처) + 하모진주 유튜브 허니팁 구독중(캡처) → 카톡폼 event-giftbiz.kakao.com/apply/2026121010084689863 에 SNS 구독 인증 2장·댓글 인증 1장·이름·연락처 제출 완료',
      announcedAt=''),
 dict(platform='구글폼', title='[전북특별자치도문화관광재단] 2026 온라인매체 만족도조사 이벤트', prize='기프티콘 (150명: 맥도날드 세트 50·투썸 1만원권 100)', deadline='2026-12-20',
      url='https://www.instagram.com/p/DgWLMg-D3L2/',
      keys=['insta:DgWLMg-D3L2','gform:1FAIpQLSdgmb7LtLNmKkeBvEpHH7W7ANFhNcKeysZVlyNDLcAdVyDWwA'],
      note='설문 링크는 게시물 고정 댓글(forms.gle/foNRt2gXt5qMWYHU8). 구글폼 6페이지(홈페이지 만족도·SNS 만족도·개선의견) 최고등급 위주로 제출 완료(발표 12/21)',
      announcedAt='2026-12-21'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-17'; e['result']='대기'
    e.setdefault('deadlineTime','')
    d['entries'].append(e)
    d['byKey']=d.get('byKey',{})
    for k in e['keys']: d['byKey'][k]=no
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-17T20:50:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

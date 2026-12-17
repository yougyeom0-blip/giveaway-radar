import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='구글폼', title='쟌뭉레코드 『관계 근력』 도서 증정 이벤트', prize='도서 『관계 근력』 (10명)', deadline='2026-12-17',
      url='https://docs.google.com/forms/d/e/1FAIpQLSeXRbvFr8heRtgEx_k_ZfJz7gYQCp9Lswb492-20hqnld80iQ/viewform',
      keys=['gform:1FAIpQLSeXRbvFr8heRtgEx_k_ZfJz7gYQCp9Lswb492-20hqnld80iQ'],
      note='유튜브 @jangbagunirob·homin1069@naver.com 폼 응답 기록 + 쟌뭉레코드 「연말의 문구 일상」 영상(nxKN8JBD-ko) 댓글 1초 전 확인'),
 dict(platform='유튜브+구글폼', title='[신협중앙회] 우리 일상의 히어로! 신협 어부바즈 CF 론칭 이벤트', prize='커피 모바일 쿠폰 (100명)', deadline='2026-12-27',
      url='https://www.youtube.com/watch?v=EP8HSD1hjFk',
      keys=['yt:EP8HSD1hjFk','gform:1FAIpQLSdtLzsRyYRhUXBAevyZvZyii1KCQRlmCeeomelvZ2vTZkIP2Q','form:kFjCi3ZTLqkuGzFL6'],
      note='본편 15s 시청 · 신협중앙회 구독·좋아요(224) · 일상의 히어로 댓글 0초 전 + 구독/댓글 캡처 2장 업로드·@jangbagunirob·이진호·010-5855-5709 → 응답 기록'),
 dict(platform='유튜브+구글폼', title='[스튜디오 초록바나나] 다산다 컴퍼니 EP.05 구독자 감사 이벤트', prize='후라이드참잘하는집 모바일 상품권 2만원권 (150명)', deadline='2026-12-23',
      url='https://www.youtube.com/watch?v=PKiSR9l3818',
      keys=['yt:PKiSR9l3818','gform:1FAIpQLSdfCFYG3AwVKAZM7yn-3Jg0KDfBKuru58Uv5YXhfl1r2AtAqA','form:xo7Vy3aEQ4ndHyCi7'],
      note='구독·좋아요(4,159) · 다음 아이디어 추천 댓글 0초 전 + 댓글·아이디 캡처 업로드 → 응답 기록'),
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

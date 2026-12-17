import json, re, sys

P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
no=max(e['no'] for e in d['entries'])
today='2026-12-17'
new=[
 dict(platform='구글폼', title='파주출판문화정보산업단지 기본계획 수립 및 타당성조사 설문', prize='커피 쿠폰 선착순 650명', deadline='2026-12-31',
      url='https://docs.google.com/forms/d/e/1FAIpQLSeEYrrZ_2rwYu4po2arQzzebjNNelo8KTmN0jok4DdItQEhtg/viewform',
      keys=['gle:dHzG9Rn2CEpEG6dP7','gform:1FAIpQLSeEYrrZ_2rwYu4po2arQzzebjNNelo8KTmN0jok4DdItQEhtg'],
      note='7페이지 설문(동의·시민·파주시 외·30~34세·남·기타) + 연락처 → "응답이 기록되었습니다"'),
 dict(platform='구글폼', title='BGC 연말 칭찬 한마디 SNS 이벤트', prize='네이버페이 1만원권 (10명)', deadline='2026-12-21',
      url='https://docs.google.com/forms/d/e/1FAIpQLSeB6ehAmLJZL8UrdSYS2GrK5r2SMB87S9bje6q_ugg5QZwwqQ/viewform',
      keys=['gform:1FAIpQLSeB6ehAmLJZL8UrdSYS2GrK5r2SMB87S9bje6q_ugg5QZwwqQ'],
      note='부산 게임 산업 응원 칭찬 + 인스타 아이디 yougyeom0·이진호·010-5855-5709·동의 → "응답이 기록되었습니다"'),
 dict(platform='구글폼', title='2026년도 군포시청소년재단 온라인 소통채널(SNS) 2차 만족도 조사', prize='온누리상품권 1만원권 (30명)', deadline='2026-12-27',
      url='https://docs.google.com/forms/d/e/1FAIpQLSdD2wJFjaMRCBYGZ_iV0GRqnH9alv7943j5bpcsoavk7TjopQ/viewform',
      keys=['gform:1FAIpQLSdD2wJFjaMRCBYGZ_iV0GRqnH9alv7943j5bpcsoavk7TjopQ'],
      note='2페이지 만족도(이용 경험 없음·공식 홈페이지 경유) 16문항 → "응답이 기록되었습니다"'),
 dict(platform='구글폼', title='2026 대한체육회TV 채널 만족도 조사', prize='치킨 (5명)', deadline='2026-12-20',
      url='https://docs.google.com/forms/d/e/1FAIpQLSd6Gwza19WQ2QNQbC_TY1b1_woG3RIZlksPqmna3DaZOCnqlQ/viewform',
      keys=['gform:1FAIpQLSd6Gwza19WQ2QNQbC_TY1b1_woG3RIZlksPqmna3DaZOCnqlQ'],
      note='5페이지(남성·30대·일반인·월1회 이상·만족) + 휴대폰 → "응답이 기록되었습니다"'),
 dict(platform='구글폼', title='광주환경공단 웹진 「함께 green 광주」 고객 만족도 조사', prize='모바일 커피 쿠폰 (40명)', deadline='2026-12-19',
      url='https://docs.google.com/forms/d/e/1FAIpQLScI7sdMZ9F9cwUbOLk0XOLB9KFsLIz9JpUIKHdvoY1fS7m1NA/viewform',
      keys=['gform:1FAIpQLScI7sdMZ9F9cwUbOLk0XOLB9KFsLIz9JpUIKHdvoY1fS7m1NA'],
      note='블로그·SNS 경유·구독 안함 사유 선택 + 만족도 5문항 + 그 외지역·30대 → "응답이 기록되었습니다"'),
 dict(platform='구글폼', title='2026 하반기 국립해양생물자원관 만족도 조사', prize='파리바게뜨 5천원 기프티콘 (50명)', deadline='2026-12-27',
      url='https://docs.google.com/forms/d/e/1FAIpQLSdjmcrRQ1kO9LpZhzK-0NJwmJk1FGWS0rWKxzSoRmzo5EljtQ/viewform',
      keys=['gform:1FAIpQLSdjmcrRQ1kO9LpZhzK-0NJwmJk1FGWS0rWKxzSoRmzo5EljtQ'],
      note='인스타 @mabiksns 팔로우 완료 후 팔로우 화면 캡처 업로드 + 6페이지 설문·연락처·동의 → "응답이 기록되었습니다"'),
 dict(platform='인스타그램+구글폼', title='국가과학기술연구회(NST) 2026 체크 & 2027 다짐 댓글 이벤트', prize='맥도날드 에그 맥머핀 콤보 (30명)', deadline='2026-12-22',
      url='https://www.instagram.com/p/DgwPtj1nFlz/',
      keys=['insta:DgwPtj1nFlz','gle:pBTxrxn6KbUZT1Sr9','gform:1FAIpQLSfatn08c8fRc5AbSRVWzUzm4ncZxl7cybgynFJAm9OOWqnM5w'],
      note='@nststory2014 팔로우 + 2026 성취·2027 다짐 댓글 0초 전 게시(스크린샷) + 폼(아이디·이름·연락처·동의·팔로우/댓글 캡처 2장) → "응답이 기록되었습니다"'),
 dict(platform='구글폼', title='질병관리청 이달의 건강소식 퀴즈 이벤트(11월) 항생제 내성 예방', prize='카페 기프티콘 (30명)', deadline='2026-12-18',
      url='https://docs.google.com/forms/d/e/1FAIpQLSe1uLWdZfwB4e_6uUElexhjLU9FeYZ-dAkWactQPxPp9JcsXg/viewform',
      keys=['gform:1FAIpQLSe1uLWdZfwB4e_6uUElexhjLU9FeYZ-dAkWactQPxPp9JcsXg','insta:DgPN-05vQ5t'],
      note='폼(이름·연락처·인스타그램 yougyeom0·정답 4번·동의) → "응답이 기록되었습니다". ※정답 확신 없이 4번 선택, 인스타 댓글 조건은 미이행 → 무효 가능'),
 dict(platform='유튜브', title='노브랜드 X 세스크멘슬 노코멘트 15화 댓글 이벤트', prize='이마트 상품권 5천원 (10명)', deadline='2026-12-22',
      url='https://www.youtube.com/watch?v=XlUlBSbZqrQ',
      keys=['yt:XlUlBSbZqrQ','url:youtube.com/watch?v=xlulbsbzqrq'],
      note='구독 유지·좋아요 217→218·샤퀴테리 와인 선택 댓글 0초 전. 폼 없음'),
 dict(platform='유튜브+구글폼', title='동원TV 세상의 필요에 답하는 사람들 EP.22 안전관리자 댓글 이벤트', prize='커피 10명·치킨 10명', deadline='2026-12-27',
      url='https://www.youtube.com/watch?v=DYGghDyXUdA',
      keys=['yt:DYGghDyXUdA','gle:8GpW5h3hHAWPsjgQA','gform:1FAIpQLScyGjuhOFfq-6SLtglNey0rj7Nvj8EfWp6oSh2NKdgKlSKwQQ'],
      note='구독 유지·좋아요 458→459·"내가 꼭 챙기는 일" 댓글 0초 전 + 폼(핸들 @jangbagunirob·이진호·010-5855-5709·동의) → "응답이 기록되었습니다"'),
 dict(platform='구글폼', title='[BeFM Kids] 유튜브 채널 만족도 조사 이벤트', prize='에어팟 프로3 3명·레고 2명·네페 1만원 30명', deadline='2026-12-21',
      url='https://docs.google.com/forms/d/e/1FAIpQLSevGmzGUZfY7jrhma-7IF3nOha7YJpZ1MGTUp_BwIatFcnBTw/viewform',
      keys=['gle:8uGZ5ZA76vTTFja3A','gform:1FAIpQLSevGmzGUZfY7jrhma-7IF3nOha7YJpZ1MGTUp_BwIatFcnBTw'],
      note='8문항 만족도(남성·30대·보통) + 성함·연락처·동의 → "응답이 기록되었습니다"'),
 dict(platform='유튜브', title='EBS 명의 1,000회 기념 댓글 이벤트', prize='나노 휴대용 칫솔 살균기 (20명)', deadline='2026-12-18',
      url='https://www.youtube.com/watch?v=GDLVwQDyc0U',
      keys=['yt:GDLVwQDyc0U','url:youtube.com/watch?v=gdlvwqdcyc0u'],
      note='EBS 구독 유지·좋아요 788·1,000회 축하 댓글 0초 전. 폼 없음'),
]
for i,e in enumerate(new,1):
    e['no']=no+i
    e['appliedAt']=today
    e['result']='대기'
    e.setdefault('announcedAt','')
    e.setdefault('deadlineTime','')
    d['entries'].append(e)
    for k in e['keys']:
        d['byKey'][k]={'result':'대기','announcedAt':e.get('announcedAt','')}
d['count']=len(d['entries'])
s=d['summary']; s['total']=d['count']; s['wait']=sum(1 for e in d['entries'] if e.get('result')=='대기')
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], max(e['no'] for e in d['entries']), s)

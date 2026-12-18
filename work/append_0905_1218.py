import json
P='my_entries.json'
d=json.load(open(P, encoding='utf-8'))
E=[
 dict(platform='유튜브+구글폼', title='NH pay X 박지훈 광고 온에어 이벤트 (NH농협카드)', prize='iPhone DUO·LG 스탠바이미2 MAX·닌텐도 스위치2·마샬 윌렌2 스피커 (총 46명)', deadline='2026-12-31',
      url='https://forms.gle/sLw1Qxckpkudnf3n9',
      keys=['gshort:sLw1Qxckpkudnf3n9','gform:1FAIpQLSfD_CT6qC_Bewk5l645Jtpifw--p1A8DgnCJ0_UgxbDkViq6g','url:nhpay-action.kr'],
      note='광고 영상(S_d5EsXXj8o, 1분) 직접 재생·정지 반복해 장면 대조: 11초=모니터 확인 장면·29초=여성 인물 장면·46초=청록 니트 차림에 손바닥을 카메라로 쫙 펼친 장면·57초=세트 와이드샷 → 정답 46초(03) 선택 · 이진호·010-5855-5709·경상남도 진주시 상대로143번길 6 대명원룸 301호·개인정보 동의 → "이벤트 응모가 완료되었습니다" 확인'),
]
no=max(e['no'] for e in d['entries'])
for e in E:
    no+=1; e['no']=no; e['appliedAt']='2026-12-18'; e['result']='대기'; e['announcedAt']=''; e['deadlineTime']=''
    d['entries'].append(e)
    for k in e['keys']: d['byKey'][k]={'result':'대기','announcedAt':''}
# 용산구 퀴즈(#840) 이메일 반송 반영
for x in d['entries']:
    if x.get('no')==840:
        x['note']=('⚠️ 이메일 반송 확인(12/18 09:0x): at.newks@gmail.com으로 550 unknown user 반송 → 접수되지 않음(용산구소식 지면 안내 주소 자체가 수신 불가) · 마감(12/13 23:59)도 이미 경과해 실질 미참여 → 미당첨 처리. 정답 3곳: ①마을버스 행선판 02→05 ②뒤편 N서울타워 ③버스 앞면 스티커')
        x['result']='미당첨'
        for k in x.get('keys',[]): d['byKey'][k]={'result':'미당첨','announcedAt':''}
d['count']=len(d['entries']); s=d['summary']; s['total']=d['count']
s['won']=sum(1 for x in d['entries'] if x.get('result')=='당첨')
s['lost']=sum(1 for x in d['entries'] if x.get('result')=='미당첨')
s['wait']=sum(1 for x in d['entries'] if x.get('result')=='대기')
d['generatedAt']='2026-12-18T09:15:00+09:00'
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('now', d['count'], 'max no', no, s)

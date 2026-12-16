import json
p='sub2_entries.json'
d=json.load(open(p)); e=d['entries']
assert d['count']==len(e)==799,(d['count'],len(e))
new=[
 dict(title="Sh수협은행 〈출근했수협〉EP.02 양화갈매기 댓글 이벤트",
      prize="배달플랫폼 3만원권 상품권 · 3명", deadline="2026-12-18", announcedAt="2026-12-21",
      platform="유튜브", url="https://www.youtube.com/watch?v=imXivjzI5Nw",
      note="구독 유지, 영상 장면 타임라인(9:16)+감상평 댓글 게시 확인(@gamethreesang 0초 전). 발표 12/21 유튜브 커뮤니티",
      keys=["yt:imXivjzI5Nw","url:www.youtube.com/watch?v=imXivjzI5Nw"]),
]
for i,x in enumerate(new):
    x['no']=800+i
    x['appliedAt']='2026-12-16'
    x['result']='대기'
    x['deadlineTime']=''
    e.append(x)
# note updates
upd={691:"12/15 가오리 편(ZlXkP-g1hxM) 댓글+폼 제출 → 12/16 해파리 편(5h7x4-2piUo)에도 감상평 댓글 추가 게시(@gamethreesang 0초 전). 1인 1회 당첨이라 중복 응모 성격, 폼은 12/16 재제출함",
     711:"12/15 하이라이트(sjOfsKna_VQ) 0:41 댓글 → 12/16 〈새야 새야〉 뮤직비디오(UHgHqd-UVTU)에도 최애 장면 4:12+감상평 댓글 추가 게시(0초 전). 이벤트가 3편 각각 참여 허용(중복 당첨 불가)"}
for x in e:
    if x['no'] in upd: x['note']=upd[x['no']]
d['count']=len(e)
d['generatedAt']='2026-12-16T13:30:00+09:00'
d['today']='2026-12-16'
bk={}
for x in e:
    for k in x.get('keys') or []: bk.setdefault(k,x['no'])
d['byKey']=bk
json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)
print('count',d['count'],'last',e[-1]['no'],'byKey',len(bk))

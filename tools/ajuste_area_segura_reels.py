import sys
for d in sys.argv[1:]:
  p=d+'/index.html';s=open(p).read()
  R=[("const SC=0.72, CY=RAILY+270/SC;","const SC=0.52, CY=RAILY+230/SC;"),
  ("OS=Math.min(0.5,500/(D[D.length-1].x-D[0].x+430)), OY=RAILY+180/OS;","OS=Math.min(0.5,400/(D[D.length-1].x-D[0].x+430)), OY=RAILY+230/OS, OYI=RAILY+140/OS;"),
  ("cy=OY-20*t/2.9","cy=OYI"),("lerp(OY-20,CY,u)","lerp(OYI,CY,u)"),
  ("fx=lerp(410,130,ease(u));fy=600;","fx=lerp(400,140,ease(u));fy=470;"),
  ("#hdr{position:absolute;left:0;right:0;top:0;height:64px;","#hdr{position:absolute;left:0;right:0;top:104px;height:58px;border-top:1px solid #e6dcd6;"),
  ("#hdr img{position:absolute;left:50%;top:10px;height:44px;","#hdr img{position:absolute;left:50%;top:8px;height:42px;"),
  ("#cap{position:absolute;left:50%;top:84px;","#cap{position:absolute;left:50%;top:180px;"),
  ("#num{position:absolute;left:50%;top:92px;","#num{position:absolute;left:50%;top:176px;"),
  ("#info{position:absolute;left:22px;right:22px;bottom:26px;height:112px;","#info{position:absolute;left:66px;right:66px;bottom:204px;height:100px;"),
  ("#ask{position:absolute;left:22px;right:22px;bottom:40px;","#ask{position:absolute;left:66px;right:66px;bottom:204px;"),
  ("#iName{font-size:22px!important}","#iName{font-size:19px!important}"),
  ("#end img{width:330px;margin-top:330px}","#end img{width:300px;margin-top:250px}"),
  ]
  for a,b in R:
    assert a in s,(d,a);s=s.replace(a,b)
  s=s.replace("#hdr .mn{position:absolute;left:22px;top:23px;","#hdr .mn{position:absolute;left:24px;top:21px;").replace("#hdr .bg{position:absolute;right:22px;top:20px;","#hdr .bg{position:absolute;right:24px;top:18px;")
  s=s.replace('#ask b{display:block;font:600 34px','#ask b{display:block;font:600 30px')
  open(p,'w').write(s)
print('ok')

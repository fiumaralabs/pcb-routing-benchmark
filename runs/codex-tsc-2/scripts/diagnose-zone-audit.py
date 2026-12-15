exec(open('scripts/audit-native-copper.py').read())
for k in (ez-az):
 net,layer,outer,holes=k
 def bounds(r):return(min(p[0]for p in r),min(p[1]for p in r),max(p[0]for p in r),max(p[1]for p in r))
 nearest=min(az,key=lambda z:sum(abs(a-b)for a,b in zip(bounds(outer),bounds(z[2]))))
 print('expected',layer,len(outer),len(holes),bounds(outer),'actual',nearest[1],len(nearest[2]),len(nearest[3]),bounds(nearest[2]))
 print('outer points only expected',list(set(outer)-set(nearest[2]))[:3],'only actual',list(set(nearest[2])-set(outer))[:3]);print('hole lengths',sorted(map(len,holes))[:15],sorted(map(len,nearest[3]))[:15]);break

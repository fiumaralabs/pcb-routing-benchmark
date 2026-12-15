import os,math,json,collections
parts=json.load(open('work/parts.json'))
place={}
groups=[]
pads={}
bounds={}
signals=collections.defaultdict(list)
netnames={}
def rotate(x,y,a):
    return [(x,y),(y,-x),(-x,-y),(-y,x)][int(a//90)%4]
def group(name,*entries):
    refs=[]
    for entry in entries:
        r,x,y,*a=entry
        a=a[0] if a else 0
        assert r not in place
        place[r]=(x,y,a)
        refs.append(r)
        part=parts[r]
        cor=[rotate(u,v,a) for b in part['cy'] for u,v in [b[:2],b[2:]]]
        if cor:bounds[r]=tuple(round(z,5) for z in [x+min(p[0] for p in cor),y+min(p[1] for p in cor),x+max(p[0] for p in cor),y+max(p[1] for p in cor)])
        seen=collections.Counter()
        for num,net,dx,dy,w,h,ang,hole,_,shape,ox,oy in part['pads']:
            if not num:continue
            u,v=rotate(dx,dy,a)
            if (ang+a)%180:w,h=h,w
            label=r+'.'+num+("'"*seen[num])
            seen[num]+=1
            n=net.split('/')[-1]
            pads[label]=(round(x+u,6),round(y+v,6),n,w,h,(5 if r=='J20' and not hole else -1 if hole else 0),shape)
            if n: signals[n].append(label)
            if n in netnames:assert net==netnames[n],(net,n)
            netnames[n]=net
    groups.append((name,refs))
group('56 castellations and six thermal lands',('J20',16.5,15.5))
mx,my=12.975,14.475
group('Cellular modem',('U3',mx,my))
group('LTE launch',('J1',mx-6.6,3.44))
group('Debug isolation',('R74',2.68,12.15),('R75',2.68,12.98))
group('Modem high-frequency bypass',('C5',2.68,14.0,180),('C6',2.68,15.05,180),('C7',2.68,16.1,180),('C4',2.68,17.15,180),('C1',2.68,18.3,180))
group('Input reservoir pair',('C2',2.68,9.25,90),('C3',2.68,21.3,-90))
group('SIM2 series resistors',*[('R'+str(26-i),12.055+1.27*i,4.78,90) for i in range(3)])
group('SIM2 shunts',*[('C'+str(29-i),11.555+1.27*i,2.55,90) for i in range(3)])
group('Modem logic rail bypass',('C22',19.65,5.08))
group('Modem handshake resistors',('R72',17.375,5.065,-90),('R70',21.7,5.08,180),('R71',22.79,8.82,180))
group('Buck converter and input bypass',('U1',3.3,26.85),('C8',1.25,26.85,-90))
group('Switch and output filter',('L1',6.75,26.85),('C9',7.5,23.98,180))
group('SIM1 resistors',*[('R'+str(23-i),13.60+2.05*i,23.75,180) for i in range(3)])
group('SIM1 shunts and detect',('C25',9.4,26.0,-90),('C24',10.7,26.0,-90),('C23',12.0,26.0,-90),('R27',9.99,28.42,180))
group('SIM1 supply filter',('C26',22.79,20.62))
group('Modem control',('Q1',22.9,22.12),('R66',24.195,24.21,-90),('R67',24.195,22.16,-90))
hx,hy=27.135,14.8
group('Host QFN',('U5',hx,hy,90))
rx=hx-.2
group('2.4 GHz series match',('L4',rx,10.36,90),('L5',rx,8.82,90),('L6',rx,7.28,90))
group('2.4 GHz shunt match',('C40',rx+1.14,9.59),('C41',rx+1.14,8.05),('C42',rx+1.14,6.65))
group('2.4 GHz launch',('J2',rx,3.96))
group('32 MHz oscillator',('Y1',25.05,8.18))
group('DECA local bypass',('C37',26.18,10.36,90),('C33',24.36,10.36,90))
group('Host regulator',('L3',22.79,12.22,-90),('C35',22.435,15.30,-90),('FB2',22.79,14.23))
group('Host supply filtering',('C34',22.79,10.42,180),('C36',22.435,16.93,-90),('C39',22.79,9.61,180),('C30',22.79,6.93,90))
group('Reset network',('C44',29.06,10.30),('R33',29.83,9.44,180),('C45',29.83,8.59,180),('R34',30.18,7.45))
group('32 kHz oscillator',('Y2',25.67,19.8))
group('Digital supply bypass',('C31',28.7,19.23,-90),('C32',31.12,16.52,-90))
group('Host link damping',('R69',22.79,18.28,180),('R68',22.79,19.06,180),('R73',22.79,19.84,180))
group('SPI NOR',('U8',28.10,25.58,90))
group('Flash bypass and pulls',('C43',26.1,21.52),('R32',28.83,21.36,180),('R30',25.8,29.72),('R31',28.1,29.82))
group('I2C pull-ups',('R90',30.44,19.18),('R91',30.44,20.24))
group('GNSS receiver',('U10',16.9,26.95))
group('GNSS launch',('J10',21.84,25.45,-90))
group('Receiver VCC and IO bypass',('C80',13.79,25.58,-90),('C81',13.31,28.47,180))
group('Receiver straps',('R81',22.55,28.6),('R80',20.48,28.6))
def gap(a,b):
    return max(a[0]-b[2],b[0]-a[2],a[1]-b[3],b[1]-a[3])
def check():
    print(len(place),'placed. Missing',set(parts)-set(place))
    for r,b in bounds.items():
        if min(b[0],b[1],33-b[2],31-b[3])<.15:print('edge',r,b)
        for t,c in bounds.items():
            if r>=t:continue
            if gap(b,c)<-.049:print('clash',r,t,round(-gap(b,c),3),b,c)
        g=min((gap(b,(x-w/2,y-h/2,x+w/2,y+h/2)),k) for k,(x,y,n,w,h,l,s) in pads.items() if l==-1)
        if g[0]<.495:print('keepin',r,b,g)
if __name__=='__main__':check()

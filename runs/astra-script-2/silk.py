import build as B
from build import k,v,at,mm
from layout import *
def text(label,x,y,h=.60,w=None,t=None,a=0):
    p=k.PCB_TEXT(B.b)
    p.SetLayer(k.F_SilkS)
    p.SetText(label)
    p.SetPosition(at(x,y))
    p.SetTextSize(v(w or h*.87,h))
    p.SetTextThickness(mm(t or .108))
    p.SetTextAngleDegrees(a)
    B.b.Add(p)
def bar(p,q,w=.12):B.line(p,q,w,k.F_SilkS)
def assembly():
    for ref,f in B.fp.items():
        field=f.Reference()
        field.SetVisible(True)
        field.SetLayer(k.F_Fab)
        x,y,a=place[ref]
        if ref=='J20':x,y=3.0,30.18
        if ref[0] in 'UQJY' or ref=='L1':
            h=.56 if ref in ('Q1','U1','Y1','J20') else .78
            if ref=='U3':h=1.35
            w=h*.85;t=h*.15
            a=0
        elif parts[ref]['bbox'][2]>1.35:
            h=.41;w=.345;t=.066
        elif parts[ref]['bbox'][2]>.93:
            h=.265;w=.205;t=.044
        else:h=.14;w=.116;t=.024
        field.SetPosition(at(x,y))
        field.SetTextSize(v(w,h))
        field.SetTextThickness(mm(t))
        field.SetTextAngleDegrees(a%180)
def front():
    text('SOM',2.14,1.08,.64,.59,.12)
    text('C1',2.14,2.77,1.5,1.18,.255)
    bar((.77,4.14),(3.48,4.14),.16)
    text('1',1.40,5.51,.64,.58,.12)
    text('14',.93,24.84)
    text('15',6.245,29.52,.535,.46,.1)
    text('28',22.755,29.53,.535,.46,.1)
    text('29',32.06,24.96)
    text('42',32.05,6.04)
    text('43',24.46,1.68,.56,.47,.10)
    text('56',8.62,1.68,.56,.47,.10)
    text('LTE',6.375,1.13,.74,.66,.135)
    text('J1',4.26,5.45,.54,.48,.105)
    text('BLE',26.935,1.13,.74,.66,.135)
    text('J2',29.62,5.80,.54,.48,.105)
    text('J10 GNSS',24.25,27.61,.55,.44,.10,90)
    text('SIM2',9.69,3.93,.56,.48,.105,90)
    text('USB',20.17,2.06,.59,.53,.105)
    text('SIM1',10.1,29.55,.525,.46,.1)
    text('1V8',2.91,24.58,.55,.47,.1)
    text('VIN',1.43,14.31,.505,.415,.1,90)

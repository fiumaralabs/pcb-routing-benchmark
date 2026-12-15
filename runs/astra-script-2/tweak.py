def change(p,pairs):
    f=open(p).read()
    for a,b in pairs:
        assert a in f,a
        f=f.replace(a,b)
    open(p,'w').write(f)

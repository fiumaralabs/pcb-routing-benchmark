import re,sys
def revise(s):
    f=open("layout.py").read()
    for line in s.strip().splitlines():
        if not line.strip():continue
        r,*pos=line.split()
        f,n=re.subn(r"\('"+r+r"',[^)]*\)", "('"+r+"',"+','.join(pos)+")", f)
        assert n==1,(r,n)
    open("layout.py","w").write(f)
if __name__=="__main__":revise(sys.stdin.read())

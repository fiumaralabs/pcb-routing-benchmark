from wiring import step,top,via,link,gnd,pads
def hostpins():
    step('Carrier / GPIO2')
    top('U5.29',(27.735,10.99),(28.005,10.72),(30.7,10.72),(31.635,9.785),'J20.40')
    step('Carrier / SIM1 detect escape')
    top('U5.28',via('SIM1_DET_N',28.135,11.125))
    step('Carrier / SPI selection')
    top('U5.27',(28.535,11.175),(28.73,10.98),(31.74,10.98),(31.815,11.055),'J20.39')
    step('Carrier / SWD clock')
    top('U5.26',(28.935,11.375),(29.07,11.24),(30.825,11.24),(31.91,12.325),'J20.38')
    step('Carrier / SWD data')
    top('U5.25',(29.335,11.78),(29.645,11.47),(30.62,11.47),(32.745,13.595),'J20.37')
    step('Carrier / GPIO3')
    top('U5.13',(31.29,12.6),(31.79,13.10),(31.79,14.265),(32.39,14.865),'J20.36')
    step('Carrier / GPIO4')
    top('U5.14',(31.30,13),(31.51,13.21),(31.51,15.28),(32.365,16.135),'J20.35')
    step('Carrier / UART transmit')
    top('U5.23',(30.55,16.6),(30.72,16.77),(30.72,17.1),(32.295,18.675),'J20.33')
    step('Carrier / UART receive')
    top('U5.24',(30.19,17.0),(31.82,18.63),(31.82,19.435),(32.33,19.945),'J20.32')
    for i in [3,4,5,6,7,8,9,11,12,15,16,17,18,19,20,21]:
        p=f'U5.{i}'
        x,y,n,*_=pads[p]
        step(n+' / host breakout')
        if i<=12:
            xv=25.69+.41*(i-3) if i<11 else (29.075 if i==11 else 29.535)
            yv=(18.41 if i%2 else 18.56) if i<11 else (18.43 if i==11 else 18.455)
            if i==12:top(p,(x,18.145),(xv,18.345),via(n,xv,yv))
            else:top(p,(x,yv-abs(xv-x)),via(n,xv,yv))
        else:
            xv=30.82 if i%2 else 31.085
            if i==21:top(p,(30.745,y),via(n,30.80,15.745))
            else:top(p,via(n,xv,y))

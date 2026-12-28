"""Formed fairings, lamp optics and wet rubber."""
from workshop import *
import finish as M,coachwork,rolling,fittings

def prepare():
    import livery
    m=livery.acrylic()
    stock=coachwork.punched
    def panels(p,pts,norm,faces,ma=M.silver,back=M.paint,h=.002):
        if ma==M.glass:return stock(p,pts,norm,faces,m,m,.0027)
        return stock(p,pts,norm,faces,ma,back,h)
    coachwork.punched=panels
    glass=M.glazing('Quartz capsule',(.996,.986,.949),.032,.025)
    tungsten=M.mat('Wound tungsten',(.996,.416,.117),.275,.223,emission=61.)
    water=M.mat('Water • optical glass',(.943,.981,.978),.039,.0,.139,.031,1.333)
    M.surface(water).inputs['Transmission Weight'].default_value=.977
    old=fittings.lens
    def lamp(p,ctr,r,sort,shade):
        old(p,ctr,r,sort,glass if sort=='near' else shade)
        if sort!='near':return
        # Two electrodes, quartz envelope and a single hot winding.
        centre=ctr-.338*r*X
        for sign in (-1.,1.):
            a=centre-.0156*X+sign*.003*Y
            b=centre-.0099*X+sign*.0068*Y+.0021*Z
            end=centre+sign*.00671*Y+.00037*Z
            p.tube([a,b,end],.00042,M.brass,8,4)
            p.ball(end,(.000655,.000617,.000613),M.steel,n=12,k=7)
        u=np.linspace(-1.,1.,157)
        x=.000917*np.cos(11*pi*u)
        y=u*.00676
        z=.00087*np.sin(11*pi*u)+.000427-.00045*(1.-u*u)
        p.tube(centre+np.column_stack((x,y,z)),.000184,tungsten,7)
        # Scattered beads caught on the flutes follow the convex outer face.
        rng=np.random.default_rng(417)
        for angle,size in ((.697,.00136),(-1.25,.00168),(2.713,.00084),(3.73,.00127),(5.276,.00061)):
            rho=rng.uniform(.57,.92)
            u=rho*cos(angle);v0=rho*sin(angle)
            for j in range(3):
                xx=.147-.109*(u*u+v0*v0)+.009*cos(u*pi*32.)
                point=ctr+r*v(xx,u,v0)+.00032*X
                p.ball(point,size*A((.617,1.,1.213)),water,n=14,k=8)
                u+=rng.uniform(-.013,.014)
                v0+=.038
                size*=.562
    fittings.lens=lamp

def finish():
    for m in (rolling.gum,rolling.grip):
        bs=M.surface(m)
        water=M.noise(m,126.,detail=2)
        wet=M.scalar(m,water,.052,.386,(.344,.709))
        M.wire(m,wet,bs,'Coat Weight')
        bs.inputs['Coat Roughness'].default_value=.169
        bs.inputs['Coat IOR'].default_value=1.333

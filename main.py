import asyncio
import pygame
import colorsys
import math

W, H = 48,36   # small grid, browser is slower
SCALE= 16
DT= 1/30
SIZE= W*H
ITERATIONS= 10
VORTICITY= 4.0
DYE_FADE= 0.99
VEL_FADE= 0.999
RADIUS= 3

# all cells except the border
INNER= [x+y*W for y in range(1,H-1) for x in range(1,W-1)]


def set_edges(a, sx=1, sy=1):
    for y in range(H):
        row=y*W
        a[row]=sx*a[row+1]
        a[row+W-1]=sx*a[row+W-2]
    for x in range(W):
        a[x]=sy*a[x+W]
        a[x+SIZE-W]=sy*a[x+SIZE-2*W]

def confine_velocity(u,v):
    # puts the small swirls back
    curl=[0.0]*SIZE
    for i in INNER:
        curl[i]=0.5*(v[i+1]-v[i-1]-u[i+W]+u[i-W])
    for i in INNER:
        gx=abs(curl[i+1])-abs(curl[i-1])
        gy=abs(curl[i+W])-abs(curl[i-W])
        force=DT*VORTICITY*curl[i]/(math.hypot(gx,gy)+1e-5)
        u[i]+=gy*force
        v[i]-=gx*force

def project(u,v,p):
    # keeps the fluid from squashing
    set_edges(u,sx=-1)
    set_edges(v,sy=-1)
    div=[0.0]*SIZE
    for i in INNER:
        div[i]=0.5*(u[i+1]-u[i-1]+v[i+W]-v[i-W])
    for _ in range(ITERATIONS):
        for i in INNER:
            new=0.25*(p[i-1]+p[i+1]+p[i-W]+p[i+W]-div[i])
            p[i]+=1.7*(new-p[i])
        set_edges(p)
    for i in INNER:
        u[i]-=0.5*(p[i+1]-p[i-1])
        v[i]-=0.5*(p[i+W]-p[i-W])
    set_edges(u,sx=-1)
    set_edges(v,sy=-1)

def advect(fields,u,v,fade):
    out=[[0.0]*SIZE for _ in fields]
    pairs=list(zip(fields,out))
    max_x,max_y=W-1.001,H-1.001
    for i in INNER:
        x=i%W-DT*u[i]
        y=i//W-DT*v[i]
        x=0.0 if x<0 else max_x if x>max_x else x
        y=0.0 if y<0 else max_y if y>max_y else y
        x0,y0=int(x),int(y)
        fx,fy=x-x0,y-y0
        a=x0+y0*W
        w00=(1-fx)*(1-fy)*fade
        w10=fx*(1-fy)*fade
        w01=(1-fx)*fy*fade
        w11=fx*fy*fade
        for src,dst in pairs:
            dst[i]=(src[a]*w00+src[a+1]*w10
                    +src[a+W]*w01+src[a+W+1]*w11)
    return out

def splat(u,v,dye,pos,move,color):
    px,py=pos
    reach=RADIUS*2
    for y in range(max(1,int(py)-reach),min(H-1,int(py)+reach+1)):
        for x in range(max(1,int(px)-reach),min(W-1,int(px)+reach+1)):
            i=x+y*W
            brush=math.exp(-((x-px)**2+(y-py)**2)/RADIUS**2)
            u[i]+=brush*move[0]*12
            v[i]+=brush*move[1]*12
            if color:
                for channel,amount in zip(dye,color):
                    channel[i]+=brush*amount*120

async def main():
    pygame.init()
    screen=pygame.display.set_mode((W*SCALE,H*SCALE))
    pygame.display.set_caption("Fluid Simulation")
    clock=pygame.time.Clock()
    pixels=bytearray(SIZE*3)

    u,v,p=[0.0]*SIZE,[0.0]*SIZE,[0.0]*SIZE
    dye=[[0.0]*SIZE for _ in range(3)]
    hue,last=0.0,None
    paused=False
    running=True
    while running:
        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                running=False
            elif e.type==pygame.KEYDOWN:
                if e.key==pygame.K_SPACE:
                    paused=not paused
                elif e.key==pygame.K_c:
                    u,v,p=[0.0]*SIZE,[0.0]*SIZE,[0.0]*SIZE
                    dye=[[0.0]*SIZE for _ in range(3)]

        left,_,right=pygame.mouse.get_pressed()
        if left or right:
            mx,my=pygame.mouse.get_pos()
            pos=(mx/SCALE,my/SCALE)
            old=last or pos
            move=(pos[0]-old[0],pos[1]-old[1])
            color=None
            if left:
                hue=(hue+0.008)%1.0
                color=colorsys.hsv_to_rgb(hue,0.9,1.0)
            splat(u,v,dye,pos,move,color)
            last=pos
        else:
            last=None

        if not paused:
            project(u,v,p)
            u,v=advect((u,v),u,v,VEL_FADE)
            project(u,v,p)
            dye=advect(dye,u,v,DYE_FADE)

        for channel in range(3):
            pixels[channel::3]=bytes(255 if c>255 else int(c) for c in dye[channel])
        small=pygame.image.frombuffer(pixels,(W,H),"RGB")
        pygame.transform.smoothscale(small.convert(),screen.get_size(),screen)
        pygame.display.flip()
        clock.tick(30)
        await asyncio.sleep(0) 

    pygame.quit()

asyncio.run(main())
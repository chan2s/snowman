"""THE LAST SNOWFALL — a small, self-contained cinematic made with Pygame.

Run with:  python the_last_snowfall.py
Controls:  Space/P pause, R restart, Esc quit.
"""

from __future__ import annotations

import math
import random
import sys
from dataclasses import dataclass

import pygame


WIDTH, HEIGHT = 1920, 1080
EXT_WIDTH, EXT_HEIGHT = 3200, 1800
WORLD_OFFSET, VERTICAL_OFFSET = 640, 360
FPS = 60
DURATION = 86.0
BAR = 88
GROUND = 818

SKY = (137, 174, 199)
NAVY = (23, 47, 68)
INK = (30, 49, 63)
SNOW = (238, 247, 251)
PALE = (208, 228, 237)
BLUE = (56, 111, 151)
PINK = (204, 112, 143)
GREEN = (63, 119, 91)


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def mix(a: float, b: float, p: float) -> float:
    return a + (b - a) * p


def smooth(p: float) -> float:
    p = clamp(p, 0.0, 1.0)
    return p * p * (3 - 2 * p)


def ease_in_out_sine(p: float) -> float:
    p = clamp(p, 0.0, 1.0)
    return .5 - .5 * math.cos(math.pi * p)


def ease_out_cubic(p: float) -> float:
    p = clamp(p, 0.0, 1.0)
    return 1 - (1-p) ** 3


def ease_value(t: float, start: float, end: float, a: float, b: float) -> float:
    return mix(a, b, smooth((t - start) / max(0.0001, end - start)))


def rgba(color: tuple[int, ...], alpha: int) -> tuple[int, int, int, int]:
    return color[0], color[1], color[2], alpha


def draw_winter_boot(surface: pygame.Surface, center_x: float, sole_y: float,
                     scale: float, angle: float = 0.0) -> None:
    """Draw a compact cuffed boot, then rotate it gently with the stride."""
    boot = pygame.Surface((40, 34), pygame.SRCALPHA)
    # Thick rubber sole, rounded toe, and a short leather ankle.
    pygame.draw.rect(boot, (31, 43, 53), (5, 26, 32, 7), border_radius=4)
    pygame.draw.line(boot, (91, 105, 113), (9, 29), (33, 29), 2)
    pygame.draw.rect(boot, (54, 68, 78), (7, 15, 27, 13), border_radius=7)
    pygame.draw.ellipse(boot, (59, 73, 82), (5, 19, 32, 11))
    pygame.draw.ellipse(boot, (79, 91, 98), (25, 19, 11, 9))
    # Small raised cuff meets the snowman's short white shin.
    pygame.draw.rect(boot, (87, 101, 108), (10, 8, 20, 10), border_radius=4)
    pygame.draw.line(boot, (138, 151, 154), (12, 10), (28, 10), 2)
    pygame.draw.line(boot, (119, 133, 141), (11, 16), (25, 16), 1)
    pygame.draw.circle(boot, (171, 184, 186), (15, 21), 1)

    size = (max(1, round(40 * scale)), max(1, round(34 * scale)))
    if size != boot.get_size():
        boot = pygame.transform.smoothscale(boot, size)
    if abs(angle) > 0.001:
        boot = pygame.transform.rotate(boot, -math.degrees(angle))
    surface.blit(boot, boot.get_rect(center=(round(center_x), round(sole_y - 17 * scale))))


def ellipse(surface: pygame.Surface, color: tuple[int, ...], rect: tuple[float, float, float, float], width: int = 0) -> None:
    pygame.draw.ellipse(surface, color, tuple(round(x) for x in rect), width)


def line(surface: pygame.Surface, color: tuple[int, ...], points: list[tuple[float, float]], width: int = 1) -> None:
    pygame.draw.lines(surface, color, False, [(round(x), round(y)) for x, y in points], width)


def draw_snowdrift(surface: pygame.Surface, x: float, y: float, size: float,
                   color: tuple[int, ...], seed: float = 0) -> None:
    points=[]
    count=18
    for i in range(count):
        angle=math.tau*i/count
        wobble=.91+.075*math.sin(i*2.7+seed)+.045*math.cos(i*4.1+seed*.7)
        points.append((round(x+math.cos(angle)*size*1.18*wobble),
                       round(y+math.sin(angle)*size*.22*wobble)))
    pygame.draw.polygon(surface,color,points)
    if len(color)==3:
        highlight=tuple(min(255,c+12) for c in color)
        line(surface,highlight,points[12:17],max(1,round(size*.035)))


def draw_gradient_sky(surface: pygame.Surface) -> None:
    top, bottom = (113, 151, 181), (204, 220, 228)
    for y in range(HEIGHT):
        p = y / HEIGHT
        col = tuple(round(mix(top[i], bottom[i], p)) for i in range(3))
        pygame.draw.line(surface, col, (0, y), (WIDTH, y))

    # A low, pearl-colored winter sun and its soft atmospheric halo.
    glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for radius, alpha in ((300, 7), (220, 10), (145, 14)):
        pygame.draw.circle(glow, (243, 250, 251, alpha), (1450, 330), radius)
    pygame.draw.circle(glow, (240, 247, 248, 205), (1450, 330), 56)
    surface.blit(glow, (0, 0))


def draw_tree(surface: pygame.Surface, x: float, base: float, scale: float,
              tint: tuple[int, int, int], flowering: bool = False) -> None:
    """A mature park tree: forked trunk, rounded canopy, and snow caught in it."""
    s = scale
    trunk = (91, 87, 78)
    # Wide root flare, tapering trunk, and organic forked limbs.
    pygame.draw.polygon(surface, trunk, [(round(x-29*s),round(base)),(round(x+26*s),round(base)),
        (round(x+12*s),round(base-168*s)),(round(x-6*s),round(base-168*s))])
    branches = [((x+2*s,base-105*s),(x-74*s,base-196*s),(x-125*s,base-238*s)),
                ((x+4*s,base-126*s),(x+77*s,base-213*s),(x+135*s,base-246*s)),
                ((x-2*s,base-155*s),(x-36*s,base-250*s),(x-63*s,base-286*s)),
                ((x+3*s,base-158*s),(x+31*s,base-245*s),(x+68*s,base-288*s))]
    for a,b,c in branches:
        line(surface,(91,87,78),[a,b,c],max(4,round(13*s)))
    # Leaf masses are clustered irregularly to avoid a geometric silhouette.
    masses = [(-142,-245,66),(-78,-286,75),(-7,-310,83),(75,-292,75),
              (145,-250,64),(-181,-205,57),(183,-208,55),(-111,-220,69),(100,-225,72)]
    leaf = (99,129,122) if not flowering else (137,130,139)
    highlight = (139,161,151) if not flowering else (189,155,169)
    for i,(dx,dy,r) in enumerate(masses):
        col = leaf if i % 3 else highlight
        w=r*(1.05 if i%2 else .87)
        h=r*(.78 if i%3 else .91)
        cx,cy=x+dx*s,base+dy*s
        outline=[]
        for n in range(20):
            angle=math.tau*n/20
            wobble=1+.045*math.sin(n*2.4+i)+.025*math.cos(n*3.9-i)
            outline.append((round(cx+math.cos(angle)*w*s*wobble),round(cy+math.sin(angle)*h*s*wobble)))
        pygame.draw.polygon(surface,(max(0,col[0]-18),max(0,col[1]-18),max(0,col[2]-18)),[(px+round(4*s),py+round(5*s)) for px,py in outline])
        pygame.draw.polygon(surface,col,outline)
        line(surface,tuple(min(255,c+17) for c in col),outline[12:18],max(1,round(3*s)))
    # Snow follows the upper edges of the canopy instead of sitting in flat discs.
    for dx,dy,w in [(-157,-265,40),(-104,-309,45),(-42,-344,47),(30,-359,46),(94,-324,44),(145,-279,36),(177,-228,27)]:
        line(surface,(230,239,240),[(x+(dx-w)*s,base+dy*s),(x+dx*s,base+(dy-5)*s),(x+(dx+w)*s,base+dy*s)],max(2,round(5*s)))
    if flowering:
        for dx,dy in [(-133,-237),(-79,-302),(-16,-326),(52,-301),(117,-276),(161,-235),(-36,-252),(87,-239)]:
            pygame.draw.circle(surface,(212,159,174),(round(x+dx*s),round(base+dy*s)),max(2,round(7*s)))


def draw_park_extension(surface: pygame.Surface, seed: int) -> None:
    """Continue the park beyond the main drawing so wide shots stay full-frame."""
    draw_gradient_sky(surface)
    pygame.draw.rect(surface,(112,143,116),(0,590,640,490))
    pygame.draw.ellipse(surface,(138,161,127),(-180,570,920,680))
    rng=random.Random(seed)
    for x,base,scale,flower in [(90,760,.72,True),(405,820,.91,False),(585,790,.62,True)]:
        draw_tree(surface,x,base,scale,(77,111,96),flower)
    for _ in range(12):
        x=rng.randrange(0,640); y=rng.randrange(650,1070); size=rng.randrange(26,64)
        draw_snowdrift(surface,x,y,size,rng.choice([(218,232,235),(225,237,239)]),rng.random()*20)
    for _ in range(120):
        x=rng.randrange(0,640); y=rng.randrange(650,1080)
        col=rng.choice([(75,113,83),(91,127,91),(111,139,102)])
        pygame.draw.line(surface,col,(x,y),(x+rng.randrange(-4,5),y-rng.randrange(6,15)),2)


def draw_background(surface: pygame.Surface, final: float) -> None:
    draw_gradient_sky(surface)
    # Distant rows of trees and a quiet winter lawn establish a real public park.
    for x,base,s,flower in [(150,692,.53,True),(395,675,.49,False),(1540,678,.49,True),(1780,700,.55,False)]:
        draw_tree(surface,x,base,s,(105,135,124),flower)
    pygame.draw.rect(surface,(112,143,116),(0,590,WIDTH,490))
    pygame.draw.ellipse(surface,(138,161,127),(-290,567,2480,700))
    # A gently curving paved park path recedes naturally between the tree rows.
    def path_edges(extra: float = 0) -> tuple[list[tuple[int,int]],list[tuple[int,int]]]:
        left=[]; right=[]
        for step in range(25):
            p=step/24
            y=520+p*560
            center=960+38*math.sin(p*2.15)
            half=52+585*p**1.28+extra
            left.append((round(center-half),round(y)))
            right.append((round(center+half),round(y)))
        return left,right
    left,right=path_edges()
    pygame.draw.polygon(surface,(170,165,148),left+right[::-1])
    inner_l,inner_r=path_edges(-31)
    pygame.draw.polygon(surface,(190,184,166),inner_l+inner_r[::-1])
    line(surface,(213,207,190),left,5); line(surface,(213,207,190),right,5)
    # Snow gathers in irregular banks on the lawns, leaving green winter grass visible.
    rng=random.Random(811)
    for _ in range(30):
        y=rng.randrange(635,1070); p=(y-520)/560
        center=960+38*math.sin(p*2.15); half=52+585*p**1.28
        side=rng.choice((-1,1)); x=center+side*(half+rng.randrange(24,320))
        if not -100<x<2020: continue
        size=rng.randrange(24,76)*(.52+.58*p)
        color=rng.choice([(218,232,235),(225,237,239),(206,225,231)])
        draw_snowdrift(surface,x,y,size,color,rng.random()*20)
    # Patches of grass and low natural shrubs break through the powder.
    for _ in range(330):
        x=rng.randrange(0,WIDTH); y=rng.randrange(655,1080)
        if 840-(y-520)*.67 < x < 1080+(y-520)*.67:
            continue
        col=rng.choice([(75,113,83),(91,127,91),(111,139,102),(174,174,144)])
        pygame.draw.line(surface,col,(x,y),(x+rng.randrange(-5,6),y-rng.randrange(7,18)),2)
    for x,y,s in [(220,735,.83),(680,708,.58),(1260,720,.62),(1670,745,.9)]:
        for side in (-1,1):
            ellipse(surface,(80,119,91),(x+side*24*s,y,76*s,34*s))
            ellipse(surface,(220,233,234),(x+side*24*s,y-5*s,76*s,14*s))
    # Mature trees frame the path from both sides; foreground trunks create depth.
    for x,base,s,flower in [(35,820,1.13,False),(310,760,.81,True),(600,725,.61,False),
                            (1325,725,.62,False),(1630,770,.86,True),(1900,835,1.17,False)]:
        draw_tree(surface,x,base,s,(72,108,92),flower)
    # Two understated park lamps reinforce the public-park setting.
    for x,base,s in [(790,690,.66),(1120,694,.66)]:
        pygame.draw.rect(surface,(69,80,78),(round(x-4*s),round(base-110*s),round(8*s),round(110*s)))
        pygame.draw.circle(surface,(66,77,76),(round(x),round(base-116*s)),round(12*s))
        pygame.draw.circle(surface,(246,230,186),(round(x),round(base-116*s)),round(6*s))

    # A late-film cool wash deepens with the snowfall.
    if final > .02:
        wash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        wash.fill((16, 39, 62, round(78*final)))
        surface.blit(wash, (0,0))


def draw_bench(surface: pygame.Surface, x: float = 850, y: float = 772) -> None:
    # Ground shadow, iron scrollwork legs, timber slats and snow caps.
    ellipse(surface, (131, 158, 174), (x-65,y+55,455,26))
    iron = (49, 65, 76)
    for lx in (x+25, x+315):
        line(surface, iron, [(lx,y+15),(lx-8,y+90),(lx+14,y+90),(lx+28,y+15)], 8)
        pygame.draw.arc(surface, iron, (round(lx-5),round(y+48),35,42), math.pi, math.pi*1.9, 4)
    for i in range(3):
        yy = y+i*17
        pygame.draw.rect(surface, (113-i*8,77-i*5,58-i*4), (round(x),round(yy),370,15), border_radius=5)
        pygame.draw.line(surface, (180,150,124), (round(x+10),round(yy+3)), (round(x+356),round(yy+3)), 2)
    for i in range(3):
        yy = y-62+i*17
        pygame.draw.rect(surface, (107-i*8,74-i*5,57-i*4), (round(x+5),round(yy),350,14), border_radius=5)
        pygame.draw.line(surface, (221,237,242), (round(x+8),round(yy)), (round(x+348),round(yy)), 3)


@dataclass
class Character:
    name: str
    x: float
    feet: float = GROUND
    scarf: tuple[int, int, int] = BLUE
    hat: bool = True
    feminine: bool = False
    scale: float = 1.0

    def draw(self, surface: pygame.Surface, t: float, *, seated: float = 0.0,
             walking: float = 0.0, facing: int = 1, sad: float = 0.0,
             surprise: float = 0.0, embrace: float = 0.0,
             running: float = 0.0, phase_offset: float = 0.0,
             walk_phase: float | None = None, look_down: float = 0.0,
             sit_bounce: float = 0.0, sit_impact: float = 0.0) -> None:
        root_x, base_feet, s = self.x, self.feet, self.scale
        feet = base_feet
        posture = clamp(float(seated),0,1)
        gait = clamp(walking,0,1) * (1-posture)
        cadence = 1.62 + .45*running
        cycle = ((t*cadence if walk_phase is None else walk_phase) + phase_offset) % 1.0
        # The hips settle first. Knees fold before the torso and head follow.
        knee_bend = ease_out_cubic((posture-.04)/.47)
        hip_drop = ease_in_out_sine((posture-.04)/.72)
        torso_drop = ease_in_out_sine((posture-.40)/.60)
        head_drop = ease_in_out_sine((posture-.52)/.48)
        feet += 13*hip_drop
        idle = 1-gait
        breath = math.sin(t*1.35+phase_offset)*.75*s*idle
        weight_shift = (math.sin(cycle*math.tau+phase_offset)*1.5*s*gait
                        + math.sin(t*.82+phase_offset)*.85*s*idle)
        lean_back = 5*s*ease_in_out_sine(posture)
        x = root_x + weight_shift
        torso_x = x - facing*lean_back*.45
        head_x = x - facing*lean_back
        # Body centers and snow mounds; each sphere is softly shaded with a cool rim.
        hip = feet - mix(67, 53, hip_drop)
        body = base_feet - mix(159, 126, torso_drop) + breath - 1.5*s*sit_bounce
        head_bob = math.sin(t*1.7+phase_offset)*.65*s*idle
        head = base_feet - mix(250, 218, head_drop) + breath*.55 + head_bob - 3*s*sit_bounce
        rx, ry = 53*s, 62*s
        legs=[]
        direction = 1 if facing >= 0 else -1
        for side,offset in ((-1,0),(1,.5)):
            p=(cycle+offset)%1.0
            if p < .62:
                u=p/.62
                dx=mix(14,-14,u)*direction
                lift=0.0
                support=1.0
                boot_angle=direction*.075*(1-ease_in_out_sine(u))
            else:
                u=(p-.62)/.38
                dx=mix(-14,14,ease_in_out_sine(u))*direction
                lift=7*math.sin(math.pi*u)
                support=0.0
                boot_angle=-direction*.12*math.sin(math.pi*u)
            dx*=s*gait
            lift*=s*gait
            compression=1.4*s*(support*gait + (1-gait)*(1-hip_drop))
            hipx=root_x+side*27*s
            kneex=root_x+side*34*s+dx*.45
            footx=root_x+side*34*s+dx
            ky=feet-(27-13*knee_bend)*s-lift*.35
            fy=feet-lift+compression
            legs.append((hipx,kneex,ky,footx,fy,s,boot_angle,lift,support))
        # Long scarf tails sit behind the body.
        scarfshadow = (max(0,self.scarf[0]-22),max(0,self.scarf[1]-24),max(0,self.scarf[2]-24))
        tail_flutter = math.sin(t*2.0+phase_offset)*(.8+1.5*gait+.5*posture)*s + 2.2*s*sit_bounce
        tail_x = head_x + (15 if facing >= 0 else -30)*s
        pygame.draw.polygon(surface, scarfshadow, [(round(tail_x),round(head+12*s)),(round(tail_x+20*s),round(head+20*s+tail_flutter)),
            (round(tail_x+30*s),round(body+52*s+tail_flutter)),(round(tail_x+5*s),round(body+45*s))])
        # Bottom sphere and torso.
        squash=clamp(sit_impact,0,1)
        ellipse(surface, (156,180,192,85), (x-69*s,feet-8*s,138*s,15*s))
        ball_h=(135-4*squash)*s
        ball_y=feet-135*s+4*squash*s
        pygame.draw.ellipse(surface, (207,224,232), (round(x-rx-1.5*squash*s),round(ball_y),round(rx*2+3*squash*s),round(ball_h)))
        pygame.draw.ellipse(surface, (245,250,252), (round(x-rx+4*s),round(ball_y+3*s),round(rx*2-10*s),round(ball_h-8*s)))
        torso_h=(102-4*squash)*s
        torso_y=body-51*s+2*squash*s
        pygame.draw.ellipse(surface, (207,224,232), (round(torso_x-46*s-1*squash),round(torso_y),round(92*s+2*squash),round(torso_h)))
        pygame.draw.ellipse(surface, (249,252,253), (round(torso_x-42*s),round(torso_y+1*s),round(83*s),round(torso_h-10*s)))
        # Short shins emerge from the lower snowball and disappear into a
        # raised boot cuff. In stance, soles meet the ground; only the swing
        # foot lifts, while the other boot stays planted.
        for side, (hipx,kneex,ky,footx,fy,ls,boot_angle,lift,support) in zip((-1,1),legs):
            shin_start=(x+side*27*s,feet-42*s)
            ankle=(footx,fy-21*s)
            line(surface,(180,201,211),[shin_start,(kneex,ky),ankle],max(6,round(12*ls)))
            line(surface,(238,247,250),[shin_start,(kneex,ky),ankle],max(3,round(7*ls)))
            contact=clamp(support*gait + (1-gait)*(1-hip_drop),0,1)
            pygame.draw.ellipse(surface,(223,236,241,round(105*contact)),
                                (footx-17*ls,feet-2*ls,34*ls,8*ls))
            pygame.draw.ellipse(surface,(90,112,126,round(65*contact)),
                                (footx-15*ls,feet-1*ls,30*ls,7*ls))
            draw_winter_boot(surface,footx,fy,ls,boot_angle)
        # Small snow-button details.
        for by in (body+8*s, body+29*s):
            pygame.draw.circle(surface, (105,132,148), (round(torso_x+3*s),round(by)), max(2,round(3*s)))
        # Face and head.
        pygame.draw.ellipse(surface, (204,221,229), (round(head_x-39*s),round(head-43*s),round(78*s),round(82*s)))
        pygame.draw.ellipse(surface, (252,253,252), (round(head_x-36*s),round(head-44*s),round(70*s),round(75*s)))
        # Scarf wraps over the neck with folds, a hanging end and fringe.
        scarf_y = head+17*s
        pygame.draw.rect(surface, self.scarf, (round(head_x-38*s),round(scarf_y),round(76*s),round(18*s)), border_radius=8)
        pygame.draw.line(surface, tuple(min(255,c+38) for c in self.scarf), (round(head_x-25*s),round(scarf_y+4*s)),(round(head_x+27*s),round(scarf_y+4*s)),max(1,round(2*s)))
        tie_x = head_x+(15 if facing>=0 else -24)*s
        pygame.draw.polygon(surface, self.scarf, [(round(tie_x),round(scarf_y+13*s)),(round(tie_x+18*s),round(scarf_y+13*s)),(round(tie_x+21*s),round(body+35*s+tail_flutter)),(round(tie_x+2*s),round(body+38*s+tail_flutter))])
        for fx in range(3):
            pygame.draw.line(surface, scarfshadow, (round(tie_x+(4+6*fx)*s),round(body+35*s)),(round(tie_x+(4+6*fx)*s),round(body+42*s)),max(1,round(2*s)))
        # Eyes track the ex. Surprise opens the eyes; sadness gently lowers them.
        eye_y = head - 5*s + sad*5*s + 2.5*s*look_down
        gaze = facing * 2.5*s
        blink_phase=(t+phase_offset*1.7)%4.1
        blink=max(smooth(blink_phase/.045)*(1-smooth((blink_phase-.075)/.06)),
                  smooth((blink_phase-3.95)/.04)*(1-smooth((blink_phase-4.02)/.07)))
        for ex in (head_x-13*s, head_x+13*s):
            er = (4.0 + surprise*2.0)*s
            eye_h=max(1,round(2*er*(1-.9*blink)))
            pygame.draw.ellipse(surface, (38,56,67), (round(ex+gaze-er),round(eye_y-eye_h/2),round(2*er),eye_h))
            if blink < .75:
                pygame.draw.circle(surface, (255,255,255), (round(ex+gaze-1*s),round(eye_y-1.5*s)), max(1,round(1.2*s)))
        nose_y = head+4*s
        pygame.draw.polygon(surface, (221,133,105), [(round(head_x+facing*1*s),round(nose_y-1*s)),(round(head_x+facing*11*s),round(nose_y+2*s)),(round(head_x+facing*2*s),round(nose_y+6*s))])
        if sad > .1:
            # A shallow inverted arc reads as a subdued frown at both wide and
            # close framing; the previous U-shaped curve looked cheerful.
            line(surface,(99,81,89),[(head_x-9*s,head+14*s),(head_x-5*s,head+10*s),(head_x,head+9*s),(head_x+5*s,head+10*s),(head_x+9*s,head+14*s)],max(1,round(2*s)))
            for ex in (head_x-15*s,head_x+15*s):
                pygame.draw.line(surface,(112,126,139),(round(ex-5*s),round(eye_y-7*s)),(round(ex+4*s),round(eye_y-9*s)),max(1,round(2*s)))
            if sad > .65:
                pygame.draw.circle(surface,(113,171,204),(round(head_x-18*s),round(eye_y+11*s)),max(2,round(3*s)))
        else:
            pygame.draw.arc(surface, (143,107,106), (round(head_x-8*s),round(head+8*s),round(16*s),round(12*s)), 0, math.pi, max(1,round(2*s)))
        if self.feminine:
            for side in (-1,1):
                pygame.draw.circle(surface, (239,161,171), (round(head_x+side*25*s),round(head+7*s)), max(3,round(6*s)))
        if self.hat:
            hy = head-54*s
            pygame.draw.rect(surface, (29,38,49), (round(head_x-30*s),round(hy),round(60*s),round(30*s)), border_radius=5)
            pygame.draw.ellipse(surface, (20,29,40), (round(head_x-38*s),round(hy+24*s),round(76*s),round(10*s)))
            pygame.draw.rect(surface, (50,61,72), (round(head_x-27*s),round(hy+3*s),round(53*s),round(4*s)))
            pygame.draw.circle(surface,(225,234,237),(round(head_x),round(hy-2*s)),round(5*s))
        # Arms emerge from behind the torso. During the hug the nearer arm curves around.
        armc = (224,239,244)
        shoulder_y = body-17*s
        arm_swing = math.sin(cycle*math.tau)*16*s*gait
        sit_arm= ease_in_out_sine((posture-.45)/.5)
        balance_reach=math.sin(posture*math.pi)*5*s
        for side in (-1,1):
            if embrace > .05:
                continue
            walk_elbow=(torso_x+side*(48*s-arm_swing*.38),shoulder_y+22*s+arm_swing*.38)
            walk_hand=(torso_x+side*(53*s-arm_swing*.58),shoulder_y+39*s+arm_swing*.58)
            rest_elbow=(torso_x+side*(54*s+balance_reach),shoulder_y+24*s)
            rest_hand=(torso_x+side*(64*s+balance_reach),shoulder_y+46*s)
            elbow=(mix(walk_elbow[0],rest_elbow[0],sit_arm),mix(walk_elbow[1],rest_elbow[1],sit_arm))
            hand=(mix(walk_hand[0],rest_hand[0],sit_arm),mix(walk_hand[1],rest_hand[1],sit_arm))
            line(surface,armc,[(torso_x+side*34*s,shoulder_y),elbow,hand],max(5,round(11*s)))
            pygame.draw.circle(surface,(241,248,250),(round(hand[0]),round(hand[1])),round(7*s))


def draw_hug(surface: pygame.Surface, girl: Character, ex: Character, amount: float) -> None:
    """Two soft, bent arms settle around the other's upper back."""
    if amount <= 0:
        return
    gx, nx = girl.x, ex.x
    gy, ny = GROUND-177, GROUND-177
    s = min(girl.scale,ex.scale)
    alpha = round(255*clamp(amount,0,1))
    # Arms arc around the outside edges at different heights. Keeping each
    # path on its own side avoids the X-shaped tangle across their faces.
    arms = (
        # Mara's near arm crosses Noah's upper chest and curls around his side.
        ([(gx+34*s,gy-12*s),(gx+48*s,gy-29*s),(nx+7*s,ny-30*s),(nx+35*s,ny-14*s)], (PINK[0]-25,PINK[1]-12,PINK[2]-8)),
        # His arm rests lower around her back, keeping the two gestures distinct.
        ([(nx-34*s,ny+7*s),(nx-49*s,ny+24*s),(gx-5*s,gy+25*s),(gx-35*s,gy+10*s)], (GREEN[0]-20,GREEN[1]-8,GREEN[2]-10)),
    )
    for points,accent in arms:
        edge=(72,91,105,alpha)
        line(surface,edge,points,max(14,round(22*s)))
        line(surface,(239,247,250,alpha),points,max(9,round(15*s)))
        pygame.draw.circle(surface,accent+(alpha,),(round(points[-1][0]),round(points[-1][1])),round(8*s))


@dataclass
class Snowflake:
    x: float
    y: float
    speed: float
    radius: float
    phase: float
    depth: float


class Snowfall:
    def __init__(self, seed: int = 24) -> None:
        rng = random.Random(seed)
        self.rng = rng
        self.flakes = [Snowflake(rng.uniform(0,WIDTH),rng.uniform(0,HEIGHT),rng.uniform(32,105),rng.uniform(1,4),rng.uniform(0,math.tau),rng.uniform(.25,1)) for _ in range(300)]
        self.layer = pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)

    def update(self, dt: float, intensity: float, wind: float, t: float) -> None:
        for f in self.flakes:
            f.y += f.speed * (0.55+intensity*.9) * dt
            f.x += (math.sin(t*.65+f.phase)*11 + wind*70*f.depth) * dt
            if f.y > HEIGHT+8:
                f.y = -8
                f.x = self.rng.uniform(0, WIDTH)
            if f.x < -8: f.x = WIDTH+8
            if f.x > WIDTH+8: f.x = -8

    def draw(self, surface: pygame.Surface, t: float, intensity: float) -> None:
        self.layer.fill((0,0,0,0))
        for f in self.flakes:
            alpha = round(95+130*f.depth)
            color = (min(255,220+round(25*f.depth)),min(255,237+round(18*f.depth)),255,alpha)
            x = round(f.x + math.sin(t*.6+f.phase)*5)
            pygame.draw.circle(self.layer, color, (x,round(f.y)), max(1,round(f.radius*(.55+intensity*.28))))
        surface.blit(self.layer,(0,0))


class Film:
    # Camera keyframes are (time, world x, world y, zoom). Smooth interpolation
    # makes the change of shot part of the storytelling.
    CAMERA = [
        (0,960,520,.88),(12,960,525,.94),(20,960,535,1.0),(22.5,960,530,1.0),
        (27,995,550,1.40),(32,1140,613,5.0),(35,1140,613,5.0),(37.8,1100,540,1.15),
        (39,1170,540,1.0),(43,1260,540,1.0),(47,1120,555,.96),
        (55,960,550,.95),(58,910,600,1.70),(61,910,613,3.50),(64,910,613,3.50),
        (68,960,540,.90),(78,960,530,.66),(80,960,530,.62),(86,960,530,.62),
    ]

    def __init__(self) -> None:
        self.time = 0.0
        self.paused = False
        self.snow = Snowfall()
        inner_background=pygame.Surface((WIDTH,HEIGHT))
        draw_background(inner_background,0)
        self.background=pygame.Surface((EXT_WIDTH,EXT_HEIGHT))
        self.background.fill((112,143,116))
        for y in range(VERTICAL_OFFSET):
            p=y/max(1,VERTICAL_OFFSET-1)
            color=tuple(round(mix((91,126,155)[i],(113,151,181)[i],p)) for i in range(3))
            pygame.draw.line(self.background,color,(0,y),(EXT_WIDTH,y))
        left_extension=pygame.Surface((WORLD_OFFSET,HEIGHT))
        right_extension=pygame.Surface((WORLD_OFFSET,HEIGHT))
        draw_park_extension(left_extension,193)
        draw_park_extension(right_extension,294)
        self.background.blit(left_extension,(0,VERTICAL_OFFSET))
        self.background.blit(inner_background,(WORLD_OFFSET,VERTICAL_OFFSET))
        self.background.blit(right_extension,(WIDTH+WORLD_OFFSET,VERTICAL_OFFSET))
        # Carry the path and the snowy lawns into the foreground revealed by
        # the final pullback, rather than exposing the edge of the artwork.
        bottom_start=HEIGHT+VERTICAL_OFFSET
        pygame.draw.rect(self.background,(132,155,126),(0,bottom_start,EXT_WIDTH,EXT_HEIGHT-bottom_start))
        path_left=[]; path_right=[]
        for step in range(17):
            p=1+step/16*.66
            y=520+p*560+VERTICAL_OFFSET
            center=960+38*math.sin(p*2.15)+WORLD_OFFSET
            half=52+585*p**1.28
            path_left.append((round(center-half),round(y)))
            path_right.append((round(center+half),round(y)))
        pygame.draw.polygon(self.background,(170,165,148),path_left+path_right[::-1])
        line(self.background,(205,199,182),path_left,5)
        line(self.background,(205,199,182),path_right,5)
        rng=random.Random(744)
        for _ in range(22):
            x=rng.randrange(0,EXT_WIDTH); y=rng.randrange(bottom_start,EXT_HEIGHT); size=rng.randrange(28,68)
            draw_snowdrift(self.background,x,y,size,(218,232,235),rng.random()*20)
        self.world = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.world_wide=pygame.Surface((EXT_WIDTH,EXT_HEIGHT),pygame.SRCALPHA)
        self.frame = pygame.Surface((WIDTH, HEIGHT))
        self.vignette = pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
        for inset in range(105):
            alpha=round(58*((105-inset)/105)**2)
            pygame.draw.rect(self.vignette,(8,23,36,alpha),(inset,inset,WIDTH-inset*2,HEIGHT-inset*2),width=1)
        self.boy = Character("Eli", 910, scarf=BLUE)
        self.girl = Character("Mara", 1015, scarf=PINK, hat=False, feminine=True)
        self.ex = Character("Noah", 2600, scarf=GREEN)

    def camera(self) -> tuple[float,float,float]:
        keys = self.CAMERA
        for i in range(len(keys)-1):
            a,b=keys[i],keys[i+1]
            if a[0] <= self.time <= b[0]:
                p=smooth((self.time-a[0])/(b[0]-a[0]))
                return mix(a[1],b[1],p),mix(a[2],b[2],p),mix(a[3],b[3],p)
        return keys[-1][1],keys[-1][2],keys[-1][3]

    def scene_values(self) -> dict[str,float]:
        t=self.time
        final=smooth((t-63)/13)
        # The approach ends with a small final step at the bench. The look beat
        # precedes the knee bend and the slower, staggered body settle.
        approach_u=clamp((t-.2)/13.1,0,1)
        bench_step_u=clamp((t-13.2)/1.1,0,1)
        self.boy.x=mix(680,895,ease_in_out_sine(approach_u))+15*ease_in_out_sine(bench_step_u)
        self.boy.feet=GROUND
        self.girl.x = mix(780,1000,ease_in_out_sine(approach_u))+15*ease_in_out_sine(bench_step_u)
        self.girl.feet = GROUND
        sit=ease_in_out_sine((t-14.35)/3.1)
        boy_sit=ease_in_out_sine((t-14.65)/3.1)
        bench_glance=smooth((t-12.9)/.35)*(1-smooth((t-13.55)/.45))
        def sit_reaction(contact_time: float) -> tuple[float,float]:
            age=t-contact_time
            if age < 0:
                return 0.0,0.0
            damping=math.exp(-age*3.7)
            bounce=math.sin(age*math.tau*1.55)*damping
            impact=math.exp(-age*9.0)
            return bounce,impact
        girl_bounce,girl_impact=sit_reaction(15.9)
        boy_bounce,boy_impact=sit_reaction(16.2)
        stand=smooth((t-37.0)/1.7)
        chase=smooth((t-38.7)/3.7)
        if t < 22.5:
            self.ex.x=2600
        elif t < 39.5:
            self.ex.x=mix(2600,1380,smooth((t-22.5)/17.0))
        else:
            self.ex.x=1380
        self.ex.feet=GROUND
        self.ex.scale=1.0
        if t >= 38.7:
            self.girl.x=mix(1015,1320,chase)
        hug=smooth((t-42.8)/.8)*(1-smooth((t-46.5)/.7))
        walkaway=smooth((t-47.2)/10.8)
        if t >= 47.2:
            self.girl.x=mix(1320,2520,walkaway)
            self.ex.x=mix(1368,2615,walkaway)
            self.girl.feet=GROUND-132*walkaway
            self.ex.feet=GROUND-132*walkaway
            self.girl.scale=1-.50*walkaway
            self.ex.scale=1-.50*walkaway
        else:
            self.girl.scale=1.0
            self.girl.feet=GROUND
        chase_u=clamp((t-38.7)/3.7,0,1)
        walk_u=clamp((t-47.2)/10.8,0,1)
        approach_speed=min(1,6*approach_u*(1-approach_u))
        bench_step_speed=.34*min(1,6*bench_step_u*(1-bench_step_u))
        approach_speed=max(approach_speed,bench_step_speed)
        chase_speed=min(1,6*chase_u*(1-chase_u))
        walk_speed=min(1,6*walk_u*(1-walk_u))
        ex_u=clamp((t-22.5)/17,0,1)
        ex_speed=min(1,6*ex_u*(1-ex_u))
        ex_distance=(2600-self.ex.x) if t<47.2 else 1220+max(0,self.ex.x-1380)
        return {"final":final,"sit":sit,"stand":stand,"boy_sit":boy_sit,"chase":chase,"hug":hug,
                "bench_glance":bench_glance,"girl_bounce":girl_bounce,"girl_impact":girl_impact,
                "boy_bounce":boy_bounce,"boy_impact":boy_impact,
                "boy_walk_phase":(self.boy.x-680)/44.0,"girl_walk_phase":(self.girl.x-780)/44.0,
                "ex_walk_phase":ex_distance/44.0,
                "walkaway":walkaway,"approach_speed":approach_speed,"chase_speed":chase_speed,
                "walk_speed":walk_speed,"ex_speed":ex_speed,"snow":1+2.35*final,
                "wind":final*.48}

    def draw(self) -> pygame.Surface:
        v=self.scene_values()
        t=self.time
        self.world.fill((0,0,0,0))
        # Bench and seated boy are kept behind the foreground characters.
        draw_bench(self.world)
        # Low drifts build around the frame as the final snow thickens.
        if v["final"] > .02:
            drift_alpha=round(180*v["final"])
            for x,y,w,h in ((75,880,470,20),(545,939,390,19),(1240,884,430,22),(1530,978,500,27)):
                ellipse(self.world,(230,241,246,drift_alpha),(x,y,w,h))
        # Distinct, gentle ground shadows anchor the snow bodies.
        ellipse(self.world,(126,154,171,100),(self.boy.x-65,GROUND-12,130,23))
        # Both walkers decelerate naturally into the bench; Eli remains seated
        # after Mara leaves and is the only character in the final composition.
        couple_walk=v["approach_speed"]
        seated=v["boy_sit"]
        boy_sad=smooth((t-47.5)/2.2)
        self.boy.draw(self.world,t,seated=seated,walking=couple_walk*(1-v["boy_sit"]),
                      facing=1,sad=boy_sad,phase_offset=.18,walk_phase=v["boy_walk_phase"],
                      look_down=v["bench_glance"],sit_bounce=v["boy_bounce"],sit_impact=v["boy_impact"])
        # The ex does not exist in the opening composition. He starts beyond
        # the park edge at the entrance beat and walks left along the path.
        ex_present=t>=22.5 and self.ex.x < WIDTH+220
        ex_facing=-1 if t<47.2 else 1
        exwalk=v["ex_speed"] if t<42.5 else v["walk_speed"]*.70
        if ex_present and t<57.5:
            self.ex.draw(self.world,t,walking=exwalk,facing=ex_facing,
                         embrace=v["hug"],running=0,phase_offset=.38,walk_phase=v["ex_walk_phase"])
        # Mara tracks the newcomer, holds a recognition beat, then runs to him.
        girl_walk=couple_walk*(1-v["sit"])
        if 38.7 <= t < 42.8:
            girl_walk=v["chase_speed"]
        elif t>=47.2:
            girl_walk=v["walk_speed"]*.70
        girl_sit=v["sit"]*(1-v["stand"])
        girl_facing=1
        self.girl.draw(self.world,t,seated=girl_sit,walking=girl_walk,
                       facing=girl_facing,surprise=smooth((t-33.5)/.8)*(1-smooth((t-39.2)/1.0)),
                       embrace=v["hug"],running=v["chase_speed"],phase_offset=.48,
                       walk_phase=v["girl_walk_phase"],look_down=v["bench_glance"],
                       sit_bounce=v["girl_bounce"],sit_impact=v["girl_impact"])
        if ex_present and t<57.5:
            draw_hug(self.world,self.girl,self.ex,v["hug"])
        # Re-draw bench slats in front of seated legs for depth.
        if seated > .82:
            pygame.draw.rect(self.world,(103,72,55),(850,771,370,15),border_radius=5)
            pygame.draw.line(self.world,(185,152,125),(860,774),(1207,774),2)

        # Compose world to camera viewport. Camera coordinates refer to the center.
        cx,cy,z=self.camera()
        source_rect=pygame.Rect(
            round(cx+WORLD_OFFSET-WIDTH/(2*z)),
            round(cy+VERTICAL_OFFSET-HEIGHT/(2*z)),
            round(WIDTH/z),round(HEIGHT/z))
        background_view=self.background.subsurface(source_rect)
        self.frame.blit(pygame.transform.smoothscale(background_view,(WIDTH,HEIGHT)),(0,0))
        self.world_wide.fill((0,0,0,0))
        self.world_wide.blit(self.world,(WORLD_OFFSET,VERTICAL_OFFSET))
        world_view=self.world_wide.subsurface(source_rect)
        self.frame.blit(pygame.transform.smoothscale(world_view,(WIDTH,HEIGHT)),(0,0))
        if v["final"] > .02:
            wash=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
            wash.fill((16,39,62,round(116*v["final"])))
            self.frame.blit(wash,(0,0))
        self.snow.draw(self.frame,t,v["snow"])

        # Letterbox bars and a soft vignette are part of every shot.
        pygame.draw.rect(self.frame,(7,15,23),(0,0,WIDTH,BAR))
        pygame.draw.rect(self.frame,(7,15,23),(0,HEIGHT-BAR,WIDTH,BAR))
        self.frame.blit(self.vignette,(0,0))

        # Final silent hold, fade, then restrained title card.
        if t > 80:
            fade=smooth((t-80)/3.0)
            overlay=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
            overlay.fill((3,10,18,round(255*fade)))
            self.frame.blit(overlay,(0,0))
            if t >= 83.0:
                font=pygame.font.SysFont("georgia",66,bold=False)
                sub=pygame.font.SysFont("georgia",27,italic=True)
                title=font.render("THE LAST SNOWFALL",True,(235,242,246))
                tagline=sub.render("A story about loving someone who was already looking back.",True,(185,202,215))
                alpha=round(255*smooth((t-83.0)/.8))
                title.set_alpha(alpha); tagline.set_alpha(alpha)
                self.frame.blit(title,title.get_rect(center=(WIDTH//2,HEIGHT//2-15)))
                self.frame.blit(tagline,tagline.get_rect(center=(WIDTH//2,HEIGHT//2+53)))
        # Brief opening fade-in.
        if t < 1.6:
            a=round(255*(1-smooth(t/1.6)))
            cover=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA); cover.fill((5,13,23,a)); self.frame.blit(cover,(0,0))
        return self.frame

    def update(self, dt: float) -> None:
        if self.paused: return
        self.time=min(DURATION,self.time+dt)
        final=smooth((self.time-63)/13)
        self.snow.update(dt,1+2.1*final,final*.48,self.time)


def fit_frame(window: pygame.Surface, frame: pygame.Surface) -> None:
    ww,wh=window.get_size()
    scale=min(ww/WIDTH,wh/HEIGHT)
    size=(round(WIDTH*scale),round(HEIGHT*scale))
    rendered=pygame.transform.smoothscale(frame,size)
    window.fill((0,0,0))
    window.blit(rendered,((ww-size[0])//2,(wh-size[1])//2))


def main() -> None:
    pygame.init()
    pygame.display.set_caption("THE LAST SNOWFALL")
    try:
        screen=pygame.display.set_mode((1280,720),pygame.RESIZABLE|pygame.DOUBLEBUF)
    except pygame.error:
        screen=pygame.display.set_mode((WIDTH,HEIGHT))
    clock=pygame.time.Clock()
    film=Film()
    running=True
    while running:
        dt=min(clock.tick(FPS)/1000.0,.05)
        for event in pygame.event.get():
            if event.type==pygame.QUIT: running=False
            elif event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE: running=False
                elif event.key in (pygame.K_SPACE,pygame.K_p): film.paused=not film.paused
                elif event.key==pygame.K_r: film=Film()
            elif event.type==pygame.VIDEORESIZE:
                screen=pygame.display.set_mode(event.size,pygame.RESIZABLE|pygame.DOUBLEBUF)
        film.update(dt)
        fit_frame(screen,film.draw())
        pygame.display.flip()
    pygame.quit()
    sys.exit(0)


if __name__=="__main__":
    main()

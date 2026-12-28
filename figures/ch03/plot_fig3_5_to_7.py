"""第三章图3.5～图3.7。运行本文件重绘中文原理图（14 cm，300 DPI）。
来源为工程 experiments/gpu_comparison/versions/G001/source.tar.gz 中的
sea_clutter_engine.cpp（活动方位表、距离映射）、clutter_rng.cuh（采样）、
clutter_gpu_2d_fast.cu（散射计算、相干叠加）和 echo_convolution.cu（快时间卷积）。
图3.5给出相邻脉冲的全域方位号与活动方位表行号。图3.6(a)参考中期报告图7，按 clutter_rng.cuh::counter_random4
实际掩码和移位校正低位字段，按高位至低位排列，框宽以标注为准。散斑时间字段
存放样本对索引，种子为单独的密钥。图3.6(b)省略固定的空间下标。
图3.7按 experiments/gpu_comparison/results/M007-GPU-040-79-01/output/pdf/baseline.drawio
及上述程序整理主机与设备的任务分配，采用双栏流程图，图中不含试验工况和测试数据。
"""
import sys
from pathlib import Path
from math import atan2, cos, sin, pi
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'common'))
import xdu_plot_style as xdu

ink = '#142F45'
blue = '#185E97'
teal = '#006E68'
rust = '#9E450E'
light = '#EDF2F6'
bfill, tfill, ofill = '#CBE3F9', '#BAEAE1', '#FFE0B6'
border = '#ABBFCF'
scale = xdu.SUPERSAMPLE
def pos(x, y):
    return (round(x*scale), round(y*scale))

def canvas(height):
    global image, draw
    image, draw, _, _ = xdu.new_canvas(height*2.54/300)

def box(x, y, w, h, fill, edge=None, width=2):
    draw.rectangle([pos(x,y),pos(x+w,y+h)], fill, edge, width*scale)

def label(x,y,s,c=ink,pt=10.5):
    if s == '⋯':
        for a in (-16,0,16):
            draw.ellipse([pos(x+a-3,y-3),pos(x+a+3,y+3)],fill=c)
    elif '[sub]' in str(s):
        # 在同一基线上排数学符号，按字号下移下标。
        runs=xdu.parse_rich(s,pt)
        start=x*scale-sum(draw.textlength(v,font=font) for v,font,_ in runs)/2
        for v,font,shift in runs:
            draw.text((start,(y+12)*scale+0.67*shift),v,fill=c,font=font,anchor='ls')
            start+=draw.textlength(v,font=font)
    else:
        xdu.draw_rich(draw,*pos(x,y-4),str(s),pt,c)

def arrow(x,y,u,v,c=ink):
    ang = atan2(v-y,u-x)
    draw.line([pos(x,y),pos(u-13*cos(ang),v-13*sin(ang))], c,3*scale)
    draw.polygon([pos(u,v)]+[pos(u+19*cos(ang+pi+a),v+19*sin(ang+pi+a)) for a in (-.44,.44)],c)

def save(num):
    xdu.save_figure(image,HERE/f'fig3_{num}.png')


def scan():
    canvas(476)
    # 各列固定全域方位号，用行号 a 表示与活动方位表的对应关系。
    cols=[554+308*k for k in range(4)]
    label(193,91,'波束中心方位号')
    label((cols[0]+cols[-1])/2,36,'全域方位号')
    draw.line([pos(406,80),pos(1626,80)],border,2*scale)
    for x,title in zip(cols,('[i]j[/i] − 1','[i]j[/i]','[i]j[/i] + 1','[i]j[/i] + 2')):
        label(x,126,title)
    jc='[i]j[sub]c[/sub][/i]'
    names=(jc+'([i]m[/i]) = [i]j[/i]',jc+'([i]m[/i] + 1) = [i]j[/i] + 1')
    colors=[('#E2EFFA',blue),('#D5EEE7',teal),('#FFEDD3',rust)]
    for r,y in enumerate((220,408)):
        label(193,y,names[r])
        for a,(fill,edge) in enumerate(colors):
            x=cols[a+r]
            box(x-144,y-51,288,102,fill,edge)
            label(x,y,f'[i]a[/i] = {a}',edge)
    for x in cols[1:3]:
        arrow(x,275,x,353)
    save(5)


def window_rows(offset):
    # 纵向对齐的是同一白噪声样本，两侧为相邻输出对应的滤波器系数。
    centers=(401,780,1041,1220,1501)
    widths=(370,370,130,190,270)
    args=('[i]m[/i] − [i]L[/i] + 1','[i]m[/i] − [i]L[/i] + 2',None,'[i]m[/i]','[i]m[/i] + 1')
    top=('[i]L[/i] − 1','[i]L[/i] − 2',None,'0',None)
    bottom=(None,'[i]L[/i] − 1',None,'1','0')
    label(100,offset+72,'[i]y[/i]([i]m[/i])')
    label(100,offset+264,'输入')
    label(100,offset+456,'[i]y[/i]([i]m[/i] + 1)')
    for k,(x,w) in enumerate(zip(centers,widths)):
        fill,edge=('#D5EEE7',teal) if k in (1,2,3) else ('#FFEDD3',rust)
        box(x-w/2,offset+210,w,108,fill,edge)
        label(x,offset+264,'[i]w[/i]('+args[k]+')' if args[k] else '⋯',edge)
        for r,(target,row) in enumerate(((72,top),(456,bottom))):
            if (r==0 and k==4) or (r==1 and k==0):
                continue
            box(x-w/2,offset+target-50,w,100,'#EBF3FC',blue)
            label(x,offset+target,'[i]h[/i]('+row[k]+')' if row[k] else '⋯',blue)
            if k!=2:
                arrow(x,offset+(208 if not r else 320),x,offset+(125 if not r else 403))


def windows():
    canvas(1150)
    # 位号为闭区间，从左向右由高位排到低位，字段宽度按文字排版。
    label(827,43,'Philox 计数器（128 位）')
    pair='[i]p[sub]l[/sub][/i]'
    fields=[
        (313,'127:96',pair+'[63:32]',blue,'#E2EFFA'),
        (313,'95:64',pair+'[31:0]',blue,'#E2EFFA'),
        (155,'63:56','0',ink,'#EDF2F6'),
        (170,'55:48','[i]s[/i]',rust,'#FFEDD3'),
        (223,'47:32','[i]v[/i]',rust,'#FFEDD3'),
        (222,'31:16','[i]j[/i]',teal,'#D5EEE7'),
        (222,'15:0','[i]i[/i]',teal,'#D5EEE7')]
    x=18
    for w,bits,value,c,fill in fields:
        box(x,93,w,69,'white',ink)
        label(x+w/2,126,'['+bits+']')
        box(x,162,w,101,fill,ink)
        label(x+w/2,212,value,c)
        x+=w
    arrow(827,266,827,333)
    out=', '.join(f'[i]B[/i][sub]{k}[/sub]' for k in range(4))
    for x,w,title,c,fc in [(18,472,'密钥 [i]η[/i]（64 位）',blue,'#E2EFFA'),
                           (600,454,'Philox4×32-10',ink,'#F4F7FB'),
                           (1164,472,'('+out+')',teal,'#D5EEE7')]:
        box(x,336,w,103,fc,c)
        label(x+w/2,386,title,c)
    arrow(493,388,597,388)
    arrow(1057,388,1161,388)
    label(827,495,'(a)  Philox 计数器编码与随机数生成')
    window_rows(550)
    label(827,1105,'(b)  相邻脉冲的滤波输入与系数对应关系')
    save(6)

def flow():
    canvas(1825)
    cpu,gpu=383,1307
    mid=827
    edge='#31495C'
    def path(points):
        line=[pos(*p) for p in points]
        if len(points)>2:
            draw.line(line[:-1],edge,3*scale)
        arrow(*points[-2],*points[-1],edge)
    def frame(x,title,color,fill):
        draw.rounded_rectangle([pos(x,12),pos(x+670,1809)],radius=48*scale,fill=fill,outline=color,width=3*scale)
        box(x+3,117,664,1640,'white')
        draw.rounded_rectangle([pos(x+3,1700),pos(x+667,1806)],radius=44*scale,fill='white')
        draw.line([pos(x,116),pos(x+670,116)],color,3*scale)
        label(x+335,65,title,color)
    frame(10,'CPU 主机',blue,'#DDECF9')
    frame(974,'GPU 设备',teal,'#D9EFE9')
    half=248
    def stage(x,y,s):
        items=s.split('/')
        h=62 if len(items)==2 else 45
        box(x-half,y-h,2*half,2*h,'white',edge,2)
        for k,word in enumerate(items):
            label(x,y+(k-(len(items)-1)/2)*55,word)
        return y-h,y+h
    def terminal(x,y,s):
        draw.rounded_rectangle([pos(x-112,y-43),pos(x+112,y+43)],43*scale,'white',edge,2*scale)
        label(x,y,s)
        return y-43,y+43
    def connect(x,a,b):
        path([(x,a[1]+2),(x,b[0]-2)])
    def transfer(y,s,forward=True):
        l,r=cpu+half+2,gpu-half-2
        path([(l if forward else r,y),(r if forward else l,y)])
        box(mid-126,y-37,252,74,'white',edge,2)
        label(mid,y,s)
    begin=terminal(cpu,198,'开始')
    inp=stage(cpu,341,'读入雷达与海面参数')
    connect(cpu,begin,inp)
    alloc=stage(gpu,341,'分配设备内存')
    transfer(341,'初始化')
    static=stage(cpu,508,'构建散射网格/计算静态参数')
    connect(cpu,inp,static)
    resident=stage(gpu,508,'存储静态参数、/滤波器系数及波形')
    connect(gpu,alloc,resident)
    transfer(508,'静态数据')
    scan=stage(cpu,714,'确定受照方位/计算方位方向图权重')
    connect(cpu,static,scan)
    cell=stage(gpu,714,'确定散射单元索引')
    connect(gpu,resident,cell)
    transfer(714,'方位与权重')
    white=stage(gpu,860,'重建复高斯白噪声')
    connect(gpu,cell,white)
    fir=stage(gpu,1017,'慢时间滤波与幅度变换/天线增益加权')
    connect(gpu,white,fir)
    add=stage(gpu,1174,'沿方位相干叠加')
    connect(gpu,fir,add)
    scatter=stage(cpu,1174,'距离映射与累加')
    transfer(1174,'散射响应',False)
    impulse=stage(cpu,1314,'形成距离冲激响应')
    connect(cpu,scatter,impulse)
    conv=stage(gpu,1314,'与发射波形卷积')
    transfer(1314,'冲激响应')
    out=stage(gpu,1454,'截取接收窗内回波')
    connect(gpu,conv,out)
    result=stage(cpu,1454,'输出海杂波回波')
    transfer(1454,'杂波回波',False)
    yy=1605
    pts=[(cpu,yy-84),(cpu+half,yy),(cpu,yy+84),(cpu-half,yy),(cpu,yy-84)]
    draw.line([pos(*q) for q in pts],edge,3*scale)
    label(cpu,yy,'仿真结束？')
    connect(cpu,result,(yy-84,yy+84))
    path([(cpu-half-2,yy),(57,yy),(57,611),(cpu,611)])
    draw.ellipse([pos(cpu-6,605),pos(cpu+6,617)],fill=edge)
    label(99,yy-44,'否')
    label(730,yy-41,'是')
    release=stage(gpu,yy,'释放设备内存')
    path([(cpu+half+2,yy),(gpu-half-2,yy)])
    end=terminal(gpu,1740,'结束')
    connect(gpu,release,end)
    save(7)

if __name__=='__main__':
    scan()
    windows()
    flow()

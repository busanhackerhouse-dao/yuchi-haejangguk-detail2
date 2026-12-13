"""원본 영상(R7 log 촬영)에서 보정된 루프 mp4 / GIF / 제작과정 몽타주 영상을 만든다."""
import subprocess, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '..', '유치회관_영상원본')
A = os.path.join(ROOT, 'assets')
GRADE = ("eq=contrast=1.38:saturation=1.75:gamma=1.04:brightness=0.025,"
         "colorbalance=rs=0.05:gs=0.01:bs=-0.05:rm=0.04:bm=-0.04:rh=0.02:bh=-0.02,"
         "unsharp=5:5:0.5")
FONT = "C\\:/Windows/Fonts/malgunbd.ttf"

def dur(f):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).decode())

def run(args):
    subprocess.run(['ffmpeg','-v','error','-y']+args, check=True)

# name, clip, start ratio, seconds
CLIPS = [
    ('hero_boil', 8882, 0.30, 6.0),
    ('grill_row', 8881, 0.40, 4.0),
    ('cauldron', 8561, 0.30, 3.5),
    ('ugeoji', 8563, 0.30, 3.5),
    ('pack', 8843, 0.50, 3.0),
    ('scale', 8850, 0.35, 3.5),
    ('fill', 8847, 0.35, 3.5),
    ('pour', 8800, 0.30, 4.0),
    ('spoon', 8798, 0.35, 3.5),
    ('blueribbon', 8537, 0.20, 3.5),
    ('sign', 8558, 0.30, 3.5),
    ('rnd', 8566, 0.30, 3.0),
    ('stacks', 8546, 0.30, 3.5),
]

def loops():
    for name, c, r, s in CLIPS:
        f = os.path.join(SRC, f'R7__{c}.MP4'); st = max(0, dur(f)*r)
        mp4 = os.path.join(A, 'loop', f'{name}.mp4')
        run(['-ss', f'{st:.2f}', '-t', str(s), '-i', f, '-an', '-vf', f'scale=1280:-2,{GRADE},fps=30',
             '-c:v','libx264','-crf','24','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart', mp4])
        poster = os.path.join(A, 'loop', f'{name}.jpg')
        run(['-ss','0.5','-i', mp4, '-frames:v','1','-q:v','3', poster])
        gif = os.path.join(A, 'gif', f'{name}.gif')
        run(['-t','2.6','-i', mp4, '-vf', 'fps=10,scale=860:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle',
             '-loop','0', gif])
        print(name, round(os.path.getsize(gif)/1e6,1),'MB gif')

def montage():
    """제작과정 몽타주: 매장 → R&D → 솥 → 우거지 → 손포장 → 계량 → 육수 → 집 냄비 → 완성"""
    seq = [('sign','수원 인계동, 1976년부터 해장국을 끓여 온 집'),
           ('rnd','밀키트는 유치회관 R&D 주방에서 만듭니다'),
           ('cauldron','큰 솥에서 고기를 삶고'),
           ('ugeoji','배추 우거지를 데쳐'),
           ('pack','한 팩씩 손으로 담고'),
           ('scale','저울에 달아 확인합니다'),
           ('fill','뼈 육수를 채워 봉하면'),
           ('pour','집에서는 해동 후 냄비에 붓고'),
           ('hero_boil','8분 끓이면 매장의 그 한 그릇')]
    parts=[]
    for i,(n,t) in enumerate(seq):
        out=os.path.join(A,'video',f'_p{i}.mp4'); parts.append(out)
        d = 3.0
        vf=(f"scale=1280:720,fade=t=in:st=0:d=0.25,fade=t=out:st={d-0.25}:d=0.25,"
            f"drawbox=x=0:y=ih-150:w=iw:h=150:color=black@0.45:t=fill,"
            f"drawtext=fontfile='{FONT}':text='{t}':fontcolor=white:fontsize=38:x=(w-text_w)/2:y=h-75-text_h/2:fix_bounds=1")
        run(['-i',os.path.join(A,'loop',f'{n}.mp4'),'-t',str(d),'-vf',vf,'-an','-c:v','libx264','-crf','21','-pix_fmt','yuv420p','-r','30',out])
    # end card
    end=os.path.join(A,'video','_end.mp4'); parts.append(end)
    run(['-f','lavfi','-i','color=c=0x17110d:s=1280x720:d=3:r=30','-vf',
         f"drawtext=fontfile='{FONT}':text='유치회관 해장국':fontcolor=0xf3e9d8:fontsize=76:x=(w-tw)/2:y=260,"
         f"drawtext=fontfile='{FONT}':text='700g · 해동 후 8분 · 냉동 보관':fontcolor=0xc9a76b:fontsize=38:x=(w-tw)/2:y=380,"
         "fade=t=in:st=0:d=0.4",'-c:v','libx264','-crf','21','-pix_fmt','yuv420p',end])
    lst=os.path.join(A,'video','_list.txt')
    open(lst,'w',encoding='utf-8').write(''.join(f"file '{p.replace(os.sep,'/')}'\n" for p in parts))
    out=os.path.join(A,'video','유치회관해장국_제작과정_16x9.mp4')
    run(['-f','concat','-safe','0','-i',lst,'-c:v','libx264','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',out])
    for p in parts+[lst]: os.remove(p)
    print('montage', round(os.path.getsize(out)/1e6,1),'MB')

def copy_existing():
    Y = os.path.join(ROOT,'..')
    items = [('ad1/reels/reel_A_story.mp4','유치회관해장국_사장님이야기_9x16.mp4'),
             ('블로그_해동끓이는법/video/유치회관해장국_HOWTO_16x9_기존본.mp4','유치회관해장국_조리법_16x9.mp4'),
             ('블로그_밀키트_선물보내기/video/유치회관해장국_밀키트_선물보내는법_쇼츠_9x16.mp4','유치회관해장국_선물보내는법_9x16.mp4')]
    for s,d in items:
        out=os.path.join(A,'video',d)
        run(['-i',os.path.join(Y,s),'-c:v','libx264','-crf','24','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',out])
        run(['-ss','1.5','-i',out,'-frames:v','1','-q:v','3',out[:-4]+'.jpg'])
        print(d, round(os.path.getsize(out)/1e6,1),'MB')

if __name__=='__main__':
    steps = sys.argv[1:] or ['loops','montage','copy']
    if 'loops' in steps: loops()
    if 'montage' in steps: montage()
    if 'copy' in steps: copy_existing()

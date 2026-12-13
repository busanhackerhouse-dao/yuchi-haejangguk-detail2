"""index.html → 스마트스토어 업로드용 블록 파일(이미지 JPG / GIF / MP4)과 전체 미리보기 생성"""
import asyncio, os, shutil, sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'upload')

async def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    url = 'file:///' + os.path.join(ROOT, 'index.html').replace('\\', '/') + '?export'
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 860, 'height': 1400}, device_scale_factor=2)
        await pg.goto(url, wait_until='networkidle')
        await pg.evaluate('document.fonts.ready')
        await pg.wait_for_timeout(800)
        blocks = await pg.query_selector_all('.blk')
        order = []
        for i, el in enumerate(blocks, 1):
            t = await el.get_attribute('data-type')
            n = f'{i:02d}'
            if t == 'image':
                name = await el.get_attribute('data-name')
                tmp = os.path.join(OUT, '_tmp.png')
                await el.screenshot(path=tmp)
                im = Image.open(tmp).convert('RGB')
                im = im.resize((860, round(im.height * 860 / im.width)), Image.LANCZOS)
                fn = f'{n}_이미지_{name.split("_",1)[1]}.jpg'
                im.save(os.path.join(OUT, fn), quality=90, optimize=True)
                os.remove(tmp)
            else:
                src = os.path.join(ROOT, await el.get_attribute('data-file'))
                kind = 'GIF' if t == 'gif' else '동영상'
                fn = f'{n}_{kind}_{os.path.basename(src)}'
                shutil.copy(src, os.path.join(OUT, fn))
            order.append(fn)
        # 전체 미리보기 (GIF/영상은 정지 화면)
        await pg.screenshot(path=os.path.join(OUT, '_tmp_full.png'), full_page=True)
        im = Image.open(os.path.join(OUT, '_tmp_full.png')).convert('RGB')
        im = im.resize((860, round(im.height * 860 / im.width)), Image.LANCZOS)
        im.save(os.path.join(OUT, '00_전체미리보기_860.jpg'), quality=82)
        os.remove(os.path.join(OUT, '_tmp_full.png'))
        await b.close()
    with open(os.path.join(OUT, '업로드순서.txt'), 'w', encoding='utf-8') as f:
        f.write('스마트에디터에 위에서부터 이 순서대로 올리세요. (이미지/GIF는 사진 추가, 동영상은 동영상 추가)\n\n')
        f.write('\n'.join(order))
    print('\n'.join(order))

asyncio.run(main())

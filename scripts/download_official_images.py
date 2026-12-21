#!/usr/bin/env python3
"""Download official reference images used in the guide."""
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import sys

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / 'README.md'
OUT = ROOT / 'minecraft_guide_images' / 'official'
BEGIN = '<!-- official-images:start -->'
END = '<!-- official-images:end -->'
IMAGES = [
    ('joycon_front', 'https://assets.nintendo.com.au/image/upload/f_auto/q_auto/v1688092395/NAL/Support/switch_joycon_front_diagram', '닌텐도 공식 Joy-Con 앞면'),
    ('joycon_back', 'https://assets.nintendo.com.au/image/upload/f_auto/q_auto/v1688092395/NAL/Support/switch_joycon_back_diagram', '닌텐도 공식 Joy-Con 뒷면'),
    ('joycon_horizontal', 'https://www.nintendo.com/eu/media/download_import/hac_lineart_hands_joycon_left_large.png', '닌텐도 공식 Joy-Con 하나를 가로로 잡은 모습'),
    ('joycon_pair', 'https://www.nintendo.com/eu/media/download_import/hac_lineart_hands_joycon_both_small.png', '닌텐도 공식 Joy-Con 두 개를 양손으로 잡은 모습'),
    ('hunger', 'https://www.minecraft.net/content/dam/minecraftnet/games/minecraft/screenshots/Health_Hunger.jpg?v=1718377953250', '마인크래프트 공식 배고픔 표시'),
    ('oxygen', 'https://www.minecraft.net/content/dam/minecraftnet/games/minecraft/screenshots/Health_bubbles_closeup.jpg?v=1718377870791', '마인크래프트 공식 수중 공기 방울'),
    ('bed', 'https://feedback.minecraft.net/hc/article_attachments/17540657849869', '마인크래프트 공식 침대 화면'),
]

def image_ext(data):
    if data.startswith(b'\x89PNG\r\n\x1a\n'): return '.png'
    if data.startswith(b'\xff\xd8\xff'): return '.jpg'
    if data.startswith((b'GIF87a', b'GIF89a')): return '.gif'
    if data.startswith(b'RIFF') and data[8:12] == b'WEBP': return '.webp'
    return None

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    failures = []
    downloaded = []
    for key, url, label in IMAGES:
        try:
            req = Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; MinecraftGuide/1.0)', 'Accept': 'image/*'})
            with urlopen(req, timeout=30) as response:
                data = response.read(15_000_001)
            if len(data) > 15_000_000:
                raise ValueError('이미지가 15 MB를 초과합니다')
            ext = image_ext(data)
            if not ext:
                raise ValueError('이미지가 아닌 응답입니다 (사이트 차단 또는 오류 페이지일 수 있습니다)')
            dest = OUT / (key + ext)
            dest.write_bytes(data)
            downloaded.append((label, dest.relative_to(ROOT).as_posix()))
            print(f'성공: {label} → {dest.relative_to(ROOT)}')
        except (HTTPError, URLError, TimeoutError, OSError, ValueError) as exc:
            failures.append(label)
            print(f'실패: {label} — {exc}', file=sys.stderr)
    # README links are maintained in their relevant sections; never append a gallery.
    print(f'\n완료: 이번 실행 성공 {len(downloaded)}개, 실패 {len(failures)}개. 기존 안내 그림은 유지됩니다.')
    if failures:
        print('실패한 항목은 사이트 접근 제한일 수 있습니다. 다시 실행해도 됩니다.', file=sys.stderr)
    return 1 if failures else 0

if __name__ == '__main__':
    raise SystemExit(main())

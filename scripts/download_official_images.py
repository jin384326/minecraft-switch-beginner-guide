#!/usr/bin/env python3
"""Download official images and add successful downloads to the guide."""
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import re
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
    # Keep any previously downloaded valid image when a later retry fails.
    found = []
    for key, _, label in IMAGES:
        for ext in ('.png', '.jpg', '.gif', '.webp'):
            file = OUT / (key + ext)
            if file.is_file() and image_ext(file.read_bytes()) == ext:
                found.append((label, file.relative_to(ROOT).as_posix()))
                break
    guide = README.read_text(encoding='utf-8')
    guide = re.sub(r'\n*' + re.escape(BEGIN) + r'.*?' + re.escape(END) + r'\n*', '\n\n', guide, flags=re.S)
    if found:
        block = BEGIN + '\n## 공식 참고 이미지\n\n공식 사이트에서 내려받은 이미지입니다. 스위치 버튼과 게임 화면의 세부 모습은 버전에 따라 다를 수 있습니다.\n\n'
        block += '\n\n'.join(f'![{label}]({path})\n\n*{label}*' for label, path in found)
        block += '\n\n출처: [Nintendo Joy-Con 안내](https://www.nintendo.com/au/support/articles/joy-con-controller-diagram/), [Nintendo Joy-Con 잡는 방법](https://www.nintendo.com/en-gb/Support/Troubleshooting/How-to-Hold-the-Joy-Con-Single-and-Multiplayer--1516275.html), [Minecraft 체력 안내](https://www.minecraft.net/en-us/article/health-minecraft), [Minecraft 침대 화면](https://feedback.minecraft.net/hc/en-us/articles/17540689688589-Minecraft-Beta-Preview-1-20-20-21).\n' + END + '\n\n'
        marker = '## 1. 새 월드 만들기'
        if marker not in guide:
            raise SystemExit('README의 삽입 위치를 찾지 못했습니다. 이미지는 저장되었지만 문서는 수정하지 않았습니다.')
        guide = guide.replace(marker, block + marker, 1)
        README.write_text(guide, encoding='utf-8')
    print(f'\n완료: 이번 실행 성공 {len(downloaded)}개, 실패 {len(failures)}개. 기존 안내 그림은 유지됩니다.')
    if failures:
        print('실패한 항목은 사이트 접근 제한일 수 있습니다. 다시 실행해도 됩니다.', file=sys.stderr)
    return 1 if failures else 0

if __name__ == '__main__':
    raise SystemExit(main())

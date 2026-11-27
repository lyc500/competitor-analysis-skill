from pathlib import Path
from PIL import Image, ImageDraw
import argparse, json, math, re

parser=argparse.ArgumentParser()
parser.add_argument('name')
parser.add_argument('--start',type=int,default=0)
parser.add_argument('--limit',type=int,default=9)
args=parser.parse_args()
root=Path(__file__).resolve().parent.parent
rows=json.loads((root/'inputs/captures-browser.json').read_text())[args.start:args.start+args.limit]
width,height=320,750
sheet=Image.new('RGB',(width*3,height*math.ceil(len(rows)/3)),'#e9eef4')
draw=ImageDraw.Draw(sheet)
for i,row in enumerate(rows):
    im=Image.open(row['path']).convert('RGB')
    im.thumbnail((300,710))
    x,y=(i%3)*width,(i//3)*height
    number=re.search(r'截图 (\d+)',row['title']).group(1)
    draw.text((x+10,y+8),f'{args.start+i}: screen {number} / {row["id"][-6:]}',fill='black')
    sheet.paste(im,(x+10,y+32))
output=root/'reviews'/f'{args.name}.jpg'
sheet.save(output,quality=90)
print(output)

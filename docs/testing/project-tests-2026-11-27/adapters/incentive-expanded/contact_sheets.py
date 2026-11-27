from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,sys
b=Path(__file__).resolve().parent
rs=json.loads((b/'inputs/captures-browser.json').read_text());f=ImageFont.truetype('/System/Library/Fonts/STHeiti Light.ttc',18)
for key in {r['caseId'] for r in rs}:
 if len(sys.argv)>1 and key not in sys.argv[1:]:continue
 rows=[r for r in rs if r['caseId']==key]
 for start in range(0,len(rows),6):
  subset=rows[start:start+6];s=Image.new('RGB',(360*len(subset),840),'white');d=ImageDraw.Draw(s)
  for n,r in enumerate(subset):
   im=Image.open(r['path']);im.thumbnail((350,785));s.paste(im,(360*n,40));d.text((360*n+4,8),r['title'].split(' - ')[0],font=f,fill='#111')
  s.save(b/'reviews'/f'{key}-{start//6}.jpg',quality=92)
print({'raw':len(rs),'case_search_buckets':len({r['caseId'] for r in rs})})

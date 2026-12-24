"""Pictures side by side: zsh parts/arch_men/tools/py.sh parts/eca/tools/row.py <out.jpg> <height> <picture> <picture> ..."""
import sys
from PIL import Image
I = [Image.open(f).convert('RGB') for f in sys.argv[3:]]; h = int(sys.argv[2]); I = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in I]; R = Image.new('RGB', (sum(i.width + 6 for i in I), h)); x = 0
for i in I: R.paste(i, (x, 0)); x += i.width + 6
R.save(sys.argv[1], quality=88); print(R.size)

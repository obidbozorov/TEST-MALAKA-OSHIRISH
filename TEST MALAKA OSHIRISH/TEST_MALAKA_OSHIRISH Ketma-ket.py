
import pandas as pd
import json
import re
from pathlib import Path

EXCEL_PATH = "tests.xlsx"  # <- Excel faylingiz nomi
SHEET_NAME = 0                # <- kerakli varaq (nom ham bo‘lishi mumkin)
OUTPUT_HTML = "Jami ketma-ketlikda hammasi.html"     # <- natija

# Ustun nomini normalizatsiya qilish
def norm(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[’'`]", "", s)              # apostroflarni olib tashlash
    s = re.sub(r"\s+", " ", s)               # ortiqcha bo‘shliq
    tr = str.maketrans("ўғқҳ", "ugqh")       # kira-kodlarni soddalashtirish
    s = s.translate(tr)
    return s

df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_NAME)

# Ustunlar xaritasi
cols = {norm(c): c for c in df.columns}

# Savol ustuni
q_col = None
for cand in ["savol", "савол", "question"]:
    if cand in cols: q_col = cols[cand]; break
if not q_col:
    raise SystemExit("Savol ustuni topilmadi (Savol).")

# To‘g‘ri javob ustuni
ok_col = None
for cand in ["togri javob", "to'g'ri javob", "тўғри жавоб", "correct", "togri"]:
    if cand in cols: ok_col = cols[cand]; break
if not ok_col:
    raise SystemExit("To‘g‘ri javob ustuni topilmadi (To‘g‘ri javob).")

# Noto‘g‘ri javob ustunlari (1..N)
wrong_cols = []
for k, v in cols.items():
    if k.startswith("notogri") or k.startswith("noto'gri") or k.startswith("нотўғри") or k in ["wrong", "incorrect"]:
        wrong_cols.append(v)
if not wrong_cols:
    raise SystemExit("Hech bo‘lmasa bitta Noto‘g‘ri javob ustuni kerak.")

# JSON tuzish
items = []
for _, row in df.iterrows():
    q = str(row[q_col]).strip()
    if not q or q.lower() == "nan":
        continue
    correct = str(row[ok_col]).strip()
    wrongs = []
    for wc in wrong_cols:
        val = str(row.get(wc, "")).strip()
        if val and val.lower() != "nan":
            wrongs.append(val)
    if not correct:
        continue
    items.append({
        "question": q,
        "correct": correct,
        "wrongs": wrongs
    })

quiz_json = json.dumps(items, ensure_ascii=False)

# HTML shablon (JS bilan)
html = f"""<!DOCTYPE html>
<html lang="uz">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Test — avtomatik</title>
<style>
  body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif; margin: 24px; }}
  h1 {{ margin: 0 0 16px; }}
  .qcard {{ border: 1px solid #ddd; border-radius: 12px; padding: 16px; margin: 12px 0; }}
  .qtitle {{ font-weight: 600; margin-bottom: 10px; }}
  .options {{ display: grid; gap: 8px; }}
  button.opt {{
    border: 1px solid #e0e0e0; border-radius: 10px; padding: 10px 12px; cursor: pointer; text-align: left;
    background: #fff; transition: transform .02s ease-in-out, border-color .2s;
  }}
  button.opt:hover {{ border-color: #bbb; }}
  button.opt.correct {{ border-color: #22aa44; outline: 2px solid #22aa4455; }}
  button.opt.wrong   {{ border-color: #d33;    outline: 2px solid #ff000055; }}
  .msg {{ margin-top: 8px; font-size: 14px; }}
  .ok {{ color: #1f8f3a; }}
  .bad {{ color: #c62828; }}
  .topbar {{ display:flex; gap:12px; align-items:center; margin-bottom:12px; flex-wrap: wrap; }}
  .muted {{ color:#666; font-size:14px; }}
</style>
</head>
<body>

<div class="topbar">
  <h1>Test savollari</h1>
  <div class="muted" id="counter"></div>
  <button id="reshuffle">Variantlarni qayta aralashtir</button>
</div>

<div id="container"></div>

<script>
const DATA = {quiz_json};   // Excel’dan keldi

// Savol-blok yasash
function makeQuestionCard(item, idx) {{
  const div = document.createElement('div');
  div.className = 'qcard';

  const title = document.createElement('div');
  title.className = 'qtitle';
  title.textContent = (idx+1) + '. ' + item.question;
  div.appendChild(title);

  // Variantlarni tayyorlash va aralashtirish
  const options = [{{ text: item.correct, isCorrect: true }}]
    .concat(item.wrongs.map(w => ({{ text: w, isCorrect: false }})));

  // Fisher–Yates shuffle
  for (let i = options.length - 1; i > 0; i--) {{
    const j = Math.floor(Math.random() * (i + 1));
    [options[i], options[j]] = [options[j], options[i]];
  }}

  const box = document.createElement('div');
  box.className = 'options';

  let answered = false;

  options.forEach(opt => {{
    const btn = document.createElement('button');
    btn.className = 'opt';
    btn.type = 'button';
    btn.textContent = opt.text;

    btn.addEventListener('click', () => {{
      if (answered) return;
      answered = true;
      if (opt.isCorrect) {{
        btn.classList.add('correct');
        msg.innerHTML = '<span class="ok">To‘g‘ri ✅</span>';
      }} else {{
        btn.classList.add('wrong');
        msg.innerHTML = '<span class="bad">Noto‘g‘ri ❌</span>';
        // To‘g‘ri javobni ko‘rsatish
        for (const b of box.querySelectorAll('button.opt')) {{
          if (b.textContent.trim() === item.correct.trim()) {{
            b.classList.add('correct');
            break;
          }}
        }}
      }}
    }});

    box.appendChild(btn);
  }});

  const msg = document.createElement('div');
  msg.className = 'msg';
  div.appendChild(box);
  div.appendChild(msg);

  return div;
}}

function renderAll() {{
  const root = document.getElementById('container');
  root.innerHTML = '';
  DATA.forEach((item, i) => root.appendChild(makeQuestionCard(item, i)));
  document.getElementById('counter').textContent = DATA.length + ' ta savol';
}}

document.getElementById('reshuffle').addEventListener('click', renderAll);
renderAll();
</script>
</body>
</html>
"""

Path(OUTPUT_HTML).write_text(html, encoding="utf-8")
print(f"OK: {OUTPUT_HTML} yaratildi ({len(items)} ta savol).")

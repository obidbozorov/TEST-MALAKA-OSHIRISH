import pandas as pd
import json
import re
from pathlib import Path
from datetime import datetime
EXCEL_PATH = "tests.xlsx"          # <- Excel faylingiz nomi
SHEET_NAME = 0                     # <- kerakli varaq (nom ham bo‘lishi mumkin)
OUTPUT_HTML = "Jami testlar "+datetime.today().strftime('%Y-%m-%d')+".html"

# Ustun nomini normalizatsiya qilish
def norm(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"['`’ʻ]", "", s)             # apostroflarni olib tashlash
    s = re.sub(r"\s+", " ", s)               # ortiqcha bo'shliq
    tr = str.maketrans("ўғқҳ", "ugqh")       # cyrillic -> latin soddalashtirish
    s = s.translate(tr)
    return s

df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_NAME)
print(f"Excel fayldan {len(df)} ta qator o'qildi.")

# Ustunlar xaritasi
cols = {norm(c): c for c in df.columns}
print("Mavjud ustunlar:", list(df.columns))

# Savol ustuni
q_col = None
for cand in ["savol", "савол", "question"]:
    if cand in cols:
        q_col = cols[cand]
        break
if not q_col:
    print("Qidirilgan ustun nomlari: savol, савол, question")
    raise SystemExit("Savol ustuni topilmadi.")

# To'g'ri javob ustuni
ok_col = None
for cand in ["togri javob", "to'g'ri javob", "тўғри жавоб", "correct", "togri"]:
    if cand in cols:
        ok_col = cols[cand]
        break
if not ok_col:
    print("Qidirilgan ustun nomlari: togri javob, to'g'ri javob, тўғри жавоб, correct, togri")
    raise SystemExit("To'g'ri javob ustuni topilmadi.")

# Noto'g'ri javob ustunlari (1..N)
wrong_cols = []
for k, v in cols.items():
    if (
        k.startswith("notogri")
        or k.startswith("noto'gri")
        or k.startswith("нотўғри")
        or k in ["wrong", "incorrect"]
    ):
        wrong_cols.append(v)

# Deterministik tartib (ustunlar ko‘rinishidagi o‘rniga qarab)
wrong_cols = sorted(wrong_cols, key=lambda x: list(df.columns).index(x)) if wrong_cols else []

if not wrong_cols:
    print("Qidirilgan ustun nomlari: notogri*, noto'gri*, нотўғри*, wrong, incorrect")
    raise SystemExit("Hech bo'lmasa bitta Noto'g'ri javob ustuni kerak.")

print(f"Topilgan ustunlar - Savol: {q_col}, To'g'ri: {ok_col}, Noto'g'ri: {len(wrong_cols)} ta")

# JSON tuzish
items = []
for _, row in df.iterrows():
    q_val = row.get(q_col, None)
    if pd.isna(q_val):
        continue
    q = str(q_val).strip()
    if not q:
        continue

    c_val = row.get(ok_col, None)
    if pd.isna(c_val):
        continue
    correct = str(c_val).strip()
    if not correct:
        continue

    wrongs = []
    for wc in wrong_cols:
        val = row.get(wc, None)
        if pd.isna(val):
            continue
        s = str(val).strip()
        if s:
            wrongs.append(s)

    items.append({
        "question": q,
        "correct": correct,
        "wrongs": wrongs
    })

print(f"Jami {len(items)} ta yaroqli savol topildi.")

# E'tibor: Python tomonida tanlash yo‘q — BARCHA savollar HTML/JS ga beriladi.
quiz_json = json.dumps(items, ensure_ascii=False)

# HTML shablon (JS bilan va ball hisobi)
html = f"""<!DOCTYPE html>
<html lang="uz">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Test — avtomatik</title>
<style>
  body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif; margin: 24px; background: #f8f9fa; }}
  h1 {{ margin: 0 0 16px; color: #2c3e50; }}
  .topbar {{ 
    display: grid; grid-template-columns: 1fr auto auto auto auto; gap: 12px; align-items: center; 
    margin-bottom: 20px; background: white; padding: 20px; border-radius: 12px; 
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  }}
  .score-panel {{
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white; padding: 15px 20px; border-radius: 12px; 
    text-align: center; min-width: 200px;
  }}
  .score-big {{ font-size: 24px; font-weight: bold; margin-bottom: 5px; }}
  .score-small {{ font-size: 14px; opacity: 0.9; }}
  .qcard {{ 
    border: 1px solid #e3e6ea; border-radius: 12px; padding: 20px; 
    margin: 16px 0; background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    transition: transform 0.2s ease;
  }}
  .qcard:hover {{ transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
  .qtitle {{ font-weight: 600; margin-bottom: 15px; font-size: 16px; line-height: 1.5; }}
  .options {{ display: grid; gap: 10px; }}
  button.opt {{
    border: 2px solid #e9ecef; border-radius: 10px; padding: 12px 16px; 
    cursor: pointer; text-align: left; background: #fff; 
    transition: all 0.2s ease; font-size: 14px; position: relative;
  }}
  button.opt:hover {{ border-color: #6c757d; transform: translateX(4px); }}
  button.opt.correct {{ 
    border-color: #28a745; background: #d4edda; color: #155724;
    box-shadow: 0 0 0 3px rgba(40, 167, 69, 0.25);
  }}
  button.opt.wrong {{ 
    border-color: #dc3545; background: #f8d7da; color: #721c24;
    box-shadow: 0 0 0 3px rgba(220, 53, 69, 0.25);
  }}
  button.opt:disabled {{ cursor: not-allowed; }}
  .msg {{ margin-top: 12px; font-size: 14px; font-weight: 500; }}
  .ok {{ color: #28a745; }}
  .bad {{ color: #dc3545; }}
  .muted {{ color: #6c757d; font-size: 14px; }}
  .btn {{ 
    background: #007bff; color: white; border: none; padding: 10px 20px; 
    border-radius: 8px; cursor: pointer; font-size: 14px; transition: background 0.2s;
  }}
  .btn:hover {{ background: #0056b3; }}
  .progress-bar {{
    width: 100%; height: 8px; background: #e9ecef; border-radius: 4px; 
    overflow: hidden; margin: 10px 0;
  }}
  .progress-fill {{
    height: 100%; background: linear-gradient(90deg, #28a745, #20c997); 
    transition: width 0.3s ease; width: 0%;
  }}
  .final-result {{
    background: linear-gradient(135deg, #28a745, #20c997); color: white;
    padding: 30px; border-radius: 15px; text-align: center; margin: 20px 0;
    display: none;
  }}
  .final-score {{ font-size: 48px; font-weight: bold; margin: 20px 0; }}
  .final-text {{ font-size: 18px; margin-bottom: 10px; }}
  .controls-inline {{ display:flex; align-items:center; gap:8px; flex-wrap:wrap; }}
  .num-input {{ width:90px; padding:6px 8px; border:1px solid #ced4da; border-radius:8px; font-size:14px; }}
  .label {{ font-size:14px; color:#343a40; }}
</style>
</head>
<body>

<div class="topbar">
  <h1 style="margin-right:8px;">Test savollari</h1>

  <div class="controls-inline">
    <label for="questionCount" class="label">Savollar soni:</label>
    <input type="number" id="questionCount" value="100" min="1" class="num-input" title="Nechta savol tanlanadi">
  </div>

  <div class="score-panel">
    <div class="score-big" id="score">0 / 0</div>
    <div class="score-small">To'g'ri javoblar</div>
    <div class="progress-bar">
      <div class="progress-fill" id="progress"></div>
    </div>
  </div>

  <div class="muted" id="counter">0 ta savol</div>

  <button class="btn" id="reshuffle" title="Bazadan qayta tanlash">Qayta tanlash</button>
  <button class="btn" id="restart" style="background:#6c757d;" title="Natijalarni nolga tushirib, qaytadan tanlash">Qayta boshlash</button>
</div>

<div class="final-result" id="finalResult">
  <div class="final-text">🎉 Test yakunlandi! 🎉</div>
  <div class="final-score" id="finalScore">0%</div>
  <div class="final-text" id="finalMessage">Ajoyib natija!</div>
</div>

<div id="container"></div>

<script>
const ALL = {quiz_json};   // BARCHA savollar
let DATA = [];             // Joriy tanlangan savollar
let correctAnswers = 0;
let answeredQuestions = 0;
let totalQuestions = 0;

function shuffleArray(a) {{
  for (let i = a.length - 1; i > 0; i--) {{
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }}
  return a;
}}

function sampleWithoutReplacement(arr, k) {{
  const copy = arr.slice();
  shuffleArray(copy);
  return copy.slice(0, Math.min(k, copy.length));
}}

// Foydalanuvchi kiritgan sonda tanlash
function resetData() {{
  const el = document.getElementById('questionCount');
  let userCount = parseInt(el.value, 10);
  if (isNaN(userCount)) userCount = 100;
  userCount = Math.max(1, Math.min(userCount, ALL.length)); // 1..ALL.length
  el.value = userCount; // normallashtirib qo'yamiz
  DATA = sampleWithoutReplacement(ALL, userCount);
}}

function updateScore() {{
  totalQuestions = DATA.length;
  document.getElementById('score').textContent = (correctAnswers + ' / ' + totalQuestions);
  const percentage = totalQuestions > 0 ? (correctAnswers / totalQuestions) * 100 : 0;
  const progress = totalQuestions > 0 ? (answeredQuestions / totalQuestions) * 100 : 0;
  document.getElementById('progress').style.width = progress + '%';

  if (answeredQuestions === totalQuestions && totalQuestions > 0) {{
    showFinalResult(percentage);
  }}
}}

function showFinalResult(percentage) {{
  const finalResult = document.getElementById('finalResult');
  const finalScore = document.getElementById('finalScore');
  const finalMessage = document.getElementById('finalMessage');

  finalScore.textContent = Math.round(percentage) + '%';

  let message = '';
  if (percentage >= 90) {{
    message = '🏆 Ajoyib! Siz mukammal natija ko\\'rsatdingiz!';
    finalResult.style.background = 'linear-gradient(135deg, #ff6b6b, #feca57)';
  }} else if (percentage >= 75) {{
    message = '🎯 Juda yaxshi! Siz ko\\'p savolga to\\'g\\'ri javob berdingiz!';
    finalResult.style.background = 'linear-gradient(135deg, #48dbfb, #0abde3)';
  }} else if (percentage >= 50) {{
    message = '👍 Yaxshi! Lekin yana ham yaxshiroq qilishingiz mumkin!';
    finalResult.style.background = 'linear-gradient(135deg, #feca57, #ff9ff3)';
  }} else {{
    message = '📚 Yana bir bor urinib ko\\'ring! Bilimlaringizni mustahkamlang!';
    finalResult.style.background = 'linear-gradient(135deg, #fd79a8, #e17055)';
  }}

  finalMessage.textContent = message;
  finalResult.style.display = 'block';
  finalResult.scrollIntoView({{ behavior: 'smooth' }});
}}

function makeQuestionCard(item, idx) {{
  const div = document.createElement('div');
  div.className = 'qcard';

  const title = document.createElement('div');
  title.className = 'qtitle';
  title.textContent = ((idx + 1) + '. ' + item.question);
  div.appendChild(title);

  // Variantlar + shuffle
  const options = [{{ text: item.correct, isCorrect: true }}]
    .concat((item.wrongs || []).map(w => ({{ text: w, isCorrect: false }})));
  for (let i = options.length - 1; i > 0; i--) {{
    const j = Math.floor(Math.random() * (i + 1));
    [options[i], options[j]] = [options[j], options[i]];
  }}

  const box = document.createElement('div');
  box.className = 'options';
  let answered = false;

  options.forEach((opt, optIdx) => {{
    const btn = document.createElement('button');
    btn.className = 'opt';
    btn.type = 'button';
    btn.textContent = String.fromCharCode(65 + optIdx) + ") " + opt.text;

    btn.addEventListener('click', () => {{
      if (answered) return;
      answered = true;
      answeredQuestions++;

      // Barcha tugmalarni o'chirish
      box.querySelectorAll('button.opt').forEach(b => b.disabled = true);

      if (opt.isCorrect) {{
        btn.classList.add('correct');
        msg.innerHTML = '<span class="ok">✅ To\\'g\\'ri!</span>';
        correctAnswers++;
      }} else {{
        btn.classList.add('wrong');
        msg.innerHTML = '<span class="bad">❌ Noto\\'g\\'ri!</span>';
        // To'g'ri javobni ko'rsatish (prefiksni olib tashlab, to'liq tenglik bilan)
        for (const b of box.querySelectorAll('button.opt')) {{
          const label = b.textContent.replace(/^\\w\\)\\s+/, '');
          if (label === String(item.correct).trim()) {{
            b.classList.add('correct');
            break;
          }}
        }}
      }}

      updateScore();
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
  document.getElementById('finalResult').style.display = 'none';

  // Joriy tanlangan savollar soni
  document.getElementById('counter').textContent = DATA.length + ' ta savol';

  if (DATA.length === 0) {{
    root.innerHTML = '<div style="text-align: center; padding: 50px; font-size: 18px; color: #666;">⚠️ Savollar topilmadi. Excel faylingizdagi ustun nomlarini tekshiring.</div>';
    return;
  }}

  DATA.forEach((item, i) => {{
    root.appendChild(makeQuestionCard(item, i));
  }});
}}

function restartTest() {{
  correctAnswers = 0;
  answeredQuestions = 0;
  document.getElementById('finalResult').style.display = 'none';
  resetData();     // Foydalanuvchi kiritgan son bo'yicha qaytadan tanlash
  renderAll();
  updateScore();
  window.scrollTo(0, 0);
}}

// Tugmalar
document.getElementById('reshuffle').addEventListener('click', () => {{
  if (answeredQuestions === 0) {{
    resetData();    // Bazadan qayta tanlash
    renderAll();
    updateScore();
  }} else {{
    if (confirm('Qayta tanlash uchun testni qayta boshlash kerak. Davom etasizmi?')) {{
      restartTest();
    }}
  }}
}});

document.getElementById('restart').addEventListener('click', () => {{
  if (answeredQuestions === 0 || confirm('Testni qayta boshlashni xohlaysizmi? Barcha javoblar o\\'chiriladi.')) {{
    restartTest();
  }}
}});

// Input: Enter bosilganda avtomatik yangilash (yoki tasdiqlab restart)
document.getElementById('questionCount').addEventListener('keydown', (e) => {{
  if (e.key === 'Enter') {{
    if (answeredQuestions === 0) {{
      resetData();
      renderAll();
      updateScore();
    }} else {{
      if (confirm('Kiritilgan son bo\\'yicha qayta tanlash uchun testni qayta boshlash kerak. Davom etasizmi?')) {{
        restartTest();
      }}
    }}
  }}
}});

// Boshlang'ich yuklash
resetData();
renderAll();
updateScore();
</script>
</body>
</html>
"""

Path(OUTPUT_HTML).write_text(html, encoding="utf-8")
print(f"✅ Muvaffaqiyatli yaratildi: {OUTPUT_HTML}")
print(f"📊 Jami (barcha) savollar: {len(items)} — foydalanuvchi kiritgan sonda tasodifiy tanlanadi.")
print("🔁 Qayta tanlash/Qayta boshlash/Enter — har safar bazadan yangi tanlov.")

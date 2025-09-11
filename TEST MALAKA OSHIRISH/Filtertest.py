import pandas as pd
import re

EXCEL_IN = "tests_dedup.xlsx"        # kirish fayli
SHEET_NAME = 0                 # yoki varaq nomi: "Sheet1"
EXCEL_OUT = "tests.xlsx" # chiqish fayli

# Ustun nomlari (moslang): 
COL_Q = "Savol"
COL_A = "togri javob"

def normalize_text(s: str) -> str:
    if pd.isna(s):
        return ""
    # apostroflarni yagona ko'rinishga keltirish
    s = str(s).replace("’", "'").replace("`", "'").replace("ʻ", "'").replace("ʼ", "'")
    # HTML entity va keraksiz bosh/oxir bo'shliqlar
    s = s.strip()
    # ketma-ket bo'shliqlarni bitta bo'shliqqa keltirish
    s = re.sub(r"\s+", " ", s)
    # kichik harfga keltirish (istasa o'chiring)
    s = s.lower()
    return s

df = pd.read_excel(EXCEL_IN, sheet_name=SHEET_NAME)

# Normallashtirilgan yordamchi ustunlar
df["_q_norm"] = df[COL_Q].apply(normalize_text)
df["_a_norm"] = df[COL_A].apply(normalize_text)

old_count = len(df)
# Bir xil (Savol+To'g'ri javob) bo'yicha dublikatlarni o'chirish (birinchi uchragani saqlanadi)
df = df.drop_duplicates(subset=["_q_norm", "_a_norm"], keep="first").copy()
new_count = len(df)

# Yordamchi ustunlarni olib tashlash
df = df.drop(columns=["_q_norm", "_a_norm"])

# Natija
with pd.ExcelWriter(EXCEL_OUT, engine="openpyxl") as writer:
    df.to_excel(writer, index=False, sheet_name="Cleaned")

print(f"Oldin: {old_count} satr, keyin: {new_count} satr. O'chirilgan dublikatlar: {old_count - new_count}.")
# Kvadrat Tenglama Yechuvchi Dastur

C# dasturlash tilida yozilgan kvadrat tenglama yechuvchi dastur.

## Tavsif

Bu dastur **ax² + bx + c = 0** ko'rinishidagi kvadrat tenglamalarni yechadi.

### Imkoniyatlar

✅ Kvadrat tenglamaning barcha koeffitsientlarini (a, b, c) qabul qiladi
✅ Diskriminantni hisoblab beradi
✅ Uch xil holat uchun yechim beradi:
- **D > 0**: 2 ta haqiqiy ildiz
- **D = 0**: 1 ta (karrali) ildiz
- **D < 0**: 2 ta kompleks ildiz

✅ Xatolarni to'g'ri qayta ishlaydi
✅ Chiroyli formatda natija ko'rsatadi

## Ishlatish

### 1. Dasturni kompilyatsiya qilish

**Visual Studio yordamida:**
1. QuadraticEquationSolver.cs faylini oching
2. `F5` tugmasini bosing yoki `Run` tugmasini bosing

**Buyruq qatori orqali (.NET SDK bilan):**
```bash
csc QuadraticEquationSolver.cs
QuadraticEquationSolver.exe
```

**Yoki .NET Core/6/7/8 bilan:**
```bash
dotnet new console -n QuadraticSolver
# QuadraticEquationSolver.cs faylini Program.cs o'rniga joylashtiring
dotnet run
```

### 2. Dasturdan foydalanish

Dastur ishga tushgandan so'ng:

1. `a` koeffitsientini kiriting (0 dan farqli bo'lishi kerak)
2. `b` koeffitsientini kiriting
3. `c` koeffitsientini kiriting
4. Dastur avtomatik ravishda yechimni ko'rsatadi

## Misollar

### Misol 1: Ikkita haqiqiy ildiz (D > 0)
```
a = 1
b = -5
c = 6

Tenglama: x² - 5x + 6 = 0
Diskriminant: D = 1
Javob: x₁ = 3, x₂ = 2
```

### Misol 2: Bitta karrali ildiz (D = 0)
```
a = 1
b = -4
c = 4

Tenglama: x² - 4x + 4 = 0
Diskriminant: D = 0
Javob: x = 2
```

### Misol 3: Kompleks ildizlar (D < 0)
```
a = 1
b = 0
c = 4

Tenglama: x² + 4 = 0
Diskriminant: D = -16
Javob: x₁ = 2i, x₂ = -2i
```

## Texnik ma'lumotlar

- **Dasturlash tili:** C#
- **Framework:** .NET Framework / .NET Core / .NET 5+
- **Fayl:** QuadraticEquationSolver.cs

## Mualliflik huquqi

Yaratilgan sana: 2025-yil

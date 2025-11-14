using System;

namespace QuadraticEquationSolver
{
    /// <summary>
    /// Kvadrat tenglama yechuvchi dastur
    /// ax² + bx + c = 0 ko'rinishidagi tenglamani yechadi
    /// </summary>
    class Program
    {
        static void Main(string[] args)
        {
            Console.WriteLine("╔════════════════════════════════════════╗");
            Console.WriteLine("║   KVADRAT TENGLAMA YECHUVCHI DASTUR   ║");
            Console.WriteLine("║        ax² + bx + c = 0               ║");
            Console.WriteLine("╚════════════════════════════════════════╝");
            Console.WriteLine();

            try
            {
                // a koeffitsientini kiritish
                Console.Write("a koeffitsientini kiriting (a ≠ 0): ");
                double a = Convert.ToDouble(Console.ReadLine());

                if (a == 0)
                {
                    Console.WriteLine("\n❌ Xato: a koeffitsienti 0 ga teng bo'lmasligi kerak!");
                    Console.WriteLine("Bu holda tenglama kvadrat tenglama emas, balki chiziqli tenglama bo'ladi.");
                    return;
                }

                // b koeffitsientini kiritish
                Console.Write("b koeffitsientini kiriting: ");
                double b = Convert.ToDouble(Console.ReadLine());

                // c koeffitsientini kiritish
                Console.Write("c koeffitsientini kiriting: ");
                double c = Convert.ToDouble(Console.ReadLine());

                Console.WriteLine("\n" + new string('═', 50));
                Console.WriteLine($"Tenglama: {FormatCoefficient(a, true)}x² {FormatCoefficient(b, false)}x {FormatCoefficient(c, false)} = 0");
                Console.WriteLine(new string('═', 50));

                // Diskriminantni hisoblash
                double discriminant = b * b - 4 * a * c;
                Console.WriteLine($"\nDiskriminant (D) = b² - 4ac = {b}² - 4·{a}·{c} = {discriminant}");

                // Yechimlarni topish
                if (discriminant > 0)
                {
                    double x1 = (-b + Math.Sqrt(discriminant)) / (2 * a);
                    double x2 = (-b - Math.Sqrt(discriminant)) / (2 * a);

                    Console.WriteLine("\n✓ D > 0: Tenglama 2 ta haqiqiy ildizga ega");
                    Console.WriteLine(new string('─', 50));
                    Console.WriteLine($"x₁ = (-b + √D) / 2a = ({-b} + √{discriminant}) / {2 * a} = {x1:F4}");
                    Console.WriteLine($"x₂ = (-b - √D) / 2a = ({-b} - √{discriminant}) / {2 * a} = {x2:F4}");
                    Console.WriteLine(new string('─', 50));
                    Console.WriteLine($"\n📊 Javob: x₁ = {x1:F4},  x₂ = {x2:F4}");
                }
                else if (discriminant == 0)
                {
                    double x = -b / (2 * a);

                    Console.WriteLine("\n✓ D = 0: Tenglama 1 ta (karrali) ildizga ega");
                    Console.WriteLine(new string('─', 50));
                    Console.WriteLine($"x = -b / 2a = {-b} / {2 * a} = {x:F4}");
                    Console.WriteLine(new string('─', 50));
                    Console.WriteLine($"\n📊 Javob: x = {x:F4}");
                }
                else // discriminant < 0
                {
                    double realPart = -b / (2 * a);
                    double imaginaryPart = Math.Sqrt(-discriminant) / (2 * a);

                    Console.WriteLine("\n✓ D < 0: Tenglama 2 ta kompleks ildizga ega");
                    Console.WriteLine(new string('─', 50));
                    Console.WriteLine($"x₁ = {realPart:F4} + {imaginaryPart:F4}i");
                    Console.WriteLine($"x₂ = {realPart:F4} - {imaginaryPart:F4}i");
                    Console.WriteLine(new string('─', 50));
                    Console.WriteLine($"\n📊 Javob: x₁ = {realPart:F4} + {imaginaryPart:F4}i,  x₂ = {realPart:F4} - {imaginaryPart:F4}i");
                }

                Console.WriteLine("\n" + new string('═', 50));
            }
            catch (FormatException)
            {
                Console.WriteLine("\n❌ Xato: Iltimos, to'g'ri son formatida kiriting!");
            }
            catch (Exception ex)
            {
                Console.WriteLine($"\n❌ Xato yuz berdi: {ex.Message}");
            }

            Console.WriteLine("\nDasturdan chiqish uchun istalgan tugmani bosing...");
            Console.ReadKey();
        }

        /// <summary>
        /// Koeffitsientni formatlash (+ yoki - belgisi bilan)
        /// </summary>
        static string FormatCoefficient(double coef, bool isFirst)
        {
            if (isFirst)
            {
                return coef.ToString();
            }
            else
            {
                if (coef >= 0)
                    return $"+ {coef}";
                else
                    return $"- {Math.Abs(coef)}";
            }
        }
    }
}

import unittest

from bazhlang.interpreter import Interpreter, BazhError, Parser


class InterpreterTests(unittest.TestCase):
    def run_bazh(self, source):
        output = []
        Interpreter(output=output.append, input_fn=lambda prompt: "tester").run(source)
        return output

    def test_arithmetic_and_variables(self):
        self.assertEqual(self.run_bazh("let x = 2 + 3 * 4\nprint(x)"), ["14"])

    def test_functions_and_recursion(self):
        result = self.run_bazh("""
fn factorial(n) {
    if n <= 1 { return 1 }
    return n * factorial(n - 1)
}
print(factorial(5))
""")
        self.assertEqual(result, ["120"])

    def test_pointer_read_and_write(self):
        result = self.run_bazh("""
var value = 4
let p = &value
*p = 25
print(value)
""")
        self.assertEqual(result, ["25"])

    def test_arrays_and_loops(self):
        result = self.run_bazh("""
let values = [1, 2, 3]
var total = 0
for value in values { total += value }
print(total)
""")
        self.assertEqual(result, ["6"])

    def test_struct_fields(self):
        result = self.run_bazh("""
struct Point { x: int, y: int }
let p = Point(3, 5)
p.x = 9
print(p.x + p.y)
""")
        self.assertEqual(result, ["14"])

    def test_const_cannot_be_reassigned(self):
        with self.assertRaises(BazhError):
            self.run_bazh("const x = 1\nx = 2")

    def test_syntax_check(self):
        Parser("fn hello(name) { print(name) }").parse()


if __name__ == "__main__":
    unittest.main()

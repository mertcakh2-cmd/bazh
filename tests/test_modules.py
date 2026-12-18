import unittest
from bazhlang.modules import transform_imports
class ModuleSyntaxTests(unittest.TestCase):
    def test_import_line(self):
        self.assertEqual(transform_imports("import helpers\nprint(1)"),'__bazh_import__("helpers")\nprint(1)')
    def test_indented_import(self):
        self.assertEqual(transform_imports("    import tools # helper"),'    __bazh_import__("tools")')
    def test_string_is_unchanged(self):
        s='let text = "import helpers"'
        self.assertEqual(transform_imports(s),s)
if __name__=="__main__": unittest.main()

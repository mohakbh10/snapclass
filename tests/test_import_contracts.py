import importlib
import sys
import types
import unittest
from unittest.mock import patch


class TeacherImportContractTests(unittest.TestCase):
    module_names = (
        'src.database.config',
        'src.database.db',
        'src.screens.teacher_screen',
    )

    def setUp(self):
        self.missing = object()
        self.previous = {
            name: sys.modules.get(name, self.missing)
            for name in self.module_names
        }
        config_stub = types.ModuleType('src.database.config')
        config_stub.supabase = object()
        sys.modules.pop('src.database.db', None)
        sys.modules.pop('src.screens.teacher_screen', None)
        with patch.dict(sys.modules, {'src.database.config': config_stub}):
            self.screen = importlib.import_module('src.screens.teacher_screen')
            self.database = importlib.import_module('src.database.db')

    def tearDown(self):
        for name in self.module_names:
            sys.modules.pop(name, None)
            if self.previous[name] is not self.missing:
                sys.modules[name] = self.previous[name]

    def test_teacher_screen_imports_attendance_api_without_supabase_credentials(self):
        self.assertTrue(callable(self.database.get_attendance_for_teacher))
        self.assertTrue(callable(self.database.create_teacher))
        self.assertIs(
            self.screen.get_attendance_for_teacher,
            self.database.get_attendance_for_teacher,
        )
        self.assertIs(self.screen.create_teacher, self.database.create_teacher)

    def test_registration_rejects_password_over_bcrypt_byte_limit(self):
        with patch.object(self.screen, 'check_teacher_exists') as check_exists:
            success, message = self.screen.register_teacher(
                'newteacher', 'Teacher Name', 'x' * 73, 'x' * 73
            )

        self.assertFalse(success)
        self.assertIn('72 UTF-8 bytes', message)
        check_exists.assert_not_called()

    def test_registration_trims_username_and_name_before_insert(self):
        with (
            patch.object(self.screen, 'check_teacher_exists', return_value=False),
            patch.object(self.screen, 'create_teacher') as create,
        ):
            success, message = self.screen.register_teacher(
                '  newteacher  ', '  Teacher Name  ', 'short-pass', 'short-pass'
            )

        self.assertTrue(success, message)
        create.assert_called_once_with('newteacher', 'short-pass', 'Teacher Name')

    def test_registration_converts_backend_exception_to_safe_message(self):
        with (
            patch.object(self.screen, 'check_teacher_exists', return_value=False),
            patch.object(self.screen, 'create_teacher', side_effect=RuntimeError),
        ):
            success, message = self.screen.register_teacher(
                'newteacher', 'Teacher Name', 'short-pass', 'short-pass'
            )

        self.assertFalse(success)
        self.assertIn('Registration could not be completed', message)


if __name__ == '__main__':
    unittest.main()

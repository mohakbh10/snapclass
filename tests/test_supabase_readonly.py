import unittest


try:
    from src.database.config import supabase
except Exception:
    supabase = None


@unittest.skipUnless(supabase is not None, "Supabase secrets are not configured")
class SupabaseReadOnlyContractTests(unittest.TestCase):
    def test_application_table_and_relationship_queries_are_available(self):
        # limit(0) asks PostgREST to validate each selection without returning rows.
        queries = (
            ("teachers", "teacher_id,username,password,name"),
            ("students", "student_id,name,face_embedding,voice_embedding"),
            ("subjects", "subject_id,subject_code,name,section,teacher_id"),
            ("subject_students", "student_id,subject_id,students(*),subjects(*)"),
            (
                "attendance_logs",
                "student_id,subject_id,timestamp,is_present,subjects!inner(*)",
            ),
        )
        for table, selection in queries:
            with self.subTest(table=table):
                supabase.table(table).select(selection).limit(0).execute()


if __name__ == "__main__":
    unittest.main()

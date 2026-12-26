import unittest
from review_tool import collect

class ReviewOrder(unittest.TestCase):
    def test_answer_is_durable_before_reveal(self):
        saved, shown = [], []
        def display(message):
            if "MODEL" in message:
                self.assertEqual(saved[-1]["possible_answers"], "Možno.")
            shown.append(message)
        responses = iter(["Možno."]+["inconclusive"]*9+["žiadne"])
        collect({"statement":"S","question":"Q","answer":"tajné"}, lambda _:next(responses),
                display, lambda row:saved.append(row.copy()))
        self.assertTrue(any("MODEL" in message for message in shown))
        self.assertEqual(len(saved[-1]["gates"]),9)

if __name__ == "__main__":
    unittest.main()

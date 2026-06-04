import unittest

from ltwyl.tutor import TutorSettings, answer_tutor_request, build_tutor_prompt, parse_tutor_request


class TutorTests(unittest.TestCase):
    def test_prompt_provider_returns_card_context_without_network(self):
        settings = TutorSettings(local_endpoint="http://localhost:11434/v1/chat/completions", local_model="test-model")
        payload = answer_tutor_request(
            {
                "provider": "prompt",
                "language": "python",
                "group": "functions",
                "concept": "return_statement",
                "title": "Return Statement",
                "tutorial": "return exits the function and sends a value back.",
                "example": "def square(x):\n    return x * x",
                "question": "",
            },
            settings,
        )

        self.assertFalse(payload["configured"])
        self.assertIn("Return Statement", payload["prompt"])
        self.assertIn("end with a short conceptual question", payload["prompt"])

    def test_specific_question_is_included_in_tutor_messages(self):
        request = parse_tutor_request(
            {
                "language": "cpp",
                "group": "types",
                "concept": "const_references",
                "title": "Const References",
                "tutorial": "A const reference can read without copying.",
                "example": "int sum(const std::vector<int>& values);",
                "question": "When should I use this instead of pass by value?",
            },
            TutorSettings(local_endpoint="http://localhost:11434/v1/chat/completions", local_model="test-model"),
        )
        messages = build_tutor_prompt(request)

        self.assertIn("cpp.types.const_references", messages[1]["content"])
        self.assertIn("When should I use this", messages[2]["content"])

    def test_history_is_preserved_before_new_question(self):
        request = parse_tutor_request(
            {
                "language": "python",
                "group": "control_flow",
                "concept": "if_statement",
                "title": "If Statement",
                "tutorial": "if runs a block when a condition is truthy.",
                "example": "if ready:\n    run()",
                "history": [{"role": "assistant", "content": "What do you want to learn?"}],
                "question": "Show me a common mistake.",
            },
            TutorSettings(local_endpoint="http://localhost:11434/v1/chat/completions", local_model="test-model"),
        )
        messages = build_tutor_prompt(request)

        self.assertEqual(messages[2]["role"], "assistant")
        self.assertIn("What do you want", messages[2]["content"])
        self.assertEqual(messages[3]["role"], "user")

    def test_prompt_override_becomes_exact_first_model_message(self):
        request = parse_tutor_request(
            {
                "language": "python",
                "group": "comprehensions",
                "concept": "dict_comprehension",
                "title": "Dict Comprehension",
                "tutorial": "A dict comprehension builds key-value pairs.",
                "example": "lengths = {word: len(word) for word in words}",
                "prompt_override": "Explain this with two tiny examples.",
            },
            TutorSettings(local_endpoint="http://localhost:11434/v1/chat/completions", local_model="test-model"),
        )
        messages = build_tutor_prompt(request)

        self.assertEqual(messages, [{"role": "user", "content": "Explain this with two tiny examples."}])

    def test_practice_problem_prompt_override_adds_no_solution_guardrail(self):
        request = parse_tutor_request(
            {
                "language": "python",
                "group": "practice_problem",
                "concept": "mbpp.python.2",
                "title": "MBPP 2",
                "prompt_override": "Help me solve this problem.",
            },
            TutorSettings(local_endpoint="http://localhost:11434/v1/chat/completions", local_model="test-model"),
        )
        messages = build_tutor_prompt(request)

        self.assertEqual(messages[0]["role"], "system")
        self.assertIn("Do not provide the exact final solution", messages[0]["content"])
        self.assertEqual(messages[1]["content"], "Help me solve this problem.")


if __name__ == "__main__":
    unittest.main()

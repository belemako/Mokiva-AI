from mokiva.prompts import SYSTEM_MESSAGE, build_system_message


def test_empty_description_uses_general_prompt():
    assert build_system_message("") == SYSTEM_MESSAGE
    assert build_system_message(None) == SYSTEM_MESSAGE
    assert build_system_message("   \n ") == SYSTEM_MESSAGE


def test_description_is_included_in_prompt():
    description = "Senior ML Engineer. Python, PyTorch, Kubernetes."
    prompt = build_system_message(f"  {description}  ")
    assert prompt != SYSTEM_MESSAGE
    assert description in prompt
    assert "one interview question at a time" in prompt

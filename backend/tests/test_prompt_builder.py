import pytest
from backend_api.prompt_builder import build_prompt

def test_build_prompt_logic():
    prompt = build_prompt("T-shirt", "V-neck", "Women", "M")
    assert "Garment type: T-shirt" in prompt
    assert "Garment sub-type: V-neck" in prompt
    assert "Gender: Women" in prompt
    assert "Size: M" in prompt

    prompt_min = build_prompt("Pants")
    assert "Garment type: Pants" in prompt_min
    assert "Gender:" not in prompt_min
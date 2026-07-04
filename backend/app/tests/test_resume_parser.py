from app.services.resume_parser import parse_resume_text


def test_parse_resume_text_extracts_core_fields():
    parsed = parse_resume_text("Jane Doe\njane@example.com\nPython FastAPI Docker engineer with 5 years experience\nhttps://github.com/jane")
    assert parsed["email"] == "jane@example.com"
    assert "python" in parsed["skills"]
    assert parsed["total_experience"] == 5

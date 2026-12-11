from reviewer import review

def diff(*lines):
    return "+++ b/A.swift\n@@ -0,0 +1,9 @@\n" + "\n".join("+" + l for l in lines)

def rules(*lines):
    return [f["rule"] for f in review(diff(*lines))]

def test_flags_risks():
    assert rules("let a = x!", "let b = try! f()", "let c = y as! Int") == ["force-unwrap", "force-try", "force-cast"]

def test_ignores_safe_code():
    assert rules('log("Hi!")', "if a != b {}", "if !ok {}", "// x!", "@IBOutlet var l: UILabel!") == []

def test_line_numbers():
    assert review(diff("let ok = 1", "let a = x!"))[0]["line"] == 2

def test_new_rules():
    assert rules('let apiKey = "abcd1234efgh"', 'let u = "http://example.com"') == ["hardcoded-secret", "insecure-url"]
    assert rules("var name: String!") == ["implicit-optional"]
    assert rules("do { try f() } catch {}") == ["empty-catch"]

def test_url_in_string_does_not_hide_code():
    assert rules('let u = URL(string: "https://a.com")!') == ["force-unwrap"]

def test_rejects_other_hosts():
    import pytest
    from reviewer import fetch_diff
    with pytest.raises(ValueError):
        fetch_diff("https://evil.example/o/r/pull/1")

def test_quieter_in_test_files():
    assert review("+++ b/Tests/ATests.swift\n@@ -0,0 +1 @@\n+let a = x!") == []

def test_concurrency_solid_and_format():
    assert rules("final class A: @unchecked Sendable {") == ["unchecked-sendable"]
    assert rules("static var count = 0") == ["global-mutable-state"]
    assert rules("static var name: String { \"a\" }") == []
    assert rules("Task.detached { }") == ["detached-task"]
    assert rules("let api = APIClient.shared") == ["singleton"]
    assert rules("let a = 1;") == ["semicolon"]

def test_ai_drops_invented_lines(monkeypatch):
    import reviewer
    monkeypatch.setenv("LLM_BASE_URL", "http://localhost")
    monkeypatch.setenv("LLM_MODEL", "fake")
    reply = ('{"findings": [{"file": "A.swift", "line": 1, "principle": "SRP", "message": "m"},'
             '{"file": "A.swift", "line": 99, "principle": "SRP", "message": "m"}]}')
    monkeypatch.setattr(reviewer, "ask_model", lambda *a: reply)
    assert [f["line"] for f in reviewer.ai_review(diff("class A {}"))] == [1]

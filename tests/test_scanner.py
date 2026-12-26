import pytest

from readmesmith.scanner import scan


def test_detects_python_project(python_project):
    info = scan(python_project)
    assert info.name == "demo-app"
    assert info.main_language == "Python"
    assert "requirements.txt" in info.dependency_files
    assert info.dependencies == ["requests", "flask"]
    assert "main.py" in info.entry_points
    assert info.has_tests
    assert info.license_file == "LICENSE"


def test_ignores_node_modules(python_project):
    info = scan(python_project)
    assert "JavaScript" not in info.languages
    assert "node_modules" not in info.tree


def test_detects_node_project(node_project):
    info = scan(node_project)
    assert info.main_language == "JavaScript"
    assert info.dependencies == ["express"]
    assert info.entry_points == ["index.js"]
    assert not info.has_tests


def test_tree_lists_files(python_project):
    tree = scan(python_project).tree
    assert tree.startswith("demo-app/")
    assert "main.py" in tree
    assert "tests/" in tree


def test_missing_folder_raises(tmp_path):
    with pytest.raises(NotADirectoryError):
        scan(tmp_path / "does-not-exist")


def test_to_dict_includes_main_language(python_project):
    assert scan(python_project).to_dict()["main_language"] == "Python"


def test_cargo_dependencies(tmp_path):
    (tmp_path / "Cargo.toml").write_text(
        '[dependencies]\nserde = "1"\nlocal = { path = "../local" }\n'
        '[dev-dependencies]\nrstest = "1"'
    )
    assert scan(tmp_path).dependencies == ["serde", "local"]


def test_go_dependencies(tmp_path):
    (tmp_path / "go.mod").write_text(
        "module example.org/app\nrequire example.org/a v1.0.0\nrequire (\n"
        " example.org/b v1.2.0 // indirect\n example.org/a v1.0.0\n)\n"
        "exclude (\n example.org/c v1.0.0\n)\n"
    )
    assert scan(tmp_path).dependencies == ["example.org/a", "example.org/b"]


def test_bad_manifests(tmp_path):
    for invalid in (b"[dependencies", b"\xff"):
        (tmp_path / "Cargo.toml").write_bytes(invalid)
        (tmp_path / "go.mod").write_bytes(b"require\nrequire bad\xff v1.0.0\n")
        assert scan(tmp_path).dependencies == []

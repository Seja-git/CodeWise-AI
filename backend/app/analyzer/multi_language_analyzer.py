
import ast
from html import parser
from pathlib import Path
from tree_sitter_language_pack import Pack
from threading import local

_thread_state = local()


def get_thread_parser_pack():
    """
    Create one Tree-sitter Pack per worker thread.
    Never share a native Pack instance between threads.
    """

    if not hasattr(_thread_state, "parser_pack"):
        _thread_state.parser_pack = Pack.new()

    return _thread_state.parser_pack
from app.analyzer.file_scanner import detect_language
from app.analyzer.python_analyzer import analyze_python_file


PARSER_LANGUAGES = {
    "javascript": "javascript",
    "typescript": "typescript",
    "java": "java",
    "c": "c",
    "cpp": "cpp",
}


def count_lines(source: str) -> dict:
    lines = source.splitlines()

    return {
        "total_lines": len(lines),
        "blank_lines": sum(
            1 for line in lines if not line.strip()
        ),
    }


def walk_tree(node):
    yield node

    for child in node.children:
        yield from walk_tree(child)


def analyze_other_language(
    file_path: Path,
    project_root: Path,
    language: str
) -> dict:

    relative_path = file_path.relative_to(
        project_root
    ).as_posix()

    try:
        source = file_path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        parser_pack = get_thread_parser_pack()

        parser = parser_pack.parser(
            PARSER_LANGUAGES[language]
        )

        tree = parser.parse(
            source.encode("utf-8")
       )

        if tree is None:
            raise ValueError(
                f"Could not parse {relative_path}"
         )

        root = tree.root_node
        nodes = list(walk_tree(root))

        functions = []
        classes = []
        imports = []

        function_types = {
            "function_definition",
            "function_declaration",
            "method_definition",
            "method_declaration",
            "arrow_function",
            "function_expression",
        }

        class_types = {
            "class_definition",
            "class_declaration",
        }

        import_types = {
            "import_statement",
            "import_declaration",
            "import_from_statement",
            "preproc_include",
        }

        branch_types = {
            "if_statement",
            "for_statement",
            "for_in_statement",
            "while_statement",
            "do_statement",
            "catch_clause",
            "conditional_expression",
        }

        for node in nodes:

            if node.type in function_types:
                functions.append({
                    "name": node.type,
                    "line_start": node.start_point.row + 1,
                    "line_end": node.end_point.row + 1,
                    "arguments": [],
                    "is_async": False,
                })

            elif node.type in class_types:
                classes.append({
                    "name": node.type,
                    "line_start": node.start_point.row + 1,
                    "line_end": node.end_point.row + 1,
                    "methods": [],
                })

            elif node.type in import_types:
                imports.append({
                    "module": node.text.decode(
                        "utf-8",
                        errors="replace"
                    ),
                    "type": "import",
                    "line": node.start_point.row + 1,
                })

        line_info = count_lines(source)

        lines = source.splitlines()

        comment_lines = sum(
            1 for node in nodes
            if node.type in {
                "comment",
                "line_comment",
                "block_comment",
            }
        )

        code_lines = sum(
            1 for line in lines
            if line.strip()
        )

        complexity = 1 + sum(
            1 for node in nodes
            if node.type in branch_types
        )

        syntax_errors = root.has_error

        return {
            "file": relative_path,
            "language": language,
            "status": (
                "syntax_error" if syntax_errors else "success"
            ),
            "total_lines": line_info["total_lines"],
            "code_lines": code_lines,
            "comment_lines": comment_lines,
            "blank_lines": line_info["blank_lines"],
            "function_count": len(functions),
            "class_count": len(classes),
            "complexity": complexity,
            "functions": functions,
            "classes": classes,
            "imports": imports,
        }

    except Exception as error:
        return {
            "file": relative_path,
            "language": language,
            "status": "error",
            "error": str(error),
        }


def analyze_source_file(
    file_path: Path,
    project_root: Path
) -> dict:

    language = detect_language(file_path)

    if language == "python":
        result = analyze_python_file(
            file_path,
            project_root
        )
        result["language"] = "python"
        return result

    if language in PARSER_LANGUAGES:
        return analyze_other_language(
            file_path,
            project_root,
            language
        )

    return {
        "file": file_path.relative_to(
            project_root
        ).as_posix(),
        "language": language,
        "status": "unsupported",
    }

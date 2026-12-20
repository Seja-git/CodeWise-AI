
import ast
from pathlib import Path


class PythonCodeAnalyzer(ast.NodeVisitor):

    def __init__(self):
        self.functions = []
        self.classes = []
        self.imports = []
        self.complexity = 1

    def visit_FunctionDef(self, node):
        self.functions.append({
            "name": node.name,
            "line_start": node.lineno,
            "line_end": getattr(node, "end_lineno", node.lineno),
            "arguments": [
                arg.arg for arg in node.args.args
            ],
            "is_async": False,
        })

        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        self.functions.append({
            "name": node.name,
            "line_start": node.lineno,
            "line_end": getattr(node, "end_lineno", node.lineno),
            "arguments": [
                arg.arg for arg in node.args.args
            ],
            "is_async": True,
        })

        self.generic_visit(node)

    def visit_ClassDef(self, node):
        self.classes.append({
            "name": node.name,
            "line_start": node.lineno,
            "line_end": getattr(node, "end_lineno", node.lineno),
            "methods": [
                item.name
                for item in node.body
                if isinstance(
                    item,
                    (ast.FunctionDef, ast.AsyncFunctionDef)
                )
            ],
        })

        self.generic_visit(node)

    def visit_Import(self, node):
        for alias in node.names:
            self.imports.append({
                "module": alias.name,
                "type": "import",
                "alias": alias.asname,
                "line": node.lineno,
            })

    def visit_ImportFrom(self, node):
        self.imports.append({
            "module": node.module or "",
            "type": "from_import",
            "names": [alias.name for alias in node.names],
            "level": node.level,
            "line": node.lineno,
        })

    def visit_If(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_For(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_AsyncFor(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_While(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_IfExp(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_Try(self, node):
        self.complexity += len(node.handlers)
        self.generic_visit(node)

    def visit_BoolOp(self, node):
        self.complexity += max(0, len(node.values) - 1)
        self.generic_visit(node)

    def visit_Match(self, node):
        self.complexity += len(node.cases)
        self.generic_visit(node)


def analyze_python_file(file_path: Path, project_root: Path) -> dict:
    """
    Parse one Python file and extract its structure.
    """

    relative_path = file_path.relative_to(project_root).as_posix()

    try:
        source = file_path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        tree = ast.parse(source, filename=relative_path)

        analyzer = PythonCodeAnalyzer()
        analyzer.visit(tree)

        lines = source.splitlines()

        code_lines = [
            line for line in lines
            if line.strip() and not line.lstrip().startswith("#")
        ]

        comment_lines = [
            line for line in lines
            if line.lstrip().startswith("#")
        ]

        return {
            "file": relative_path,
            "status": "success",
            "total_lines": len(lines),
            "code_lines": len(code_lines),
            "comment_lines": len(comment_lines),
            "blank_lines": sum(
                1 for line in lines if not line.strip()
            ),
            "function_count": len(analyzer.functions),
            "class_count": len(analyzer.classes),
            "complexity": analyzer.complexity,
            "functions": analyzer.functions,
            "classes": analyzer.classes,
            "imports": analyzer.imports,
        }

    except SyntaxError as error:
        return {
            "file": relative_path,
            "status": "syntax_error",
            "error": str(error),
            "line": error.lineno,
        }

    except Exception as error:
        return {
            "file": relative_path,
            "status": "error",
            "error": str(error),
        }

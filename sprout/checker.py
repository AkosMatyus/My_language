from sprout import ast_nodes as ast
from sprout.errors import SproutError


class Checker:
    """
    Semantic check before compiling: every variable must get a value
    (somewhere earlier in the program) before it is used.
    """

    def __init__(self):
        self.defined = set()       # names that already got a value

    def check(self, node):
        if isinstance(node, list):
            for item in node:
                self.check(item)

        elif isinstance(node, ast.Assign):
            self.check(node.value)            # x <- x + 1 needs x before
            self.defined.add(node.name)

        elif isinstance(node, ast.Var):
            if node.name not in self.defined:
                raise SproutError('Semantic error',
                                  f"unknown variable '{node.name}' (it has no value yet)",
                                  node.line, node.column)

        elif isinstance(node, ast.Node):
            # Any other node: check its children in order
            for value in vars(node).values():
                if isinstance(value, (ast.Node, list)):
                    self.check(value)


def check(program):
    Checker().check(program)
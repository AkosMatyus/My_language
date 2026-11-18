import sys
from pathlib import Path

from lark import Transformer, v_args

from sprout import ast_nodes as ast
from sprout.parser import parse


def _pos(meta):
    """
    Line and column of a parse tree node (0 if Lark has no position for it).
    """
    return {'line': getattr(meta, 'line', 0), 'column': getattr(meta, 'column', 0)}


@v_args(meta=True, inline=True)
class AstBuilder(Transformer):
    """
    Turns the Lark parse tree into our own AST.
    Every method has the name of a rule (or alias) in grammar.lark.
    Lark calls them from the bottom of the tree upwards, so the children
    are already converted when a method is called.
    """

    # ----- Program -----

    def start(self, meta, header, *statements):
        return ast.Program(header, list(statements), **_pos(meta))

    def header(self, meta, text):
        return str(text)[1:-1]            # drop the quotes

    # ----- Simple statements -----

    def assignment(self, meta, name, value):
        return ast.Assign(str(name), value, **_pos(meta))

    def step(self, meta, count):
        return ast.Step(count, **_pos(meta))

    def turn(self, meta, direction):
        return ast.Turn(direction, **_pos(meta))

    def direction(self, meta, word):
        return str(word)

    def plant(self, meta):
        return ast.Plant(**_pos(meta))

    def harvest(self, meta):
        return ast.Harvest(**_pos(meta))

    def say(self, meta, value):
        return ast.Say(value, **_pos(meta))

    # ----- Compound statements -----

    def repeat_loop(self, meta, count, body):
        return ast.Repeat(count, body, **_pos(meta))

    def until_loop(self, meta, condition, body):
        return ast.Until(condition, body, **_pos(meta))

    def if_stmt(self, meta, condition, then_body, else_body):
        return ast.If(condition, then_body, else_body, **_pos(meta))

    def block(self, meta, body):
        return body

    def body(self, meta, *statements):
        return list(statements)

    # ----- Binary operators -----

    def _binop(op):
        def method(self, meta, left, right):
            return ast.BinOp(op, left, right, **_pos(meta))
        return method

    or_op = _binop('or')
    and_op = _binop('and')
    eq = _binop('=')
    ne = _binop('!=')
    lt = _binop('<')
    gt = _binop('>')
    le = _binop('<=')
    ge = _binop('>=')
    add = _binop('+')
    sub = _binop('-')
    mul = _binop('*')
    div = _binop('/')
    mod = _binop('%')

    # ----- Unary operators -----

    def not_op(self, meta, operand):
        return ast.UnaryOp('not', operand, **_pos(meta))

    def neg(self, meta, operand):
        return ast.UnaryOp('-', operand, **_pos(meta))

    # ----- Values -----

    def number(self, meta, token):
        return ast.Number(int(token), **_pos(meta))

    def yes(self, meta):
        return ast.Bool(True, **_pos(meta))

    def no(self, meta):
        return ast.Bool(False, **_pos(meta))

    def var(self, meta, name):
        return ast.Var(str(name), **_pos(meta))

    # ----- Sensors -----

    def wall(self, meta, token):
        return ast.Sensor('wall', **_pos(meta))

    def carrot(self, meta, token):
        return ast.Sensor('carrot', **_pos(meta))

    def edge(self, meta, token):
        return ast.Sensor('edge', **_pos(meta))

    def basket(self, meta):
        return ast.Sensor('basket', **_pos(meta))

    def energy(self, meta):
        return ast.Sensor('energy', **_pos(meta))


def build_ast(source):
    """
    Source code -> parse tree -> AST.
    """
    tree = parse(source)
    return AstBuilder().transform(tree)


if __name__ == "__main__":
    # Usage: python -m sprout.ast_builder examples/first_harvest.sprout
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    program = build_ast(text)
    print(ast.dump(program))
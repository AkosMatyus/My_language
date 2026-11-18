from dataclasses import dataclass, field, fields
from typing import Optional


# ===== Base class =====

@dataclass
class Node:
    # Position in the source code (for error messages). Keyword-only, so the
    # subclasses can list their own fields first.
    line: int = field(default=0, kw_only=True, repr=False, compare=False)
    column: int = field(default=0, kw_only=True, repr=False, compare=False)


# ===== Program =====

@dataclass
class Program(Node):
    name: Optional[str]       # from the optional  garden "..."  header
    body: list                # list of statements


# ===== Statements =====

@dataclass
class Assign(Node):           # name <- value
    name: str
    value: Node


@dataclass
class Step(Node):             # step  /  step count
    count: Optional[Node]     # None means 1 step


@dataclass
class Turn(Node):             # turn left / right / around
    direction: str


@dataclass
class Plant(Node):            # plant
    pass


@dataclass
class Harvest(Node):          # harvest
    pass


@dataclass
class Say(Node):              # say value
    value: Node


@dataclass
class Repeat(Node):           # repeat count times do ... end
    count: Node
    body: list


@dataclass
class Until(Node):            # until condition do ... end
    condition: Node
    body: list


@dataclass
class If(Node):               # if condition then ... otherwise ... end
    condition: Node
    then_body: list
    else_body: Optional[list]  # None if there is no otherwise part


# ===== Expressions =====

@dataclass
class Number(Node):           # 42
    value: int


@dataclass
class Bool(Node):             # yes / no
    value: bool


@dataclass
class Var(Node):              # seeds
    name: str


@dataclass
class Sensor(Node):           # wall? carrot? edge? basket energy
    name: str


@dataclass
class BinOp(Node):            # left op right, e.g. seeds - 1
    op: str
    left: Node
    right: Node


@dataclass
class UnaryOp(Node):          # op operand, e.g. not wall?  /  -x
    op: str
    operand: Node


# ===== Printing the tree =====

def _is_child(value):
    return isinstance(value, Node) or (isinstance(value, list) and len(value) > 0)


def _label(node):
    """
    Node name with its simple fields, e.g.  Assign(name='seeds')  or  Number(5)
    """
    simple = [(f.name, getattr(node, f.name)) for f in fields(node)
              if f.name not in ('line', 'column') and not _is_child(getattr(node, f.name))]
    if len(simple) == 1 and simple[0][1] is not None:
        return f"{type(node).__name__}({simple[0][1]!r})"
    inside = ', '.join(f"{name}={value!r}" for name, value in simple)
    return f"{type(node).__name__}({inside})"


def dump(node, indent=0):
    """
    Return the AST as an indented text tree (for showing it in the presentation).
    """
    pad = '  ' * indent
    lines = [pad + _label(node)]
    for f in fields(node):
        value = getattr(node, f.name)
        if not _is_child(value):
            continue
        if isinstance(value, list):
            lines.append(pad + '  ' + f.name + ':')
            for item in value:
                lines.append(dump(item, indent + 2))
        else:
            lines.append(pad + '  ' + f.name + ':')
            lines.append(dump(value, indent + 2))
    return '\n'.join(lines)
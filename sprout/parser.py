import sys
from pathlib import Path

from lark import Lark

# The grammar is in a separate file next to this one
GRAMMAR_FILE = Path(__file__).parent / "grammar.lark"

# Build the parser once: LALR method, keep line/column positions in the tree
_parser = Lark(
    GRAMMAR_FILE.read_text(encoding="utf-8"),
    parser="lalr",
    lexer="basic",
    propagate_positions=True,
)


def parse(source):
    """
    Parse Sprout source code and return the parse tree.
    """
    # Every statement must end with a newline, so make sure the last one does too
    if not source.endswith("\n"):
        source += "\n"
    return _parser.parse(source)


def tokenize(source):
    """
    Only the lexer: return the list of tokens (for showing them in the GUI).
    """
    if not source.endswith("\n"):
        source += "\n"
    return list(_parser.lex(source))


if __name__ == "__main__":
    # Usage: python -m sprout.parser examples/square.sprout
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    tree = parse(text)
    print(tree.pretty())
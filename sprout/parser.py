import sys
from pathlib import Path

from lark import Lark
from lark.exceptions import UnexpectedCharacters, UnexpectedToken

from sprout.errors import SproutError

# The grammar is in a separate file next to this one
GRAMMAR_FILE = Path(__file__).parent / "grammar.lark"

# Build the parser once: LALR method, keep line/column positions in the tree
_parser = Lark(
    GRAMMAR_FILE.read_text(encoding="utf-8"),
    parser="lalr",
    lexer="basic",
    propagate_positions=True,
)

# ===== Readable names for the tokens in error messages =====

TOKEN_NAMES = {
    'NAME': 'a name',
    'NUMBER': 'a number',
    'STRING': 'a text in quotes',
    '_NL': 'end of line',
    '$END': 'end of program',
}

# Tokens that can start a value / a statement. If the parser expects many of
# them, we just say "a value" or "a statement" instead of listing all.
VALUE_START = {'NUMBER', 'NAME', 'YES', 'NO', 'WALL', 'CARROT', 'EDGE',
               'BASKET', 'ENERGY', 'LPAR', 'MINUS', 'NOT'}
STATEMENT_START = {'STEP', 'TURN', 'PLANT', 'HARVEST', 'SAY', 'REPEAT',
                   'UNTIL', 'IF', 'NAME'}


def token_name(terminal):
    """
    'TIMES' -> "'times'",  '_NL' -> 'end of line', ...
    """
    if terminal in TOKEN_NAMES:
        return TOKEN_NAMES[terminal]
    pattern = _parser.get_terminal(terminal).pattern
    if pattern.type == 'str':
        return repr(pattern.value)
    return terminal


def expected_text(expected):
    """
    Turn the set of expected tokens into a short sentence.
    """
    expected = set(expected)
    parts = []
    if len(expected & STATEMENT_START) >= 5:
        parts.append('a statement')
        expected -= STATEMENT_START
    if len(expected & VALUE_START) >= 5:
        parts.append('a value')
        expected -= VALUE_START
    parts += sorted(token_name(t) for t in expected)
    return ' or '.join(parts)


def convert_error(error):
    """
    Lark exception -> SproutError with a readable message.
    """
    if isinstance(error, UnexpectedCharacters):
        char = error.char if error.char.strip() else repr(error.char)
        return SproutError('Lexical error', f"unexpected character '{char}'",
                           error.line, error.column)

    if isinstance(error, UnexpectedToken):
        token = error.token
        if token.type in ('_NL', '$END'):
            found = token_name(token.type)
        else:
            found = repr(str(token))
        # 'accepts' is the exact list of tokens that would fit here
        # ('expected' can contain a few extra ones because of how LALR works)
        expected = error.accepts or error.expected
        message = f'expected {expected_text(expected)}, found {found}'
        if set(expected) == {'__ANON_0'}:                # only '<-' would fit
            message += ' (if this should be a command, check its spelling)'
        return SproutError('Syntax error', message, error.line, error.column)

    return SproutError('Syntax error', str(error))


# ===== Public functions =====

def parse(source):
    """
    Parse Sprout source code and return the parse tree.
    """
    # Every statement must end with a newline, so make sure the last one does too
    if not source.endswith("\n"):
        source += "\n"
    try:
        return _parser.parse(source)
    except (UnexpectedCharacters, UnexpectedToken) as error:
        raise convert_error(error) from None


def tokenize(source):
    """
    Only the lexer: return the list of tokens (for showing them in the GUI).
    """
    if not source.endswith("\n"):
        source += "\n"
    try:
        return list(_parser.lex(source))
    except UnexpectedCharacters as error:
        raise convert_error(error) from None


if __name__ == "__main__":
    # Usage: python -m sprout.parser examples/square.sprout
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    try:
        print(parse(text).pretty())
    except SproutError as error:
        print(error)
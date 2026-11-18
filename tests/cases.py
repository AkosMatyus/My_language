# Test cases for Sprout.
# Every case: a name, its kind, the level it runs on, the Sprout source code
# and the expected result (the final state of the world, or the error message).

VALID = 'valid'
LEXICAL = 'lexical error'
SYNTAX = 'syntax error'
SEMANTIC = 'semantic error'
RUNTIME = 'runtime error'

CASES = [
    # ===================== Valid programs =====================
    {
        'name': 'Square walk (repeat, step, turn)',
        'kind': VALID, 'level': 'field',
        'source': '''
repeat 4 times do
    step 3
    turn right
end
''',
        'expected': 'at (0, 0) facing east, energy 38, basket 0, said []',
    },
    {
        'name': 'Optional step count',
        'kind': VALID, 'level': 'empty',
        'source': '''
step
step 3
step 0
''',
        'expected': 'at (4, 0) facing east, energy 46, basket 0, said []',
    },
    {
        'name': 'All three turns',
        'kind': VALID, 'level': 'empty',
        'source': '''
turn right
turn right
turn left
turn around
''',
        'expected': 'at (0, 0) facing north, energy 50, basket 0, said []',
    },
    {
        'name': 'Arithmetic and precedence',
        'kind': VALID, 'level': 'empty',
        'source': '''
x <- 4
say 2 + 3 * 4
say (2 + 3) * 4
say 10 - 3 - 2
say 7 / 2
say 7 % 3
say -x * 2
''',
        'expected': 'at (0, 0) facing east, energy 50, basket 0, said [14, 20, 5, 3, 1, -8]',
    },
    {
        'name': 'Comparison and logic',
        'kind': VALID, 'level': 'empty',
        'source': '''
say 3 > 2
say 2 = 3
say 2 != 3
say not 1 = 2 and 3 >= 3 or no
say not (yes and no)
say 1 <= 1 and 2 < 1
''',
        'expected': 'at (0, 0) facing east, energy 50, basket 0, said [yes, no, yes, yes, yes, no]',
    },
    {
        'name': 'If with and without otherwise',
        'kind': VALID, 'level': 'field',
        'source': '''
if carrot? then
    say 1
end
if carrot? then
    say 2
otherwise
    say 3
end
step 2
if carrot? then
    harvest
end
''',
        'expected': 'at (2, 0) facing east, energy 48, basket 1, said [3]',
    },
    {
        'name': 'Harvest a row (until, sensors, header)',
        'kind': VALID, 'level': 'field',
        'source': '''
garden "Harvest a row"

until wall? do
    if carrot? then
        harvest
    end
    step
end

say basket
''',
        'expected': 'at (7, 0) facing east, energy 43, basket 2, said [2]',
    },
    {
        'name': 'Nested repeat loops',
        'kind': VALID, 'level': 'empty',
        'source': '''
count <- 0
repeat 3 times do
    repeat 4 times do
        count <- count + 1
    end
end
say count
''',
        'expected': 'at (0, 0) facing east, energy 50, basket 0, said [12]',
    },
    {
        'name': 'Three levels of nesting',
        'kind': VALID, 'level': 'field',
        'source': '''
repeat 2 times do
    until wall? do
        if carrot? then
            harvest
        otherwise
            plant
        end
        step
    end
    turn around
end
say basket
''',
        'expected': 'at (0, 0) facing east, energy 36, basket 7, said [7]',
    },
    {
        'name': 'Comments and empty lines',
        'kind': VALID, 'level': 'empty',
        'source': '''
# a comment at the start
garden "Comments"

    # an indented comment
step 2   # a comment after a statement


say energy
# a comment at the end
''',
        'expected': 'at (2, 0) facing east, energy 48, basket 0, said [48]',
    },
    {
        'name': 'Windows line endings, no newline at the end',
        'kind': VALID, 'level': 'empty',
        'source': 'step\r\nturn right\r\nstep 2',
        'expected': 'at (1, 2) facing south, energy 47, basket 0, said []',
    },
    {
        'name': 'Empty blocks',
        'kind': VALID, 'level': 'empty',
        'source': '''
repeat 3 times do
end
if yes then
otherwise
end
''',
        'expected': 'at (0, 0) facing east, energy 50, basket 0, said []',
    },
    {
        'name': 'Empty program',
        'kind': VALID, 'level': 'empty',
        'source': '',
        'expected': 'at (0, 0) facing east, energy 50, basket 0, said []',
    },
    {
        'name': 'Energy and edge sensors',
        'kind': VALID, 'level': 'empty',
        'source': '''
until energy < 46 or wall? do
    step
end
say energy
say edge?
turn right
step 2
say edge?
''',
        'expected': 'at (5, 2) facing south, energy 43, basket 0, said [45, yes, no]',
    },
    {
        'name': 'Plant and harvest',
        'kind': VALID, 'level': 'empty',
        'source': '''
plant
plant
harvest
harvest
step
harvest
say basket
''',
        'expected': 'at (1, 0) facing east, energy 49, basket 1, said [1]',
    },

    # ===================== Lexical errors =====================
    {
        'name': 'Unknown character',
        'kind': LEXICAL, 'level': 'empty',
        'source': 'step 3 $',
        'expected': "Lexical error at line 1, column 8: unexpected character '$'",
    },
    {
        'name': 'Question mark after a name',
        'kind': LEXICAL, 'level': 'empty',
        'source': 'x <- 1\nsay x ?',
        'expected': "Lexical error at line 2, column 7: unexpected character '?'",
    },
    {
        'name': 'Unclosed text in the header',
        'kind': LEXICAL, 'level': 'empty',
        'source': 'garden "Farm\nstep',
        'expected': 'Lexical error at line 1, column 8: unexpected character \'"\'',
    },

    # ===================== Syntax errors =====================
    {
        'name': 'Missing times',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'repeat 3 do\n    step\nend',
        'expected': "Syntax error at line 1, column 10: expected 'times', found 'do'",
    },
    {
        'name': 'Missing end',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'repeat 2 times do\n    step',
        'expected': "Syntax error at line 2, column 9: expected a statement or 'end', found end of program",
    },
    {
        'name': 'Unknown direction',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'turn up',
        'expected': "Syntax error at line 1, column 6: expected 'around' or 'left' or 'right', found 'up'",
    },
    {
        'name': 'Missing then',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'if carrot?\n    harvest\nend',
        'expected': "Syntax error at line 1, column 11: expected 'then', found end of line",
    },
    {
        'name': 'Missing do',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'until wall?\n    step\nend',
        'expected': "Syntax error at line 1, column 12: expected 'do', found end of line",
    },
    {
        'name': 'Unclosed parenthesis',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'say (1 + 2',
        'expected': "Syntax error at line 1, column 11: expected ')', found end of line",
    },
    {
        'name': 'Two operators in a row',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'x <- 1 + * 2',
        'expected': "Syntax error at line 1, column 10: expected a value, found '*'",
    },
    {
        'name': 'Keyword used as a variable',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'step <- 3',
        'expected': "Syntax error at line 1, column 6: expected a value or end of line, found '<-'",
    },
    {
        'name': 'Two statements in one line',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'step turn left',
        'expected': "Syntax error at line 1, column 6: expected a value or end of line, found 'turn'",
    },
    {
        'name': 'Header not at the start',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'step\ngarden "Farm"',
        'expected': "Syntax error at line 2, column 1: expected a statement or end of program, found 'garden'",
    },
    {
        'name': 'Otherwise without if',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'otherwise\n    step\nend',
        'expected': "Syntax error at line 1, column 1: expected a statement or 'garden' or end of line or end of program, found 'otherwise'",
    },
    {
        'name': 'Unknown command',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'jump 3',
        'expected': "Syntax error at line 1, column 6: expected '<-', found '3' (if this should be a command, check its spelling)",
    },
    {
        'name': 'Chained comparison',
        'kind': SYNTAX, 'level': 'empty',
        'source': 'x <- 1\nsay x < 2 < 3',
        'expected': "Syntax error at line 2, column 11: expected '+' or '-' or 'and' or 'or' or end of line, found '<'",
    },

    # ===================== Semantic errors =====================
    {
        'name': 'Variable without a value',
        'kind': SEMANTIC, 'level': 'empty',
        'source': 'say seeds',
        'expected': "Semantic error at line 1, column 5: unknown variable 'seeds' (it has no value yet)",
    },
    {
        'name': 'Misspelled variable',
        'kind': SEMANTIC, 'level': 'empty',
        'source': 'seeds <- 3\nsay sedes',
        'expected': "Semantic error at line 2, column 5: unknown variable 'sedes' (it has no value yet)",
    },
    {
        'name': 'Variable used before it gets a value in a loop',
        'kind': SEMANTIC, 'level': 'empty',
        'source': 'repeat 2 times do\n    say total\n    total <- 1\nend',
        'expected': "Semantic error at line 2, column 9: unknown variable 'total' (it has no value yet)",
    },

    # ===================== Runtime errors =====================
    {
        'name': 'Bumping into a wall',
        'kind': RUNTIME, 'level': 'field',
        'source': 'step 2\nturn right\nstep 2\nturn left\nstep 3',
        'expected': 'Runtime error at line 5: the robot bumped into a wall',
    },
    {
        'name': 'Leaving the garden',
        'kind': RUNTIME, 'level': 'empty',
        'source': 'turn left\nstep',
        'expected': 'Runtime error at line 2: the robot cannot leave the garden',
    },
    {
        'name': 'Running out of energy',
        'kind': RUNTIME, 'level': 'empty',
        'source': 'repeat 30 times do\n    step 7\n    turn around\nend',
        'expected': 'Runtime error at line 2: out of energy',
    },
    {
        'name': 'Endless loop',
        'kind': RUNTIME, 'level': 'empty',
        'source': 'until no do\n    turn left\nend',
        'expected': 'Runtime error at line 1: too many loop rounds - is this an endless loop?',
    },
    {
        'name': 'Division by zero',
        'kind': RUNTIME, 'level': 'empty',
        'source': 'zero <- 0\nsay 10 / zero',
        'expected': 'Runtime error at line 2: division by zero',
    },
    {
        'name': 'Negative step count',
        'kind': RUNTIME, 'level': 'empty',
        'source': 'n <- 2\nstep n - 5',
        'expected': 'Runtime error at line 2: step count cannot be negative',
    },
]
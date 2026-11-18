# Sprout test report

40/40 tests passed

| # | Test | Kind | Result |
|---|---|---|---|
| 1 | Square walk (repeat, step, turn) | valid | PASS |
| 2 | Optional step count | valid | PASS |
| 3 | All three turns | valid | PASS |
| 4 | Arithmetic and precedence | valid | PASS |
| 5 | Comparison and logic | valid | PASS |
| 6 | If with and without otherwise | valid | PASS |
| 7 | Harvest a row (until, sensors, header) | valid | PASS |
| 8 | Nested repeat loops | valid | PASS |
| 9 | Three levels of nesting | valid | PASS |
| 10 | Comments and empty lines | valid | PASS |
| 11 | Windows line endings, no newline at the end | valid | PASS |
| 12 | Empty blocks | valid | PASS |
| 13 | Empty program | valid | PASS |
| 14 | Energy and edge sensors | valid | PASS |
| 15 | Plant and harvest | valid | PASS |
| 16 | Unknown character | lexical error | PASS |
| 17 | Question mark after a name | lexical error | PASS |
| 18 | Unclosed text in the header | lexical error | PASS |
| 19 | Missing times | syntax error | PASS |
| 20 | Missing end | syntax error | PASS |
| 21 | Unknown direction | syntax error | PASS |
| 22 | Missing then | syntax error | PASS |
| 23 | Missing do | syntax error | PASS |
| 24 | Unclosed parenthesis | syntax error | PASS |
| 25 | Two operators in a row | syntax error | PASS |
| 26 | Keyword used as a variable | syntax error | PASS |
| 27 | Two statements in one line | syntax error | PASS |
| 28 | Header not at the start | syntax error | PASS |
| 29 | Otherwise without if | syntax error | PASS |
| 30 | Unknown command | syntax error | PASS |
| 31 | Chained comparison | syntax error | PASS |
| 32 | Variable without a value | semantic error | PASS |
| 33 | Misspelled variable | semantic error | PASS |
| 34 | Variable used before it gets a value in a loop | semantic error | PASS |
| 35 | Bumping into a wall | runtime error | PASS |
| 36 | Leaving the garden | runtime error | PASS |
| 37 | Running out of energy | runtime error | PASS |
| 38 | Endless loop | runtime error | PASS |
| 39 | Division by zero | runtime error | PASS |
| 40 | Negative step count | runtime error | PASS |

## 1. Square walk (repeat, step, turn)

Kind: valid, level: `field`

Input:

```
repeat 4 times do
    step 3
    turn right
end
```

Expected: `at (0, 0) facing east, energy 38, basket 0, said []`

Actual: `at (0, 0) facing east, energy 38, basket 0, said []`

Result: **PASS**

## 2. Optional step count

Kind: valid, level: `empty`

Input:

```
step
step 3
step 0
```

Expected: `at (4, 0) facing east, energy 46, basket 0, said []`

Actual: `at (4, 0) facing east, energy 46, basket 0, said []`

Result: **PASS**

## 3. All three turns

Kind: valid, level: `empty`

Input:

```
turn right
turn right
turn left
turn around
```

Expected: `at (0, 0) facing north, energy 50, basket 0, said []`

Actual: `at (0, 0) facing north, energy 50, basket 0, said []`

Result: **PASS**

## 4. Arithmetic and precedence

Kind: valid, level: `empty`

Input:

```
x <- 4
say 2 + 3 * 4
say (2 + 3) * 4
say 10 - 3 - 2
say 7 / 2
say 7 % 3
say -x * 2
```

Expected: `at (0, 0) facing east, energy 50, basket 0, said [14, 20, 5, 3, 1, -8]`

Actual: `at (0, 0) facing east, energy 50, basket 0, said [14, 20, 5, 3, 1, -8]`

Result: **PASS**

## 5. Comparison and logic

Kind: valid, level: `empty`

Input:

```
say 3 > 2
say 2 = 3
say 2 != 3
say not 1 = 2 and 3 >= 3 or no
say not (yes and no)
say 1 <= 1 and 2 < 1
```

Expected: `at (0, 0) facing east, energy 50, basket 0, said [yes, no, yes, yes, yes, no]`

Actual: `at (0, 0) facing east, energy 50, basket 0, said [yes, no, yes, yes, yes, no]`

Result: **PASS**

## 6. If with and without otherwise

Kind: valid, level: `field`

Input:

```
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
```

Expected: `at (2, 0) facing east, energy 48, basket 1, said [3]`

Actual: `at (2, 0) facing east, energy 48, basket 1, said [3]`

Result: **PASS**

## 7. Harvest a row (until, sensors, header)

Kind: valid, level: `field`

Input:

```
garden "Harvest a row"

until wall? do
    if carrot? then
        harvest
    end
    step
end

say basket
```

Expected: `at (7, 0) facing east, energy 43, basket 2, said [2]`

Actual: `at (7, 0) facing east, energy 43, basket 2, said [2]`

Result: **PASS**

## 8. Nested repeat loops

Kind: valid, level: `empty`

Input:

```
count <- 0
repeat 3 times do
    repeat 4 times do
        count <- count + 1
    end
end
say count
```

Expected: `at (0, 0) facing east, energy 50, basket 0, said [12]`

Actual: `at (0, 0) facing east, energy 50, basket 0, said [12]`

Result: **PASS**

## 9. Three levels of nesting

Kind: valid, level: `field`

Input:

```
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
```

Expected: `at (0, 0) facing east, energy 36, basket 7, said [7]`

Actual: `at (0, 0) facing east, energy 36, basket 7, said [7]`

Result: **PASS**

## 10. Comments and empty lines

Kind: valid, level: `empty`

Input:

```
# a comment at the start
garden "Comments"

    # an indented comment
step 2   # a comment after a statement


say energy
# a comment at the end
```

Expected: `at (2, 0) facing east, energy 48, basket 0, said [48]`

Actual: `at (2, 0) facing east, energy 48, basket 0, said [48]`

Result: **PASS**

## 11. Windows line endings, no newline at the end

Kind: valid, level: `empty`

Input:

```
step
turn right
step 2
```

Expected: `at (1, 2) facing south, energy 47, basket 0, said []`

Actual: `at (1, 2) facing south, energy 47, basket 0, said []`

Result: **PASS**

## 12. Empty blocks

Kind: valid, level: `empty`

Input:

```
repeat 3 times do
end
if yes then
otherwise
end
```

Expected: `at (0, 0) facing east, energy 50, basket 0, said []`

Actual: `at (0, 0) facing east, energy 50, basket 0, said []`

Result: **PASS**

## 13. Empty program

Kind: valid, level: `empty`

Input:

```

```

Expected: `at (0, 0) facing east, energy 50, basket 0, said []`

Actual: `at (0, 0) facing east, energy 50, basket 0, said []`

Result: **PASS**

## 14. Energy and edge sensors

Kind: valid, level: `empty`

Input:

```
until energy < 46 or wall? do
    step
end
say energy
say edge?
turn right
step 2
say edge?
```

Expected: `at (5, 2) facing south, energy 43, basket 0, said [45, yes, no]`

Actual: `at (5, 2) facing south, energy 43, basket 0, said [45, yes, no]`

Result: **PASS**

## 15. Plant and harvest

Kind: valid, level: `empty`

Input:

```
plant
plant
harvest
harvest
step
harvest
say basket
```

Expected: `at (1, 0) facing east, energy 49, basket 1, said [1]`

Actual: `at (1, 0) facing east, energy 49, basket 1, said [1]`

Result: **PASS**

## 16. Unknown character

Kind: lexical error, level: `empty`

Input:

```
step 3 $
```

Expected: `Lexical error at line 1, column 8: unexpected character '$'`

Actual: `Lexical error at line 1, column 8: unexpected character '$'`

Result: **PASS**

## 17. Question mark after a name

Kind: lexical error, level: `empty`

Input:

```
x <- 1
say x ?
```

Expected: `Lexical error at line 2, column 7: unexpected character '?'`

Actual: `Lexical error at line 2, column 7: unexpected character '?'`

Result: **PASS**

## 18. Unclosed text in the header

Kind: lexical error, level: `empty`

Input:

```
garden "Farm
step
```

Expected: `Lexical error at line 1, column 8: unexpected character '"'`

Actual: `Lexical error at line 1, column 8: unexpected character '"'`

Result: **PASS**

## 19. Missing times

Kind: syntax error, level: `empty`

Input:

```
repeat 3 do
    step
end
```

Expected: `Syntax error at line 1, column 10: expected 'times', found 'do'`

Actual: `Syntax error at line 1, column 10: expected 'times', found 'do'`

Result: **PASS**

## 20. Missing end

Kind: syntax error, level: `empty`

Input:

```
repeat 2 times do
    step
```

Expected: `Syntax error at line 2, column 9: expected a statement or 'end', found end of program`

Actual: `Syntax error at line 2, column 9: expected a statement or 'end', found end of program`

Result: **PASS**

## 21. Unknown direction

Kind: syntax error, level: `empty`

Input:

```
turn up
```

Expected: `Syntax error at line 1, column 6: expected 'around' or 'left' or 'right', found 'up'`

Actual: `Syntax error at line 1, column 6: expected 'around' or 'left' or 'right', found 'up'`

Result: **PASS**

## 22. Missing then

Kind: syntax error, level: `empty`

Input:

```
if carrot?
    harvest
end
```

Expected: `Syntax error at line 1, column 11: expected 'then', found end of line`

Actual: `Syntax error at line 1, column 11: expected 'then', found end of line`

Result: **PASS**

## 23. Missing do

Kind: syntax error, level: `empty`

Input:

```
until wall?
    step
end
```

Expected: `Syntax error at line 1, column 12: expected 'do', found end of line`

Actual: `Syntax error at line 1, column 12: expected 'do', found end of line`

Result: **PASS**

## 24. Unclosed parenthesis

Kind: syntax error, level: `empty`

Input:

```
say (1 + 2
```

Expected: `Syntax error at line 1, column 11: expected ')', found end of line`

Actual: `Syntax error at line 1, column 11: expected ')', found end of line`

Result: **PASS**

## 25. Two operators in a row

Kind: syntax error, level: `empty`

Input:

```
x <- 1 + * 2
```

Expected: `Syntax error at line 1, column 10: expected a value, found '*'`

Actual: `Syntax error at line 1, column 10: expected a value, found '*'`

Result: **PASS**

## 26. Keyword used as a variable

Kind: syntax error, level: `empty`

Input:

```
step <- 3
```

Expected: `Syntax error at line 1, column 6: expected a value or end of line, found '<-'`

Actual: `Syntax error at line 1, column 6: expected a value or end of line, found '<-'`

Result: **PASS**

## 27. Two statements in one line

Kind: syntax error, level: `empty`

Input:

```
step turn left
```

Expected: `Syntax error at line 1, column 6: expected a value or end of line, found 'turn'`

Actual: `Syntax error at line 1, column 6: expected a value or end of line, found 'turn'`

Result: **PASS**

## 28. Header not at the start

Kind: syntax error, level: `empty`

Input:

```
step
garden "Farm"
```

Expected: `Syntax error at line 2, column 1: expected a statement or end of program, found 'garden'`

Actual: `Syntax error at line 2, column 1: expected a statement or end of program, found 'garden'`

Result: **PASS**

## 29. Otherwise without if

Kind: syntax error, level: `empty`

Input:

```
otherwise
    step
end
```

Expected: `Syntax error at line 1, column 1: expected a statement or 'garden' or end of line or end of program, found 'otherwise'`

Actual: `Syntax error at line 1, column 1: expected a statement or 'garden' or end of line or end of program, found 'otherwise'`

Result: **PASS**

## 30. Unknown command

Kind: syntax error, level: `empty`

Input:

```
jump 3
```

Expected: `Syntax error at line 1, column 6: expected '<-', found '3' (if this should be a command, check its spelling)`

Actual: `Syntax error at line 1, column 6: expected '<-', found '3' (if this should be a command, check its spelling)`

Result: **PASS**

## 31. Chained comparison

Kind: syntax error, level: `empty`

Input:

```
x <- 1
say x < 2 < 3
```

Expected: `Syntax error at line 2, column 11: expected '+' or '-' or 'and' or 'or' or end of line, found '<'`

Actual: `Syntax error at line 2, column 11: expected '+' or '-' or 'and' or 'or' or end of line, found '<'`

Result: **PASS**

## 32. Variable without a value

Kind: semantic error, level: `empty`

Input:

```
say seeds
```

Expected: `Semantic error at line 1, column 5: unknown variable 'seeds' (it has no value yet)`

Actual: `Semantic error at line 1, column 5: unknown variable 'seeds' (it has no value yet)`

Result: **PASS**

## 33. Misspelled variable

Kind: semantic error, level: `empty`

Input:

```
seeds <- 3
say sedes
```

Expected: `Semantic error at line 2, column 5: unknown variable 'sedes' (it has no value yet)`

Actual: `Semantic error at line 2, column 5: unknown variable 'sedes' (it has no value yet)`

Result: **PASS**

## 34. Variable used before it gets a value in a loop

Kind: semantic error, level: `empty`

Input:

```
repeat 2 times do
    say total
    total <- 1
end
```

Expected: `Semantic error at line 2, column 9: unknown variable 'total' (it has no value yet)`

Actual: `Semantic error at line 2, column 9: unknown variable 'total' (it has no value yet)`

Result: **PASS**

## 35. Bumping into a wall

Kind: runtime error, level: `field`

Input:

```
step 2
turn right
step 2
turn left
step 3
```

Expected: `Runtime error at line 5: the robot bumped into a wall`

Actual: `Runtime error at line 5: the robot bumped into a wall`

Result: **PASS**

## 36. Leaving the garden

Kind: runtime error, level: `empty`

Input:

```
turn left
step
```

Expected: `Runtime error at line 2: the robot cannot leave the garden`

Actual: `Runtime error at line 2: the robot cannot leave the garden`

Result: **PASS**

## 37. Running out of energy

Kind: runtime error, level: `empty`

Input:

```
repeat 30 times do
    step 7
    turn around
end
```

Expected: `Runtime error at line 2: out of energy`

Actual: `Runtime error at line 2: out of energy`

Result: **PASS**

## 38. Endless loop

Kind: runtime error, level: `empty`

Input:

```
until no do
    turn left
end
```

Expected: `Runtime error at line 1: too many loop rounds - is this an endless loop?`

Actual: `Runtime error at line 1: too many loop rounds - is this an endless loop?`

Result: **PASS**

## 39. Division by zero

Kind: runtime error, level: `empty`

Input:

```
zero <- 0
say 10 / zero
```

Expected: `Runtime error at line 2: division by zero`

Actual: `Runtime error at line 2: division by zero`

Result: **PASS**

## 40. Negative step count

Kind: runtime error, level: `empty`

Input:

```
n <- 2
step n - 5
```

Expected: `Runtime error at line 2: step count cannot be negative`

Actual: `Runtime error at line 2: step count cannot be negative`

Result: **PASS**

# Sprout

Sprout is a small programming language for controlling a garden robot on a 2D grid.
Sprout programs are compiled to Python and executed in a simulated garden.

## The world

- The garden is a grid of cells (default: 8 × 8).
- The robot stands on one cell and faces one of four directions (north, east, south, west).
- A cell can be empty, contain a wall, or contain a carrot.
- The robot starts with 50 energy. Every cell moved costs 1 energy.
  When the energy runs out, the program stops with an "Out of energy!" error.
- Moving into a wall or off the grid stops the program with an error.

## Actions

| Action           | Meaning                                       |
|------------------|-----------------------------------------------|
| `step`           | move forward 1 cell                           |
| `step n`         | move forward n cells                          |
| `turn left`      | turn 90° to the left                          |
| `turn right`     | turn 90° to the right                         |
| `turn around`    | turn 180°                                     |
| `plant`          | plant a carrot on the current cell            |
| `harvest`        | harvest the carrot on the current cell        |
| `say expr`       | print the value of an expression to the log   |

## Sensors

| Sensor     | Value                                              |
|------------|----------------------------------------------------|
| `wall?`    | `yes` if there is a wall or the grid edge in front |
| `carrot?`  | `yes` if there is a carrot on the current cell     |
| `edge?`    | `yes` if the robot stands on the edge of the grid  |
| `basket`   | number of carrots harvested so far                 |
| `energy`   | remaining energy                                   |

## Statements

- Assignment: `seeds <- 5`
- Counted loop: `repeat 4 times do ... end`
- Conditional loop: `until wall? do ... end` (runs until the condition becomes true)
- Conditional: `if carrot? then ... otherwise ... end` (the `otherwise` part is optional)
- Optional header at the start of the program: `garden "Program name"`
- One statement per line. Comments start with `#` and last until the end of the line.

## Expressions

- Numbers: `3`, `42`
- Booleans: `yes`, `no`
- Variables: `seeds`, `count`
- Arithmetic: `+ - * / %` (`/` is integer division)
- Comparison: `= != < > <= >=`
- Logic: `and`, `or`, `not`
- Parentheses: `(x + 1) * 2`

## Example

```
garden "First harvest"

seeds <- 5

repeat 4 times do
    step 3
    turn right
end

until wall? do
    if carrot? then
        harvest
    otherwise
        plant
        seeds <- seeds - 1
    end
    step
end

say basket
```

## Translation to Python

| Sprout                               | Python                      |
|--------------------------------------|-----------------------------|
| `seeds <- 5`                         | `seeds = 5`                 |
| `step 3`                             | `step(3)`                   |
| `turn around`                        | `turn("around")`            |
| `repeat 4 times do ... end`          | `for _ in range(4):`        |
| `until wall? do ... end`             | `while not wall():`         |
| `if carrot? then ... otherwise ... end` | `if carrot(): ... else: ...` |
| `say basket`                         | `say(basket())`             |
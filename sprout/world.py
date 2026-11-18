import sys
from pathlib import Path

from sprout.ast_builder import build_ast
from sprout.checker import check
from sprout.codegen import CodeGenerator
from sprout.errors import SproutError

# ===== Settings =====

START_ENERGY = 50      # every cell moved costs 1 energy
MAX_TICKS = 10000      # loop rounds allowed before we call it an endless loop

DIRECTIONS = ['north', 'east', 'south', 'west']           # clockwise order
MOVES = {'north': (0, -1), 'east': (1, 0), 'south': (0, 1), 'west': (-1, 0)}
ARROWS = {'north': '^', 'east': '>', 'south': 'v', 'west': '<'}

# ===== Levels =====
# .  empty    #  wall    c  carrot    > < ^ v  the robot and the direction it faces

LEVELS = {
    'field': """
        >.c.c..c
        ........
        .c..#...
        ...c....
        ..#..c..
        c.......
        ...c..#.
        .c....c.
    """,
    'empty': """
        >.......
        ........
        ........
        ........
        ........
        ........
        ........
        ........
    """,
}


class SproutRuntimeError(Exception):
    """
    An error while the program is running (e.g. the robot hits a wall).
    """


class World:
    """
    The garden: a grid with walls, carrots and the robot.
    The compiled program calls the do_... and sense_... methods.
    """

    def __init__(self, level_text):
        rows = [row.strip() for row in level_text.strip().splitlines()]
        self.height = len(rows)
        self.width = len(rows[0])
        self.wall_cells = set()
        self.carrot_cells = set()
        self.x, self.y, self.direction = 0, 0, 'east'

        for y, row in enumerate(rows):
            for x, char in enumerate(row):
                if char == '#':
                    self.wall_cells.add((x, y))
                elif char == 'c':
                    self.carrot_cells.add((x, y))
                elif char in '^>v<':
                    self.x, self.y = x, y
                    self.direction = {'^': 'north', '>': 'east', 'v': 'south', '<': 'west'}[char]

        self.energy = START_ENERGY
        self.basket = 0
        self.ticks = 0
        self.log = []
        self.error = None
        self.history = []          # one snapshot after every action (the GUI replays these)
        self.record('start')

    # ----- Helpers -----

    def record(self, action, message=None):
        """
        Save the current state, so it can be replayed step by step later.
        """
        self.history.append({
            'action': action,
            'x': self.x,
            'y': self.y,
            'direction': self.direction,
            'carrots': frozenset(self.carrot_cells),
            'energy': self.energy,
            'basket': self.basket,
            'message': message,
        })

    def front(self):
        """
        The cell in front of the robot.
        """
        dx, dy = MOVES[self.direction]
        return self.x + dx, self.y + dy

    def inside(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    # ----- Actions -----

    def do_step(self, count):
        if type(count) is not int:
            raise SproutRuntimeError('step needs a number')
        if count < 0:
            raise SproutRuntimeError('step count cannot be negative')
        for _ in range(count):
            if self.energy <= 0:
                raise SproutRuntimeError('out of energy')
            nx, ny = self.front()
            if not self.inside(nx, ny):
                raise SproutRuntimeError('the robot cannot leave the garden')
            if (nx, ny) in self.wall_cells:
                raise SproutRuntimeError('the robot bumped into a wall')
            self.x, self.y = nx, ny
            self.energy -= 1
            self.record('step')

    def do_turn(self, side):
        turns = {'left': -1, 'right': 1, 'around': 2}[side]
        index = DIRECTIONS.index(self.direction)
        self.direction = DIRECTIONS[(index + turns) % 4]
        self.record('turn')

    def do_plant(self):
        if (self.x, self.y) not in self.carrot_cells:
            self.carrot_cells.add((self.x, self.y))
            self.record('plant')

    def do_harvest(self):
        if (self.x, self.y) in self.carrot_cells:
            self.carrot_cells.remove((self.x, self.y))
            self.basket += 1
            self.record('harvest')

    def do_say(self, value):
        if isinstance(value, bool):
            text = 'yes' if value else 'no'
        else:
            text = str(value)
        self.log.append(text)
        self.record('say', text)

    def do_tick(self):
        self.ticks += 1
        if self.ticks > MAX_TICKS:
            raise SproutRuntimeError('too many loop rounds - is this an endless loop?')

    # ----- Sensors -----

    def sense_wall(self):
        nx, ny = self.front()
        return not self.inside(nx, ny) or (nx, ny) in self.wall_cells

    def sense_carrot(self):
        return (self.x, self.y) in self.carrot_cells

    def sense_edge(self):
        return self.x in (0, self.width - 1) or self.y in (0, self.height - 1)

    def sense_basket(self):
        return self.basket

    def sense_energy(self):
        return self.energy

    # ----- Running a compiled program -----

    def functions(self):
        """
        The names the compiled Python code can use, and what they mean in this world.
        """
        return {
            'step': self.do_step,
            'turn': self.do_turn,
            'plant': self.do_plant,
            'harvest': self.do_harvest,
            'say': self.do_say,
            'tick': self.do_tick,
            'wall': self.sense_wall,
            'carrot': self.sense_carrot,
            'edge': self.sense_edge,
            'basket': self.sense_basket,
            'energy': self.sense_energy,
            '__builtins__': {'range': range},   # nothing else from Python is reachable
        }

    def run(self, python_code, line_map=None):
        """
        Run the compiled program. Returns True if it finished without an error.
        line_map tells which Sprout line each Python line came from.
        """
        try:
            exec(compile(python_code, '<sprout>', 'exec'), self.functions())
            return True
        except SproutRuntimeError as e:
            error, message = e, str(e)
        except ZeroDivisionError as e:
            error, message = e, 'division by zero'
        except NameError as e:
            name = getattr(e, 'name', None) or '?'
            error, message = e, f"unknown variable '{name.removeprefix('v_')}'"

        self.error = SproutError('Runtime error', message, sprout_line(error, line_map))
        self.record('error', str(self.error))
        return False

    # ----- Text picture of the garden -----

    def render(self):
        lines = []
        for y in range(self.height):
            row = ''
            for x in range(self.width):
                if (x, y) == (self.x, self.y):
                    row += ARROWS[self.direction]
                elif (x, y) in self.wall_cells:
                    row += '#'
                elif (x, y) in self.carrot_cells:
                    row += 'c'
                else:
                    row += '.'
            lines.append(row)
        return '\n'.join(lines)


def sprout_line(error, line_map):
    """
    Find the Sprout line where a runtime error happened: take the last
    line of the compiled program in the traceback and look it up in line_map.
    """
    python_line = None
    tb = error.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_filename == '<sprout>':
            python_line = tb.tb_lineno
        tb = tb.tb_next
    if python_line is None or not line_map or python_line > len(line_map):
        return None
    return line_map[python_line - 1] or None


def run_source(source, level='field'):
    """
    Sprout source code -> compile -> run in a new world. Returns the world.
    Compile errors are raised as SproutError, runtime errors end up in world.error.
    """
    program = build_ast(source)
    check(program)
    generator = CodeGenerator()
    python_code = generator.generate(program)
    world = World(LEVELS[level])
    world.run(python_code, generator.line_map)
    return world


if __name__ == "__main__":
    # Usage: python -m sprout.world examples/first_harvest.sprout [level]
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    level = sys.argv[2] if len(sys.argv) > 2 else 'field'
    try:
        world = run_source(text, level)
    except SproutError as error:
        print(error)
        sys.exit(1)

    print('Start:')
    print(World(LEVELS[level]).render())
    print()
    for line in world.log:
        print('say:', line)
    print()
    print('End:')
    print(world.render())
    print(f'energy: {world.energy}   basket: {world.basket}   actions: {len(world.history) - 1}')
    if world.error:
        print(world.error)
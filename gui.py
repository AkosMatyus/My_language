import tkinter as tk
from pathlib import Path
from tkinter import ttk

from sprout.ast_builder import AstBuilder
from sprout.ast_nodes import dump
from sprout.codegen import CodeGenerator
from sprout.parser import parse, tokenize
from sprout.world import LEVELS, World

from sprout.checker import check
from sprout.errors import SproutError

EXAMPLES_DIR = Path(__file__).parent / 'examples'

CELL = 52          # size of one cell in pixels
MARGIN = 10        # empty space around the grid

COLORS = {
    'soil': '#e8dcc4',
    'grid': '#c9b99a',
    'wall': '#6b5b4b',
    'carrot': '#f08c28',
    'leaf': '#3f9b3f',
    'robot': '#3a6fd8',
    'error': '#c0392b',
}


class SproutApp:
    """
    Code editor on the left, the garden on the right,
    and the steps of the compilation in tabs at the bottom.
    """

    def __init__(self, root):
        self.root = root
        self.root.title('Sprout')
        self.world = None          # the world of the last run
        self.frames = []           # snapshots to replay
        self.frame_index = 0
        self.timer = None          # id of the scheduled next frame

        self.build_toolbar()
        self.build_main_area()
        self.build_tabs()

        self.root.bind('<F5>', lambda event: self.run())
        self.load_first_example()
        self.show_level()

    # ===== Building the window =====

    def build_toolbar(self):
        bar = ttk.Frame(self.root, padding=6)
        bar.pack(side='top', fill='x')

        ttk.Label(bar, text='Example:').pack(side='left')
        self.example_box = ttk.Combobox(bar, state='readonly', width=18,
                                        values=sorted(p.name for p in EXAMPLES_DIR.glob('*.sprout')))
        self.example_box.pack(side='left', padx=(4, 12))
        self.example_box.bind('<<ComboboxSelected>>', lambda event: self.load_example())

        ttk.Label(bar, text='Level:').pack(side='left')
        self.level_box = ttk.Combobox(bar, state='readonly', width=10, values=list(LEVELS))
        self.level_box.set('field')
        self.level_box.pack(side='left', padx=(4, 12))
        self.level_box.bind('<<ComboboxSelected>>', lambda event: self.show_level())

        ttk.Button(bar, text='Run (F5)', command=self.run).pack(side='left', padx=2)
        ttk.Button(bar, text='Stop', command=self.stop).pack(side='left', padx=2)

        ttk.Label(bar, text='Speed:').pack(side='left', padx=(12, 4))
        self.speed = tk.IntVar(value=5)
        ttk.Scale(bar, from_=1, to=10, variable=self.speed, length=120).pack(side='left')

    def build_main_area(self):
        main = ttk.Frame(self.root, padding=(6, 0))
        main.pack(side='top', fill='both', expand=True)

        # Left: the code editor
        self.editor = self.scrolled_text(main, width=48, height=22, font=('Consolas', 12), undo=True)
        self.editor.master.pack(side='left', fill='both', expand=True)
        self.editor.tag_configure('error_line', background='#f6c6c0')

        # Right: the garden and the status line
        right = ttk.Frame(main, padding=(10, 0, 0, 0))
        right.pack(side='left', fill='y')
        size = 8 * CELL + 2 * MARGIN
        self.canvas = tk.Canvas(right, width=size, height=size, bg='white', highlightthickness=0)
        self.canvas.pack()
        self.status = ttk.Label(right, font=('Segoe UI', 11))
        self.status.pack(anchor='w', pady=6)

    def build_tabs(self):
        self.tabs = ttk.Notebook(self.root, padding=6)
        self.tabs.pack(side='top', fill='both')
        self.outputs = {}
        for name in ['Log', 'Tokens', 'Parse tree', 'AST', 'Python']:
            text = self.scrolled_text(self.tabs, height=10, font=('Consolas', 10), state='disabled')
            text.tag_configure('error', foreground=COLORS['error'])
            self.tabs.add(text.master, text=name)
            self.outputs[name] = text

    def scrolled_text(self, parent, **options):
        """
        A Text widget with a vertical scrollbar (both inside a frame: text.master).
        """
        frame = ttk.Frame(parent)
        text = tk.Text(frame, **options)
        bar = ttk.Scrollbar(frame, orient='vertical', command=text.yview)
        text.configure(yscrollcommand=bar.set)
        bar.pack(side='right', fill='y')
        text.pack(side='left', fill='both', expand=True)
        return text

    # ===== Small helpers =====

    def write(self, tab, text, tag=None, append=False):
        """
        Show text in one of the bottom tabs.
        """
        box = self.outputs[tab]
        box.configure(state='normal')
        if not append:
            box.delete('1.0', 'end')
        box.insert('end', text, tag)
        box.configure(state='disabled')

    def load_first_example(self):
        names = self.example_box['values']
        if names:
            self.example_box.set(names[0])
            self.load_example()

    def load_example(self):
        path = EXAMPLES_DIR / self.example_box.get()
        self.editor.delete('1.0', 'end')
        self.editor.insert('1.0', path.read_text(encoding='utf-8'))

    def show_level(self):
        """
        Draw the chosen level before anything runs.
        """
        self.stop()
        self.world = World(LEVELS[self.level_box.get()])
        self.draw(self.world.history[0])

    # ===== Run =====

    def run(self):
        self.stop()
        self.editor.tag_remove('error_line', '1.0', 'end')
        for tab in self.outputs:
            self.write(tab, '')
        source = self.editor.get('1.0', 'end-1c')

        # 1-4. Compile: tokens -> parse tree -> AST -> check -> Python
        try:
            tokens = tokenize(source)
            tree = parse(source)
            program = AstBuilder().transform(tree)
            check(program)
            generator = CodeGenerator()
            python_code = generator.generate(program)
        except SproutError as error:
            self.show_error(error)
            self.show_level()
            return

        self.write('Tokens', '\n'.join(f'{t.line:>3}:{t.column:<4} {t.type:<10} {t.value!r}' for t in tokens))
        self.write('Parse tree', tree.pretty())
        self.write('AST', dump(program))
        self.write('Python', python_code)

        # 5. Run it in a new world
        self.world = World(LEVELS[self.level_box.get()])
        self.world.run(python_code, generator.line_map)

        # 6. Replay what happened
        self.frames = self.world.history
        self.frame_index = 0
        self.tabs.select(0)
        self.next_frame()

    def show_error(self, error):
        """
        Write the error to the log and mark its line in the editor.
        """
        if error.line:
            self.editor.tag_add('error_line', f'{error.line}.0', f'{error.line}.end')
            self.editor.see(f'{error.line}.0')
        self.write('Log', str(error) + '\n', 'error', append=True)
        self.tabs.select(0)

    def next_frame(self):
        frame = self.frames[self.frame_index]
        self.draw(frame, self.frame_index, len(self.frames) - 1)
        if frame['action'] == 'say':
            self.write('Log', 'say: ' + frame['message'] + '\n', append=True)
        elif frame['action'] == 'error':
            self.show_error(self.world.error)

        self.frame_index += 1
        if self.frame_index < len(self.frames):
            delay = int(600 / self.speed.get())
            self.timer = self.root.after(delay, self.next_frame)
        else:
            self.timer = None

    def stop(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None

    # ===== Drawing =====

    def draw(self, frame, index=0, total=0):
        c = self.canvas
        c.delete('all')
        w = self.world

        for y in range(w.height):
            for x in range(w.width):
                x0, y0 = MARGIN + x * CELL, MARGIN + y * CELL
                fill = COLORS['wall'] if (x, y) in w.wall_cells else COLORS['soil']
                c.create_rectangle(x0, y0, x0 + CELL, y0 + CELL, fill=fill, outline=COLORS['grid'])
                if (x, y) in frame['carrots']:
                    self.draw_carrot(x0, y0)

        self.draw_robot(frame['x'], frame['y'], frame['direction'], frame['action'] == 'error')

        self.status.configure(text=f"Energy: {frame['energy']}    Basket: {frame['basket']}    "
                                   f"Action: {index}/{total}")

    def draw_carrot(self, x0, y0):
        cx = x0 + CELL / 2
        self.canvas.create_polygon(cx - 9, y0 + 18, cx + 9, y0 + 18, cx, y0 + CELL - 8,
                                   fill=COLORS['carrot'], outline='')
        self.canvas.create_line(cx, y0 + 18, cx - 6, y0 + 7, fill=COLORS['leaf'], width=3)
        self.canvas.create_line(cx, y0 + 18, cx + 6, y0 + 7, fill=COLORS['leaf'], width=3)

    def draw_robot(self, x, y, direction, crashed):
        cx = MARGIN + x * CELL + CELL / 2
        cy = MARGIN + y * CELL + CELL / 2
        r = CELL * 0.36
        color = COLORS['error'] if crashed else COLORS['robot']
        # A triangle pointing in the direction the robot faces
        points = {
            'north': [cx, cy - r, cx - r, cy + r, cx + r, cy + r],
            'south': [cx, cy + r, cx - r, cy - r, cx + r, cy - r],
            'east':  [cx + r, cy, cx - r, cy - r, cx - r, cy + r],
            'west':  [cx - r, cy, cx + r, cy - r, cx + r, cy + r],
        }[direction]
        self.canvas.create_polygon(points, fill=color, outline='white', width=2)


if __name__ == '__main__':
    root = tk.Tk()
    SproutApp(root)
    root.mainloop()
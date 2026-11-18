class SproutError(Exception):
    """
    Every error of the Sprout compiler and runtime.
    category: 'Lexical error', 'Syntax error', 'Semantic error' or 'Runtime error'
    line, column: where the problem is in the Sprout source code (None if unknown)
    """

    def __init__(self, category, message, line=None, column=None):
        self.category = category
        self.message = message
        self.line = line
        self.column = column
        super().__init__(self.describe())

    def describe(self):
        where = ''
        if self.line:
            where = f' at line {self.line}'
            if self.column:
                where += f', column {self.column}'
        return f'{self.category}{where}: {self.message}'

    def __str__(self):
        return self.describe()
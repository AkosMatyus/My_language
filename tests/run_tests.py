import sys
from pathlib import Path

from sprout.errors import SproutError
from sprout.world import run_source
from tests.cases import CASES

REPORT_FILE = Path(__file__).parent / 'REPORT.md'


def actual_result(source, level):
    """
    Run a Sprout program and describe what happened in one line.
    """
    try:
        world = run_source(source.lstrip('\n'), level)
    except SproutError as error:          # lexical, syntax or semantic error
        return str(error)
    if world.error:                        # runtime error
        return str(world.error)
    said = ', '.join(world.log)
    return (f'at ({world.x}, {world.y}) facing {world.direction}, '
            f'energy {world.energy}, basket {world.basket}, said [{said}]')


def main():
    results = []
    for number, case in enumerate(CASES, start=1):
        actual = actual_result(case['source'], case['level'])
        passed = actual == case['expected']
        results.append((number, case, actual, passed))

    # ----- Short summary on the console -----
    for number, case, actual, passed in results:
        status = 'PASS' if passed else 'FAIL'
        print(f"{number:>2}. [{status}] {case['kind']:<15} {case['name']}")
        if not passed:
            print(f"      expected: {case['expected']}")
            print(f"      actual:   {actual}")

    passed_count = sum(1 for result in results if result[3])
    print(f'\n{passed_count}/{len(results)} tests passed')

    # ----- Detailed report: input, expected result, actual result -----
    lines = ['# Sprout test report', '',
             f'{passed_count}/{len(results)} tests passed', '',
             '| # | Test | Kind | Result |', '|---|---|---|---|']
    for number, case, actual, passed in results:
        lines.append(f"| {number} | {case['name']} | {case['kind']} | {'PASS' if passed else 'FAIL'} |")
    for number, case, actual, passed in results:
        lines += ['', f"## {number}. {case['name']}", '',
                  f"Kind: {case['kind']}, level: `{case['level']}`", '',
                  'Input:', '', '```', case['source'].strip('\n').replace('\r', ''), '```', '',
                  f"Expected: `{case['expected']}`", '',
                  f"Actual: `{actual}`", '',
                  f"Result: **{'PASS' if passed else 'FAIL'}**"]
    REPORT_FILE.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Report written to {REPORT_FILE}')

    # Exit code 1 if anything failed (useful for automatic checks)
    sys.exit(0 if passed_count == len(results) else 1)


if __name__ == '__main__':
    main()
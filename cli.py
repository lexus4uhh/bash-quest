from __future__ import annotations

from engine.ansi import Palette, supports_color
from engine.console import ask, make_reader
from engine.session import Session


def main() -> int:
    reader = make_reader()
    s = Session()
    s.colour = Palette(supports_color())

    errors = s.content_errors()
    if errors:
        print("ошибки в контенте:")
        for error in errors:
            print(" -", error)
        s.close()
        return 1

    print(f"{s.paint('bold', 'Bash-Quest')} {s.paint('grey', 'модуль «Навигация и файлы»')}")

    try:
        print(s.next_task())
        while s.task is not None:
            text = s.submit(ask(reader, s.prompt()).strip())
            if text == "__quit__":
                break
            if text:
                print(text)
            if s.passed:
                ask(reader, s.paint("grey", "Enter — следующее задание"))
                print(s.next_task())
    except KeyboardInterrupt:
        print()
    finally:
        s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

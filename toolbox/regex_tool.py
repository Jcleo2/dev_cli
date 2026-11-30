import re
import sys

def run(args):
    if len(args) < 2:
        print("Usage: regex <pattern> <text> [-i] [-m] [-s]")
        print("Flags: -i ignore case")
        print("       -m multiline")
        print("       -s dot matches newlines")
        return


    pattern = args[0]
    flags = 0
    text_parts = []

    flag_map = {
            "-i": re.IGNORECASE,
            "-m": re.MULTILINE,
            "-s": re.DOTALL,
        }


    for arg in args[1:]:
        if arg in flag_map:
            flags |= flag_map[arg]
        else:
            text_parts.append(arg)

    if not text_parts:
        print("Please provide text")
        return

    text = " ".join(text_parts)

    try:
        expression = re.compile(pattern, flags)
    except re.error as error:
        print(f"Invalid regex: {error}")
        return


    matches = list(expression.finditer(text))

    print(f"Pattern: {pattern}")
    print(f"Text: {text}")
    print()
    

    if not matches:
        print("No matches found.")
        return

    print(f"{len(matches)} match{'es' if len(matches) != 1 else ''} found:")
    print()

    for index, match in enumerate(matches, start=1):
        print(f"{index}. {match.group(0)!r}")
        print(f"   Span: {match.start()}-{match.end()}")


        if match.lastindex:
            for group_index, value in enumerate(match.groups(), start=1):
                print(f"   Group {group_index}: {value!r}")

        if match.groupdict():
            for name, value in match.groupdict().items():
                print(f"   {name}: {value!r}")


if __name__ == "__main__":
    run(sys.argv[1:])


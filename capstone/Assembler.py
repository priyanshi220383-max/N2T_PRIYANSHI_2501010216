import sys, os, re

# Roll No: 2501010216 -> K = 16 (K mod 3 == 1: report errors with line numbers)

COMP_TABLE = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101", "!A": "0110001",
    "-D": "0001111", "-A": "0110011", "D+1": "0011111", "A+1": "0110111",
    "D-1": "0001110", "A-1": "0110010", "D+A": "0000010", "A+D": "0000010",
    "D-A": "0010011", "A-D": "0000111", "D&A": "0000000", "A&D": "0000000",
    "D|A": "0010101", "A|D": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "M+D": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000", "M&D": "1000000",
    "D|M": "1010101", "M|D": "1010101",
}
JUMP_TABLE = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
              "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

SYMBOLS = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
           "SCREEN": 16384, "KBD": 24576}
for i in range(16):
    SYMBOLS["R%d" % i] = i

SYMBOL_RE = re.compile(r"^[A-Za-z_.$:][A-Za-z0-9_.$:]*$")


def clean(line):
    return line.split("//")[0].replace(" ", "").replace("\t", "").strip()


def dest_bits(d, lineno, errors):
    if d == "":
        return "000"
    if not set(d) <= set("AMD") or len(set(d)) != len(d):
        errors.append("Line %d: invalid destination '%s'" % (lineno, d))
        return "000"
    return ("1" if "A" in d else "0") + ("1" if "D" in d else "0") + ("1" if "M" in d else "0")


def assemble(path):
    errors = []
    with open(path) as f:
        raw_lines = f.read().splitlines()

    # ---------- First pass: labels ----------
    labels = {}
    code = []          # (line number, cleaned text)
    rom = 0
    for n, raw in enumerate(raw_lines, start=1):
        line = clean(raw)
        if not line:
            continue
        if line.startswith("("):
            if not line.endswith(")") or len(line) < 3:
                errors.append("Line %d: invalid label '%s'" % (n, line))
                continue
            name = line[1:-1]
            if not SYMBOL_RE.match(name):
                errors.append("Line %d: invalid label name '%s'" % (n, name))
            elif name in labels:
                errors.append("Line %d: label '%s' defined twice" % (n, name))
            else:
                labels[name] = rom
        else:
            code.append((n, line))
            rom += 1

    # ---------- Second pass: translate ----------
    table = dict(SYMBOLS)
    table.update(labels)
    next_var = 16
    out = []
    for n, line in code:
        if line.startswith("@"):
            sym = line[1:]
            if sym == "":
                errors.append("Line %d: invalid instruction '@' (missing value)" % n)
                continue
            if sym.isdigit():
                val = int(sym)
                if val > 32767:
                    errors.append("Line %d: address %d too large (max 32767)" % (n, val))
                    continue
            elif SYMBOL_RE.match(sym):
                if sym not in table:
                    table[sym] = next_var
                    next_var += 1
                val = table[sym]
            else:
                errors.append("Line %d: invalid instruction '%s'" % (n, line))
                continue
            out.append(format(val, "016b"))
        else:
            dest, comp, jump = "", line, ""
            if "=" in comp:
                dest, comp = comp.split("=", 1)
            if ";" in comp:
                comp, jump = comp.split(";", 1)
            if comp not in COMP_TABLE:
                errors.append("Line %d: invalid instruction '%s' (bad computation '%s')" % (n, line, comp))
                continue
            if jump not in JUMP_TABLE:
                errors.append("Line %d: invalid jump '%s'" % (n, jump))
                continue
            d = dest_bits(dest, n, errors)
            out.append("111" + COMP_TABLE[comp] + d + JUMP_TABLE[jump])

    return out, errors


def main():
    if len(sys.argv) != 2:
        print("Usage: python Assembler.py File.asm")
        sys.exit(1)
    path = sys.argv[1]
    if not os.path.isfile(path):
        print("Error: file '%s' not found" % path)
        sys.exit(1)
    out, errors = assemble(path)
    if errors:
        for e in errors:
            print(e)
        print("Assembly failed: %d error(s). No .hack file written." % len(errors))
        sys.exit(1)
    outpath = os.path.splitext(path)[0] + ".hack"
    with open(outpath, "w") as f:
        f.write("\n".join(out) + "\n")
    print("OK: wrote %s (%d instructions)" % (outpath, len(out)))


if __name__ == "__main__":
    main()
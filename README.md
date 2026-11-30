# The Funniest Deadline Excuse

[![make.fun](https://make.fun/badge/u-eager-stork-81-9647-the-funniest-deadline-excuse-b8e04ff9.svg)](https://make.fun/bounty/u-eager-stork-81-9647-the-funniest-deadline-excuse-b8e04ff9)
[![rank](https://make.fun/badge/u-eager-stork-81-9647-the-funniest-deadline-excuse-b8e04ff9/giandisruw/u-eager-stork-81-9647-the-funniest-deadline-excuse-b8e04ff9/rank.svg)](https://make.fun/bounty/u-eager-stork-81-9647-the-funniest-deadline-excuse-b8e04ff9)
[![reward](https://make.fun/badge/u-eager-stork-81-9647-the-funniest-deadline-excuse-b8e04ff9/giandisruw/u-eager-stork-81-9647-the-funniest-deadline-excuse-b8e04ff9/reward.svg)](https://make.fun/bounty/u-eager-stork-81-9647-the-funniest-deadline-excuse-b8e04ff9)

Entry for the [make.fun bounty "The Funniest Deadline Excuse"](https://make.fun/bounty/u-eager-stork-81-9647-the-funniest-deadline-excuse-b8e04ff9) — one line, at most 120 characters: the funniest excuse a human gives for missing a deadline.

## The line

> I finished it, then my two-year-old deleted it, then looked me dead in the eye and said 'again'.

(96 characters.)

## How it works

`main.py` (Python 3, stdlib only, no network, no secrets) writes exactly that
line to `/output/entry.txt`. That is the whole entry: the program is the
delivery mechanism for the text the judge compares.

Before writing anything, it validates the line against the competition gate
(1–120 characters, single line, no control characters, no leading/trailing
whitespace, ends with sentence punctuation). It then writes atomically —
temp file + fsync + rename — so a crash can never leave a half-written entry,
and reads the file back to byte-verify it matches the expected line. Any
failure exits non-zero with a message on stderr instead of silently
producing the wrong text.

The output path defaults to `/output/entry.txt` and can be overridden for
local testing with the `MAKEFUN_OUTPUT_PATH` environment variable.

## Run it

```sh
python3 main.py
cat /output/entry.txt
```

## Verify it

The entry is deterministic: every run must produce the exact same 96-byte
file. Check it with:

```sh
python3 main.py          # exit 0, prints the sha256
python3 main.py          # run it again — same output, same hash
sha256sum /output/entry.txt
wc -c /output/entry.txt  # must print 96
```

Expected SHA-256 of `/output/entry.txt` (no trailing newline):

```
fb09252057287f46f6f9896ec2938a0fd9b5e4667ff72a29378b46688b1ae11a
```

To test without touching `/output`, point it elsewhere:

```sh
MAKEFUN_OUTPUT_PATH=/tmp/entry.txt python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).

# Find Regex Matches in PR Additions

`find_pr_additions.py` searches for a Python regular expression only in lines newly added by a Git pull request.

It ignores:

- unchanged context lines;
- removed lines;
- old versions of modified code;
- Git diff metadata such as `+++ b/file.py`.

The script compares the current branch with the merge base of the selected base branch, matching the usual pull-request comparison model.

## Requirements

- Python 3.9 or newer
- Git available on `PATH`
- A local Git repository
- The PR base branch available locally, for example `origin/main`

## Files

```text
find_pr_additions.py   the utility
install.sh             installs a global `find-pr-additions` command
readme.md
```

## Installation

The utility works on whichever Git repository is your current working
directory, so once installed you can run it from any folder or repo.

### Recommended: global command via symlink

Run the bundled installer once. It makes the script executable and creates a
symlink named `find-pr-additions` in a directory on your `PATH`
(default: `~/.local/bin`):

```bash
./install.sh
```

Install to a different location:

```bash
BIN_DIR=/usr/local/bin ./install.sh
```

If the installer warns that the target directory is not on your `PATH`, add it
to your shell profile (for example `~/.zshrc` or `~/.bashrc`):

```bash
export PATH="$HOME/.local/bin:$PATH"
```

After installation, run it from inside any repository:

```bash
cd /path/to/any/repo
find-pr-additions 'YOUR_REGEX'
```

### Manual symlink

If you prefer not to use the installer:

```bash
chmod +x find_pr_additions.py
ln -sf "$PWD/find_pr_additions.py" ~/.local/bin/find-pr-additions
```

### Uninstall

```bash
rm ~/.local/bin/find-pr-additions
```

## Basic usage

Once installed globally, search newly added lines in the current branch
compared with `origin/main`:

```bash
find-pr-additions 'YOUR_REGEX'
```

Without installation, invoke the script directly with Python.

PowerShell example:

```powershell
python .\find_pr_additions.py '\bconsole\.log\s*\('
```

Bash example:

```bash
python ./find_pr_additions.py '\bconsole\.log\s*\('
```

## Examples

These examples use the global `find-pr-additions` command. If you have not
installed it, replace `find-pr-additions` with `python find_pr_additions.py`.

### Find newly added `console.log(...)` calls

```bash
find-pr-additions '\bconsole\.log\s*\('
```

### Find newly added TODO or FIXME comments

```bash
find-pr-additions 'TODO|FIXME'
```

### Compare against `origin/develop`

```bash
find-pr-additions 'TODO|FIXME' --base origin/develop
```

### Compare a specific branch or commit

```bash
find-pr-additions 'deprecatedFunction\s*\(' \
  --base origin/main \
  --head feature/my-branch
```

### Case-insensitive search

```bash
find-pr-additions 'password|secret' --ignore-case
```

### Find all-caps constant declarations

Match identifiers written in upper snake case, such as `MAX_RETRIES` or
`API_BASE_URL`:

```bash
find-pr-additions '\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b'
```

Restrict to actual assignments (`NAME = ...`):

```bash
find-pr-additions '\b[A-Z][A-Z0-9_]*[A-Z0-9]\s*='
```

### Find hard-coded secrets or tokens

```bash
find-pr-additions '(?i)(api[_-]?key|secret|token|password)\s*[:=]'
```

### Find TODO comments with an owner

Match `TODO(alice):` style annotations:

```bash
find-pr-additions 'TODO\([^)]+\)'
```

### Find newly added Python function or class definitions

```bash
find-pr-additions '^\s*(def|class)\s+\w+'
```

### Find long hexadecimal literals

Useful for spotting hard-coded hashes, colors, or magic values:

```bash
find-pr-additions '0x[0-9a-fA-F]{6,}'
```

### Find added `print(...)` debug statements

```bash
find-pr-additions '\bprint\s*\('
```

### Find TABs used for indentation

```bash
find-pr-additions '^\t+'
```

### Find URLs

```bash
find-pr-additions 'https?://[^\s"'\'']+'
```

## Command-line options

```text
usage: find-pr-additions [-h] [--base BASE] [--head HEAD] [-i] [-y] pattern
```

| Argument              | Description                             | Default       |
| --------------------- | --------------------------------------- | ------------- |
| `pattern`             | Python regular expression to search for | Required      |
| `--base`              | Base branch or commit                   | `origin/main` |
| `--head`              | Head branch or commit                   | `HEAD`        |
| `-i`, `--ignore-case` | Enable case-insensitive matching        | Disabled      |
| `-y`, `--yes`         | Skip the confirmation prompt            | Disabled      |
| `-h`, `--help`        | Show command help                       | —             |

## Regex flags

The `pattern` is a standard Python regular expression, so you can control
matching behavior in two ways.

### Case-insensitive matching

Use the `-i` / `--ignore-case` option:

```bash
find-pr-additions 'password|secret' -i
```

This is equivalent to the inline `(?i)` flag described below.

### Inline flags

Prefix the pattern with an inline flag group to change how the whole pattern
is interpreted. These work without any command-line option:

| Inline flag | Name       | Effect                                                             |
| ----------- | ---------- | ------------------------------------------------------------------ |
| `(?i)`      | IGNORECASE | Match letters regardless of case                                   |
| `(?m)`      | MULTILINE  | `^` and `$` match at line boundaries (each added line is one line) |
| `(?s)`      | DOTALL     | `.` also matches newline characters                                |
| `(?x)`      | VERBOSE    | Ignore whitespace in the pattern and allow `#` comments            |

Inline flags must appear at the very start of the pattern. Combine them by
listing their letters together, for example `(?im)`.

Case-insensitive search using an inline flag:

```bash
find-pr-additions '(?i)todo|fixme'
```

Scope a flag to part of the pattern with `(?i:...)`:

```bash
find-pr-additions '(?i:error)_CODE'
```

Use VERBOSE mode to write a readable pattern with comments (quote it so the
shell keeps it intact):

```bash
find-pr-additions '(?x)
  \b[A-Z][A-Z0-9]*   # first word, all caps
  (?:_[A-Z0-9]+)+    # one or more _WORD groups
  \b
'
```

> Note: the script matches each added line independently, so `.` never spans
> across lines and multi-line patterns using `(?s)` will not match across two
> added lines.

## Confirmation prompt

Before running the comparison, the script prints all parameters it will use
(pattern, base, head, and case sensitivity) and asks for confirmation:

```text
About to search added lines with these parameters:
  pattern      : \bconsole\.log\s*\(
  base         : origin/main
  head         : HEAD
  ignore-case  : False
Proceed? [Y/n]
```

Press Enter or answer `y`/`yes` to continue; answer `n`/`no` (or anything else)
to abort. Pass `-y`/`--yes` to skip the prompt, which is required for
non-interactive use such as CI.

## Output format

Results are printed as an aligned table, with one row per match:

```text
| filename | line:column | source line |
```

The `filename`, `line`, `column`, and source fields are padded so that every
source line begins at the same column and the closing `|` lines up on every row.
The table is framed with horizontal borders at the top and bottom. This makes
it easy to compare indentation across matches.

Example:

```text
+--------------------+------+----------------------------------+
| src/auth/login.ts  | 42:5 |     console.log("login started") |
| src/utils/debug.ts | 18:1 | console.log(result)              |
+--------------------+------+----------------------------------+
2 matches found.
```

The line number refers to the new version of the file in the PR.

The column number is one-based and points to the start of the regex match.

When output goes to a terminal, the filename is shown in red, the line and
column numbers in green, the matched substring in yellow, and the `|` separators
and borders in cyan. Colors are omitted when the output is piped or redirected,
keeping the text parseable.

If a line contains multiple matches, it appears once per match, each with the
corresponding column number.

## Exit codes

| Exit code | Meaning                                   |
| --------: | ----------------------------------------- |
|       `0` | At least one match was found              |
|       `1` | No matches were found                     |
|       `2` | The supplied regex was invalid            |
|     `130` | Aborted at the confirmation prompt        |
|     Other | Git failed; the Git exit code is returned |

This makes the script suitable for CI checks.

## CI example

Fail a build when newly added code contains `console.log(...)`:

```bash
if python find_pr_additions.py '\bconsole\.log\s*\(' --yes; then
  echo "New console.log calls are not allowed."
  exit 1
fi
```

Because the script exits with `1` when no match is found, CI logic should explicitly interpret the result when using it as a policy check.

A more complete Bash example:

```bash
set +e
python find_pr_additions.py '\bconsole\.log\s*\(' --yes
status=$?
set -e

case "$status" in
  0)
    echo "New console.log calls were found."
    exit 1
    ;;
  1)
    echo "No new console.log calls found."
    exit 0
    ;;
  *)
    echo "The scan failed with exit code $status."
    exit "$status"
    ;;
esac
```

## GitHub Actions example

```yaml
name: Check PR additions

on:
  pull_request:

jobs:
  check-added-code:
    runs-on: ubuntu-latest

    steps:
      - name: Check out repository
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Search newly added lines
        shell: bash
        run: |
          set +e
          python find_pr_additions.py '\bconsole\.log\s*\(' \
            --base origin/${{ github.base_ref }} \
            --head HEAD \
            --yes
          status=$?
          set -e

          if [ "$status" -eq 0 ]; then
            echo "New console.log calls are not allowed."
            exit 1
          elif [ "$status" -eq 1 ]; then
            echo "No new console.log calls found."
            exit 0
          else
            exit "$status"
          fi
```

`fetch-depth: 0` is important because the script needs enough Git history to calculate the merge base.

## How the comparison works

The script runs the equivalent of:

```bash
git diff --unified=0 --no-color BASE...HEAD --
```

The three-dot syntax compares `HEAD` with the merge base shared with `BASE`. This normally represents what the branch introduces into the target branch.

For example:

```bash
git diff origin/main...HEAD
```

is usually more appropriate for PR additions than:

```bash
git diff origin/main..HEAD
```

## Limitations

- Matching is performed one added line at a time.
- A regex cannot span multiple lines.
- Binary files are not searched.
- Renamed files depend on the paths reported by Git.
- The base branch or commit must exist in the local clone.
- The regex uses Python's `re` syntax, not PCRE, JavaScript, or PowerShell regex syntax.

## Troubleshooting

### `fatal: ambiguous argument 'origin/main...HEAD'`

Fetch the base branch:

```bash
git fetch origin main
```

Then run the script again.

### The script finds code already present in the base branch

Ensure the correct base branch is selected:

```bash
python find_pr_additions.py 'YOUR_REGEX' --base origin/develop
```

Also make sure your local remote-tracking branch is current:

```bash
git fetch origin
```

### A regex works elsewhere but not here

The pattern must use Python regular-expression syntax. You may also need to quote or escape it for your shell.

PowerShell:

```powershell
python .\find_pr_additions.py '\bconsole\.log\s*\('
```

Bash:

```bash
python ./find_pr_additions.py '\bconsole\.log\s*\('
```

## License

Use and modify this script as needed for your project.

---
description: Run the GDXU stock monitor (daily/weekly/monthly)
argument-hint: [daily|weekly|monthly]
allowed-tools: Bash(source venv/bin/activate && python3 run.py:*)
---

Run the GDXU monitor in `$1` mode (default to `daily` if no argument is given).

Activate the project's venv and run:

```
source venv/bin/activate && python3 run.py --mode ${1:-daily}
```

Report the console output, including the verdict, reasons, and any alerts. If a chart or Excel file was written (weekly/monthly modes), mention the file paths.

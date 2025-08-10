# 📊 Gradebook Reporter

Small, practical CLI to turn a grade CSV into summaries + a distribution plot.  
Works with **long** or **wide** formats.

## Input formats
**Long format**
```
student,assignment,score,max_score
Ana,A1,85,100
Ana,A2,90,100
Ben,A1,72,100
```
**Wide format**
```
student,A1,A2,A3
Ana,85,90,88
Ben,72,65,80
```

## Outputs
- `per_student_summary.csv` — total points, overall %, letter grade
- `per_assignment_summary.csv` — average % per assignment
- `grade_distribution.png` — histogram of overall %

## Run
```bash
pip install -r requirements.txt
python report.py examples/grades_long.csv
# or
python report.py examples/grades_wide.csv --max-score 100
```
Write to another folder:
```bash
python report.py examples/grades_long.csv --outdir out/
```

## Notes
- Non-numeric cells become 0 (e.g., missing). Percentages are clipped to [0,1].
- Letter grade thresholds follow a standard US scale; tweak in code if needed.

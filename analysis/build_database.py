"""
Build a SQLite database from the frozen CSV, so the data can be browsed and queried
(Naima Zahur, 2530-6002).

Why this exists
---------------
The study's data lives in one CSV file, which is awkward to look at: 4,000 rows and
51 columns. A SQLite database is the same data in a form you can open in VS Code and
ask questions of, one question per query, without changing anything. Nothing in the
analysis reads this database: the analysis scripts read the CSV directly, so the
database can be deleted and rebuilt at any time without affecting a single result.

What it makes
-------------
    projects      all 4,000 projects, one row each, columns typed (numbers as numbers)
    it_projects   a view: just the 1,381 IT projects the study models
    risk_counts   a view: how many IT projects sit at each risk level
    factors       one row per factor: its name, whether it is a number or a category,
                  and whether the study treats it as a risk the manager can act on

Usage
-----
    python3 analysis/build_database.py
    python3 analysis/build_database.py --csv data/project_risk_raw_dataset.csv \
                                       --out data/project_risk.sqlite

Standard library only. Takes about a second.
"""
import argparse, csv, os, sqlite3, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# The 23 factors recorded as words rather than numbers. Everything else in the file
# is a number, apart from Project_ID and Project_Type.
TEXT_COLUMNS = {
    'Project_ID', 'Project_Type', 'Methodology_Used', 'Team_Experience_Level',
    'Project_Phase', 'Requirement_Stability', 'Regulatory_Compliance_Level',
    'Technology_Familiarity', 'Stakeholder_Engagement_Level', 'Executive_Sponsorship',
    'Funding_Source', 'Priority_Level', 'Project_Manager_Experience',
    'Org_Process_Maturity', 'Data_Security_Requirements', 'Key_Stakeholder_Availability',
    'Tech_Environment_Stability', 'Contract_Type', 'Resource_Contention_Level',
    'Industry_Volatility', 'Client_Experience_Level', 'Change_Control_Maturity',
    'Risk_Management_Maturity', 'Team_Colocation', 'Documentation_Quality',
    'Risk_Level',
}

# Factors the study treats as levers: the project manager can do something about them.
# Taken from the risk-item crosswalk used in the analysis.
LEVERS = {
    'Team_Turnover_Rate', 'Schedule_Pressure', 'Change_Request_Frequency',
    'Requirement_Stability', 'External_Dependencies_Count', 'Communication_Frequency',
    'Stakeholder_Engagement_Level', 'Org_Process_Maturity', 'Documentation_Quality',
    'Change_Control_Maturity', 'Risk_Management_Maturity', 'Technical_Debt_Level',
    'Team_Colocation', 'Resource_Contention_Level', 'Key_Stakeholder_Availability',
    'Cross_Functional_Dependencies', 'Technology_Familiarity', 'Team_Experience_Level',
}


def looks_like_integer(values):
    """True when every value in the column is a whole number written without a point."""
    for v in values:
        if v == '':
            continue
        try:
            int(v)
        except ValueError:
            return False
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--csv', default=os.path.join(ROOT, 'data', 'project_risk_raw_dataset.csv'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'data', 'project_risk.sqlite'))
    args = ap.parse_args()

    if not os.path.exists(args.csv):
        sys.exit('cannot find the data file: ' + args.csv)

    with open(args.csv, newline='', encoding='utf-8') as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        sys.exit('the data file is empty: ' + args.csv)
    columns = list(rows[0])

    # Decide a type for each column: text, whole number, or number with a decimal point.
    types = {}
    for c in columns:
        if c in TEXT_COLUMNS:
            types[c] = 'TEXT'
        else:
            values = [r[c] for r in rows]
            types[c] = 'INTEGER' if looks_like_integer(values) else 'REAL'

    def convert(column, value):
        if value == '':
            return None
        if types[column] == 'INTEGER':
            return int(value)
        if types[column] == 'REAL':
            return float(value)
        return value

    if os.path.exists(args.out):
        os.remove(args.out)
    db = sqlite3.connect(args.out)
    db.execute('PRAGMA journal_mode = DELETE')     # one file, no sidecars

    cols_sql = ',\n  '.join(
        f'"{c}" {types[c]}' + (' PRIMARY KEY' if c == 'Project_ID' else '')
        for c in columns)
    db.execute(f'CREATE TABLE projects (\n  {cols_sql}\n)')
    db.executemany(
        'INSERT INTO projects VALUES (' + ','.join('?' * len(columns)) + ')',
        [[convert(c, r[c]) for c in columns] for r in rows])

    db.execute('CREATE INDEX ix_projects_type_risk ON projects (Project_Type, Risk_Level)')

    # The 1,381 projects the study actually models.
    db.execute('CREATE VIEW it_projects AS SELECT * FROM projects WHERE Project_Type = \'IT\'')

    # How the four risk levels are spread across those projects.
    db.execute("""
        CREATE VIEW risk_counts AS
        SELECT Risk_Level AS risk_level,
               COUNT(*)   AS projects,
               ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM it_projects), 1) AS percent
        FROM it_projects
        GROUP BY Risk_Level
        ORDER BY CASE Risk_Level WHEN 'Low' THEN 1 WHEN 'Medium' THEN 2
                                 WHEN 'High' THEN 3 ELSE 4 END
    """)

    # A plain list of the factors, so you can see at a glance what is in the file.
    db.execute("""CREATE TABLE factors (
        factor TEXT PRIMARY KEY, kind TEXT, is_lever INTEGER, position INTEGER)""")
    db.executemany('INSERT INTO factors VALUES (?,?,?,?)', [
        (c, 'category' if types[c] == 'TEXT' else 'number', 1 if c in LEVERS else 0, i + 1)
        for i, c in enumerate(columns)
        if c not in ('Project_ID', 'Project_Type', 'Risk_Level')])

    db.commit()

    n_all = db.execute('SELECT COUNT(*) FROM projects').fetchone()[0]
    n_it = db.execute('SELECT COUNT(*) FROM it_projects').fetchone()[0]
    print(f'wrote {os.path.relpath(args.out, ROOT)}')
    print(f'  projects      {n_all} rows, {len(columns)} columns')
    print(f'  it_projects   {n_it} rows (the projects the study models)')
    for level, projects, percent in db.execute('SELECT * FROM risk_counts'):
        print(f'  {level:<9} {projects:>5} projects  {percent:>5}%')
    db.close()


if __name__ == '__main__':
    main()

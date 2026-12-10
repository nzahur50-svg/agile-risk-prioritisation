"""Create a realistic sample Jira CSV export for the dashboard's import demo.

The project ("SHOP", an e-commerce replatform) is deliberately a project under
strain: high sprint spillover, two people who left, work blocked by another
team, and a current sprint running behind. Nothing here is real company data.

    python3 analysis/make_sample_jira_export.py dashboard/sample-jira-export.csv
"""
import csv, random, sys
from datetime import date, timedelta

OUT = sys.argv[1] if len(sys.argv) > 1 else "dashboard/sample-jira-export.csv"
rng = random.Random(11)

TODAY = date(2026, 12, 11)
SPRINT_LEN = 14
N_SPRINTS = 6
# Sprint 6 is the active one and is 9 days in.
S1_START = TODAY - timedelta(days=9) - timedelta(days=SPRINT_LEN * (N_SPRINTS - 1))
sprints = [(f"SHOP Sprint {i+1}", S1_START + timedelta(days=SPRINT_LEN * i)) for i in range(N_SPRINTS)]
CURRENT = sprints[-1][0]

PEOPLE = ["Ayesha Khan", "Daniel Roth", "Priya Nair", "Tomas Vega", "Mei Lin",
          "Omar Haddad", "Sara Novak", "Ben Carter", "Lucia Ferrari"]
LEAVERS = {"Ben Carter", "Lucia Ferrari"}      # no activity in the last two sprints
PM = "Ayesha Khan"
COMPONENTS = ["Checkout", "Catalogue", "Payments", "Search", "Account", "Infrastructure"]

FEATURES = [
    "Guest checkout flow", "Saved card tokenisation", "Product facet search",
    "Basket merge on login", "Address autocomplete", "Order history page",
    "Promo code engine", "Stock reservation", "Returns portal", "Wishlist sync",
    "Catalogue bulk import", "Price rounding rules", "Delivery slot picker",
    "VAT per region", "Email receipt template", "Refund approval queue",
    "Abandoned basket job", "Product image pipeline", "Category tree editor",
    "Search synonym list", "Account deletion flow", "Loyalty points balance",
    "Gift card redemption", "Multi-currency display", "Subscription renewal",
]
CHORES = ["Upgrade ORM to 6.x", "Replace legacy pricing module", "Remove dead promo code",
          "Split monolith billing package", "Add retry to payment webhook",
          "Migrate session store", "Tidy checkout CSS", "Delete unused endpoints",
          "Refactor basket service", "Cache category tree"]
BUGS = ["Basket total wrong with promo", "Checkout 500 on expired card", "Search returns deleted items",
        "Duplicate order on retry", "VAT missing for IE", "Stock goes negative",
        "Login loop on Safari", "Refund amount off by rounding", "Slow catalogue page",
        "Email receipt missing lines", "Address field truncated", "Timeout on bulk import"]

rows = []
n = 0
def key():
    global n
    n += 1
    return f"SHOP-{100 + n}"

def iso(d):
    return d.strftime("%d/%b/%y %I:%M %p").lstrip("0")

def add(issue):
    rows.append(issue)

# ---------------------------------------------------------------- discovery
# Backlog written up front, during discovery, well before sprint 1.
DISCOVERY = date(2026, 5, 10)
PROJECT_DUE = date(2027, 4, 30)

def make(summary, itype, created, sprint_idx, points, component, labels,
         done, assignee, comments, due=None, blocked_by=None, extra_sprint=None):
    sprint_name = sprints[sprint_idx][0] if sprint_idx is not None else ""
    start = sprints[sprint_idx][1] if sprint_idx is not None else created
    resolved = ""
    status, cat = "To Do", "To Do"
    if done:
        # resolved somewhere inside its sprint
        r = start + timedelta(days=rng.randint(2, SPRINT_LEN - 1))
        if r > TODAY:
            r = TODAY - timedelta(days=rng.randint(0, 2))
        resolved = iso(r)
        status, cat = "Done", "Done"
    elif sprint_idx is not None and sprints[sprint_idx][0] == CURRENT:
        status, cat = rng.choice([("In Progress", "In Progress"), ("In Review", "In Progress"),
                                  ("To Do", "To Do"), ("Blocked", "In Progress")]), None
        status, cat = status if isinstance(status, str) else status[0], cat
        if isinstance(status, tuple):
            status, cat = status
    if not done and cat is None:
        cat = "In Progress"
    updated = max(created, start) + timedelta(days=rng.randint(0, 6))
    if updated > TODAY:
        updated = TODAY
    return {
        "Issue key": key(), "Issue Type": itype, "Status": status, "Status Category": cat,
        "Priority": rng.choices(["Highest", "High", "Medium", "Low"], [1, 4, 6, 2])[0],
        "Summary": summary, "Assignee": assignee, "Reporter": PM,
        "Created": iso(created), "Updated": iso(updated), "Resolved": resolved,
        "Due Date": due.strftime("%d/%b/%y") if due else "",
        "Project key": "SHOP", "Component/s": component,
        "Custom field (Story Points)": points, "Labels": labels,
        "Sprint": sprint_name, "Sprint2": extra_sprint or "",
        "Inward issue link (is blocked by)": blocked_by or "",
        "Comments": comments,
    }

# ---- sprints 1 to 5: completed work, with spillover and scope creep -------
planned_per_sprint = [9, 9, 10, 10, 10]
for si in range(5):
    sprint_start = sprints[si][1]
    for j in range(planned_per_sprint[si]):
        # ~32% of issues are created after their sprint started: scope added mid-sprint
        late = rng.random() < 0.32
        created = (sprint_start + timedelta(days=rng.randint(1, 10))) if late else \
                  (DISCOVERY + timedelta(days=rng.randint(0, 80)))
        if created > TODAY:
            created = TODAY
        is_chore = rng.random() < 0.3
        summary = rng.choice(CHORES if is_chore else FEATURES)
        labels = "tech-debt" if is_chore else rng.choice(["", "", "frontend", "backend"])
        # ~28% spill over into the next sprint
        spill = rng.random() < 0.28 and si < 4
        done = not spill or rng.random() < 0.55
        add(make(summary, "Story" if not is_chore else "Task", created, si,
                 rng.choice([1, 2, 3, 3, 5, 5, 8]), rng.choice(COMPONENTS), labels,
                 done, (sorted(LEAVERS)[j % 2] if (si < 2 and j % 3 == 0)
                        else rng.choice([p for p in PEOPLE if p not in LEAVERS])),
                 rng.randint(0, 5),
                 extra_sprint=sprints[si + 1][0] if spill else None))

# ---- bugs across the project --------------------------------------------
for i, b in enumerate(BUGS):
    si = rng.randint(0, 5)
    created = sprints[si][1] + timedelta(days=rng.randint(0, 12))
    if created > TODAY:
        created = TODAY
    add(make(b, "Bug", created, si, rng.choice([1, 2, 3]), rng.choice(COMPONENTS),
             "", si < 5 or rng.random() < 0.4,
             rng.choice([p for p in PEOPLE if p not in LEAVERS]), rng.randint(1, 7)))
    rows[-1]["Priority"] = rng.choices(["Highest", "High", "Medium"], [2, 4, 2])[0]

# ---- current sprint: behind, and partly blocked by another team ----------
cur_start = sprints[5][1]
for j in range(11):
    late = rng.random() < 0.35
    created = (cur_start + timedelta(days=rng.randint(1, 8))) if late else \
              (DISCOVERY + timedelta(days=rng.randint(0, 100)))
    blocked = "PAY-" + str(rng.randint(40, 70)) if j < 3 else None
    is_chore = rng.random() < 0.35
    add(make(rng.choice(CHORES if is_chore else FEATURES), "Task" if is_chore else "Story",
             created, 5, rng.choice([2, 3, 5, 5, 8]), rng.choice(COMPONENTS),
             "tech-debt" if is_chore else "", j < 3,
             rng.choice([p for p in PEOPLE if p not in LEAVERS]), rng.randint(0, 4),
             due=cur_start + timedelta(days=rng.randint(4, 13)) if j % 3 == 0 else None,
             blocked_by=blocked))

# ---- a few overdue open issues outside the sprint ------------------------
for j in range(4):
    created = DISCOVERY + timedelta(days=rng.randint(20, 120))
    add(make(rng.choice(FEATURES), "Story", created, None, rng.choice([3, 5, 8]),
             rng.choice(COMPONENTS), "", False,
             rng.choice([p for p in PEOPLE if p not in LEAVERS]), rng.randint(0, 3),
             due=TODAY - timedelta(days=rng.randint(3, 25))))

# ---- the project-level epic carries the overall due date -----------------
add(make("E-commerce replatform", "Epic", DISCOVERY, None, "", "Checkout", "",
         False, PM, 9, due=PROJECT_DUE))

# ------------------------------------------------------------------ write
MAXC = max(r["Comments"] for r in rows)
header = ["Issue key", "Issue Type", "Status", "Status Category", "Priority", "Summary",
          "Assignee", "Reporter", "Created", "Updated", "Resolved", "Due Date",
          "Project key", "Component/s", "Custom field (Story Points)", "Labels",
          "Sprint", "Sprint", "Inward issue link (is blocked by)"] + ["Comment"] * MAXC

with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(header)
    for r in rows:
        w.writerow([r["Issue key"], r["Issue Type"], r["Status"], r["Status Category"],
                    r["Priority"], r["Summary"], r["Assignee"], r["Reporter"],
                    r["Created"], r["Updated"], r["Resolved"], r["Due Date"],
                    r["Project key"], r["Component/s"], r["Custom field (Story Points)"],
                    r["Labels"], r["Sprint"], r["Sprint2"],
                    r["Inward issue link (is blocked by)"]] +
                   [f"{PM};comment text" for _ in range(r["Comments"])] +
                   [""] * (MAXC - r["Comments"]))

print(f"{OUT}: {len(rows)} issues, {len(header)} columns, sprints {sprints[0][0]}..{CURRENT}")

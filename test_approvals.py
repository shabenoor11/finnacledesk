import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import approvals
claims = approvals.waiting_claims()
print(f"{len(claims)} claim(s) waiting for the manager:")
for claim in claims:
    print()
    print(f"{claim['claim_id']}  {claim['employee_name']} ({claim['employee_id']})")
    amount = f"Rs {claim['amount']}"
    print(f"  {claim['vendor']}, {claim['expense_date']}, {amount}, {claim['category']}")
    for check in claim['failed_checks']:
        print(f"  Failed: {check['rule_id']} {check['name']} ({check['checked']})")
    if claim['links']['expired']:
        print("  Links expired")
    else:
        print(f"  Approve: {claim['links']['approve_link']}")
        print(f"  Reject:  {claim['links']['reject_link']}")

with open("approval_links.txt", "w", encoding="utf-8") as f:
    if claims:
        f.write(f"Approve link: {claims[0]['links']['approve_link']}\n")
        f.write(f"Reject link: {claims[0]['links']['reject_link']}\n")

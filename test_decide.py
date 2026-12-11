"""Test the decide command with approval links."""
import approvals

# Get a waiting claim
claims = approvals.waiting_claims()
if not claims:
    print("No claims waiting. Need to file RC-10 as E013 first.")
else:
    claim = claims[0]
    approve_link = claim['links']['approve_link']
    
    print(f"Testing with claim: {claim['claim_id']}")
    print(f"Approve link: {approve_link}")
    print()
    
    # Extract token from link
    token = approvals.token_from_link(approve_link)
    
    # First decide
    print("First decision:")
    result1 = approvals.decide(token)
    msg1 = approvals.result_message(result1)
    print(f"  {msg1}")
    
    # Second decide (should be "already")
    print("\nSecond decision (same link):")
    result2 = approvals.decide(token)
    msg2 = approvals.result_message(result2)
    print(f"  {msg2}")
    
    print("\nTest complete!")
    with open("decide_test_result.txt", "w") as f:
        f.write(f"First: {msg1}\n")
        f.write(f"Second: {msg2}\n")

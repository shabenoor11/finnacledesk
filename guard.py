"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 1 ✓: Import re module (done above)
    # Step 2 ✓: Define regex pattern for staff IDs (E followed by 3 digits, case-insensitive)
    pattern = r'\b[Ee]\d{3}\b'
    
    # Step 3 ✓: Find all staff IDs in the text
    found_ids = re.findall(pattern, text)
    
    # Step 4 ✓: Loop through found IDs and compare with asker_id (case-insensitive)
    for found_id in found_ids:
        if found_id.upper() != asker_id.upper():
            # Step 5 ✓: Return refusal if a different ID is found
            return {
                "title": "Access denied",
                "reason": f"You can only view your own information. Questions about other employees' data are not allowed."
            }
    
    # Step 6 ✓: Return None if no other IDs found
    return None

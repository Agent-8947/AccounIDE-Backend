import sys
import os
import json

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'mcp'))
from server import handle_submit_proposal as submit_proposal
from server import handle_get_pending_proposals as get_pending_proposals
from server import handle_approve_proposal as approve_proposal
from server import handle_generate_document as generate_document

def test_workflow():
    print("--- 1. Reading Test Statement ---")
    with open("test_statement.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"Statement {data['statement_id']} loaded with {len(data['transactions'])} transactions.\n")

    print("--- 2. Submitting Proposals (Agent Action) ---")
    for tx in data['transactions']:
        debit = "51" if tx['type'] == "receipt" else "60"
        credit = "62" if tx['type'] == "receipt" else "51"
        desc = tx['purpose']
        amt = tx['amount']
        
        doc_type = "akt" if "услуг" in desc.lower() else "nakladna"
        tax = "ст. 138 ПКУ" if "услуг" in desc.lower() else "ст. 292 ПКУ"
        
        doc_path = generate_document(doc_type=doc_type, counterparty="ТОВ 'Клієнт'", amount=amt, description=desc)
        print(f"Generated Document: {doc_path}")
        
        res = submit_proposal(debit_account=debit, credit_account=credit, amount=amt, description=desc, document=doc_path, tax_code=tax)
        print(f"Agent result: {res}")
    
    print("\n--- 3. Fetching Pending Proposals (User UI) ---")
    pending = get_pending_proposals()
    print(f"Found {len(pending)} pending proposals.")
    for p in pending:
        print(f" - {p['id']}")
        
    print("\n--- 4. Approving Proposals (User Action) ---")
    for p in pending:
        res = approve_proposal(p['id'])
        print(f"Approval result: {res}")
        
    print("\n--- 5. Verifying Pending Count ---")
    pending_after = get_pending_proposals()
    print(f"Found {len(pending_after)} pending proposals after approval.")
    
    if len(pending_after) == 0:
        print("\nWorkflow completed successfully! Check ledger/main.beancount.")

if __name__ == "__main__":
    test_workflow()

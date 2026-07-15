import os
import re
import uuid
import datetime
from fastmcp import FastMCP

mcp = FastMCP("AccounIDE-MCP-Server")

LEDGER_DIR = os.path.join(os.path.dirname(__file__), "..", "ledger")
MAIN_LEDGER = os.path.join(LEDGER_DIR, "main.beancount")
PENDING_LEDGER = os.path.join(LEDGER_DIR, "pending.beancount")

DOC_DIR = os.path.join(os.path.dirname(__file__), "..", "documents")
DOC_TEMPLATES = os.path.join(DOC_DIR, "templates")
DOC_GENERATED = os.path.join(DOC_DIR, "generated")
os.makedirs(DOC_GENERATED, exist_ok=True)

def handle_generate_document(doc_type: str, counterparty: str, amount: float, description: str) -> str:
    template_path = os.path.join(DOC_TEMPLATES, f"{doc_type}.html")
    
    if not os.path.exists(template_path):
        return f"Error: Template not found for {doc_type} at {template_path}"
        
    with open(template_path, "r", encoding="utf-8") as f:
        html = f.read()
        
    doc_id = str(uuid.uuid4()).split('-')[0].upper()
    date_str = datetime.date.today().strftime("%d.%m.%Y")
    
    html = html.replace("{{ document_id }}", doc_id)
    html = html.replace("{{ date }}", date_str)
    html = html.replace("{{ counterparty }}", counterparty)
    html = html.replace("{{ description }}", description)
    html = html.replace("{{ amount }}", f"{amount:.2f}")
    
    filename = f"{doc_type}_{doc_id}.html"
    output_path = os.path.join(DOC_GENERATED, filename)
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
        
    return f"documents/generated/{filename}"

@mcp.tool()
def generate_document(doc_type: str, counterparty: str, amount: float, description: str) -> str:
    """
    Generates a primary document (HTML) based on a template.
    doc_type: "akt" (Акт надання послуг) or "nakladna" (Видаткова накладна).
    Returns the absolute path to the generated document file.
    """
    return handle_generate_document(doc_type, counterparty, amount, description)

def map_rsbu_to_beancount(rsbu_account: str) -> str:
    mapping = {
        "51": "Assets:Bank:CurrentAccount",
        "60": "Liabilities:AccountsPayable",
        "62": "Assets:AccountsReceivable",
        "90.1": "Income:Sales",
        "26": "Expenses:Operations"
    }
    return mapping.get(rsbu_account, f"Unknown:RSBU{rsbu_account}")

def handle_submit_proposal(debit_account: str, credit_account: str, amount: float, description: str, document: str = "TBD", tax_code: str = "TBD", reference: str = "") -> str:
    proposal_id = str(uuid.uuid4())
    date_str = datetime.date.today().strftime("%Y-%m-%d")
    
    debit_b = map_rsbu_to_beancount(debit_account)
    credit_b = map_rsbu_to_beancount(credit_account)
    
    entry = f"""
; ID: {proposal_id}
{date_str} * "Counterparty" "{description}"
  document: "{document}"
  tax_code: "{tax_code}"
  {debit_b}    {amount:.2f} UAH
  {credit_b}   -{amount:.2f} UAH
"""
    with open(PENDING_LEDGER, "a", encoding="utf-8") as f:
        f.write(entry)
        
    return f"Proposal {proposal_id} submitted and written to pending.beancount"

@mcp.tool()
def submit_proposal(debit_account: str, credit_account: str, amount: float, description: str, document: str = "TBD", tax_code: str = "TBD", reference: str = "") -> str:
    """Submit a draft transaction (proposal) to pending.beancount. Requires document type and tax code justification."""
    return handle_submit_proposal(debit_account, credit_account, amount, description, document, tax_code, reference)

def handle_get_pending_proposals() -> list:
    if not os.path.exists(PENDING_LEDGER):
        return []
    
    with open(PENDING_LEDGER, "r", encoding="utf-8") as f:
        content = f.read()
        
    blocks = content.split("; ID: ")
    proposals = []
    
    for block in blocks[1:]:
        lines = block.strip().split("\n")
        proposal_id = lines[0].strip()
        proposals.append({
            "id": proposal_id,
            "raw_beancount": "; ID: " + block.strip()
        })
        
    return proposals

@mcp.tool()
def get_pending_proposals() -> list:
    """Get all pending proposals from pending.beancount."""
    return handle_get_pending_proposals()

def handle_approve_proposal(proposal_id: str) -> str:
    if not os.path.exists(PENDING_LEDGER):
        return "No pending proposals found."
        
    with open(PENDING_LEDGER, "r", encoding="utf-8") as f:
        content = f.read()
        
    blocks = content.split("; ID: ")
    new_pending = blocks[0]
    approved_block = None
    
    for block in blocks[1:]:
        if block.startswith(proposal_id):
            approved_block = "; ID: " + block.strip()
        else:
            new_pending += "; ID: " + block
            
    if not approved_block:
        return f"Proposal {proposal_id} not found."
        
    # Append to main.beancount
    with open(MAIN_LEDGER, "a", encoding="utf-8") as f:
        f.write("\n" + approved_block + "\n")
        
    # Overwrite pending.beancount
    with open(PENDING_LEDGER, "w", encoding="utf-8") as f:
        f.write(new_pending)
        
    return f"Proposal {proposal_id} approved and moved to main.beancount."

@mcp.tool()
def approve_proposal(proposal_id: str) -> str:
    """Approve a transaction, moving it from pending to main ledger."""
    return handle_approve_proposal(proposal_id)

if __name__ == "__main__":
    mcp.run()

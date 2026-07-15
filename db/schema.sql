-- Ledger Core Schema

CREATE TABLE IF NOT EXISTS chart_of_accounts (
    account_code VARCHAR(10) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL -- Asset, Liability, Equity, Revenue, Expense
);

CREATE TABLE IF NOT EXISTS proposals (
    proposal_id UUID PRIMARY KEY,
    agent_id VARCHAR(100) NOT NULL,
    debit_account VARCHAR(10) REFERENCES chart_of_accounts(account_code),
    credit_account VARCHAR(10) REFERENCES chart_of_accounts(account_code),
    amount DECIMAL(15, 2) NOT NULL,
    justification TEXT,
    status VARCHAR(20) DEFAULT 'pending', -- pending, approved, rejected
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ledger_entries (
    entry_id UUID PRIMARY KEY,
    proposal_id UUID REFERENCES proposals(proposal_id),
    debit_account VARCHAR(10) REFERENCES chart_of_accounts(account_code),
    credit_account VARCHAR(10) REFERENCES chart_of_accounts(account_code),
    amount DECIMAL(15, 2) NOT NULL,
    approved_by VARCHAR(100),
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Basic Chart of Accounts Seed
INSERT INTO chart_of_accounts (account_code, name, type) VALUES
('51', 'Расчетные счета', 'Asset'),
('60', 'Расчеты с поставщиками', 'Liability'),
('62', 'Расчеты с покупателями', 'Asset')
ON CONFLICT DO NOTHING;

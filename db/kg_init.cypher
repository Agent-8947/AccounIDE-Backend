// Knowledge Graph Initialization (Neo4j)

// Create Taxonomy Nodes
MERGE (tax:Domain {name: 'Taxation'})
MERGE (acc:Domain {name: 'Accounting Policies'})

// Create Rules
MERGE (r1:Rule {code: 'NK_RF_ART_170', title: 'НДС: Порядок отнесения сумм налога на затраты'})
MERGE (r1)-[:BELONGS_TO]->(tax)

MERGE (r2:Rule {code: 'PBU_5_01', title: 'Учет материально-производственных запасов'})
MERGE (r2)-[:BELONGS_TO]->(acc)

// Create Agent Permissions/Capabilities (Grounding)
MERGE (agent:Agent {name: 'tax-agent'})
MERGE (agent)-[:CAN_APPLY]->(r1)

MERGE (acc_agent:Agent {name: 'accounting-agent'})
MERGE (acc_agent)-[:CAN_APPLY]->(r2)

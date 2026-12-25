// The three questions the graph answers. Parameters ($...) are filled by graph_rag.py, never by string formatting.

// on_call_for_policy: who is on call for the system a policy governs?
MATCH (p:Policy {id: $policy_id})-[:GOVERNS]->(s:System)<-[:OWNS]-(t:Team)<-[:ON_CALL_FOR]-(person:Person)
RETURN p.id AS policy, s.id AS system, t.id AS team, person.id AS on_call;

// dependents_of: which systems break (directly or indirectly) if this system is down?
MATCH (down:System {id: $system})<-[:DEPENDS_ON*1..3]-(s:System)
RETURN DISTINCT s.id AS affected ORDER BY affected;

// policies_owned_by: which policies does this person own?
MATCH (person:Person {id: $person})-[:OWNS_POLICY]->(p:Policy)
RETURN p.id AS policy, p.title AS title ORDER BY policy;

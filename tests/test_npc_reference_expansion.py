import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database"

def load(name):
    return json.loads((DB / name).read_text(encoding="utf-8"))

class NpcFamilyNetworkTests(unittest.TestCase):
    def test_family_graph_has_unique_nodes_and_edges(self):
        data = load("npc_family_network.json")
        nodes = {n["entity_id"]: n for n in data["nodes"]}
        edges = data["edges"]
        self.assertEqual(len(nodes), len(data["nodes"]))
        self.assertEqual(len({e["edge_id"] for e in edges}), len(edges))
        for edge in edges:
            self.assertIn(edge["from_id"], nodes)
            self.assertIn(edge["to_id"], nodes)
            self.assertTrue(edge["source_ids"])
            self.assertTrue(edge["time_scope"])

    def test_family_graph_sources_are_registered(self):
        data = load("npc_family_network.json")
        sources = {r["source_id"] for r in load("source_registry.json")["records"]}
        for edge in data["edges"]:
            self.assertTrue(set(edge["source_ids"]).issubset(sources), edge["edge_id"])

    def test_roster_nodes_are_real_roster_entries_and_offstage_are_not_active(self):
        data = load("npc_family_network.json")
        roster = load("rosters/1991-1992.json")
        roster_ids = {p["npc_id"] for p in roster["staff"] + roster["students"]}
        for node in data["nodes"]:
            if node["node_type"] == "roster_npc":
                self.assertIn(node["entity_id"], roster_ids)
                self.assertTrue(node["active_in_1991_1992"])
            else:
                self.assertFalse(node["active_in_1991_1992"])

class NpcBehaviorReferenceTests(unittest.TestCase):
    def test_behavior_claims_have_provenance_and_time_scope(self):
        data = load("npc_behavior_reference.json")
        roster = load("rosters/1991-1992.json")
        roster_ids = {p["npc_id"] for p in roster["staff"] + roster["students"]}
        sources = {r["source_id"] for r in load("source_registry.json")["records"]}
        self.assertGreaterEqual(len(data["profiles"]), 5)
        for profile in data["profiles"]:
            self.assertIn(profile["npc_id"], roster_ids)
            for field in ("traits", "goals", "fears", "habits"):
                for claim in profile[field]:
                    self.assertTrue(claim["source_ids"])
                    self.assertTrue(set(claim["source_ids"]).issubset(sources))
                    self.assertTrue(claim["time_scope"])
                    self.assertIn(claim["evidence_type"], {"explicit_canon", "official_supplement", "simulation_policy"})

    def test_behavior_unknowns_are_explicit(self):
        data = load("npc_behavior_reference.json")
        for profile in data["profiles"]:
            self.assertIn("unknown_dimensions", profile)
            self.assertIsInstance(profile["unknown_dimensions"], list)

class NpcKnowledgePolicyTests(unittest.TestCase):
    def test_knowledge_item_requires_provenance_fields(self):
        template = load("npc_knowledge_policy.json")["knowledge_item_template"]
        required = {
            "knowledge_id", "owner_npc_id", "claim", "knowledge_type",
            "acquisition_channel", "source_event_id", "source_person_id",
            "source_document_id", "acquired_at", "confidence",
            "verification_status", "is_secret", "disclosure_scope",
            "inference_basis", "expires_at", "correction_of"
        }
        self.assertTrue(required.issubset(template))

    def test_secret_and_player_action_isolation_rules_exist(self):
        data = load("npc_knowledge_policy.json")
        ids = {r["rule_id"] for r in data["seed_rules"]}
        self.assertTrue({"KNOW-004", "KNOW-005"}.issubset(ids))
        self.assertGreaterEqual(len(data["tests_required"]), 5)

if __name__ == "__main__":
    unittest.main()

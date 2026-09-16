import unittest

from common.scuc_model_py import network_incidence


class NetworkIncidenceTest(unittest.TestCase):
    def test_preserves_original_generator_and_branch_order(self):
        network = {"buses": [{"bus_i": 9}, {"bus_i": 2}, {"bus_i": 7}],
                   "gens": [{"bus": 2, "status": 0}, {"bus": 9}, {"bus": 2}],
                   "branches": [{"fbus": 9, "tbus": 2, "status": 0},
                                {"fbus": 2, "tbus": 2}, {"fbus": 7, "tbus": 9}]}
        generators, outgoing, incoming = network_incidence(network)
        for bus in network["buses"]:
            identifier = int(bus["bus_i"])
            self.assertEqual(generators[identifier], [i for i, g in enumerate(network["gens"]) if int(g["bus"]) == identifier])
            self.assertEqual(outgoing[identifier], [i for i, b in enumerate(network["branches"]) if int(b["fbus"]) == identifier])
            self.assertEqual(incoming[identifier], [i for i, b in enumerate(network["branches"]) if int(b["tbus"]) == identifier])

    def test_unknown_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            network_incidence({"buses": [{"bus_i": 1}], "gens": [],
                               "branches": [{"fbus": 1, "tbus": 99}]})

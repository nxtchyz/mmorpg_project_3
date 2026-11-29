import unittest

from game.application.game_mediator import GameMediator
from game.base.base import Base
from game.field.game_field import GameField
from game.objects.energy_source import EnergySource
from game.objects.treasure_chest import TreasureChest
from game.terrain.forest import Forest
from game.units.unit_kind import UnitKind


class MediatorTests(unittest.TestCase):
    def setUp(self):
        self.field = GameField(6, 3, 4)
        self.base = Base(self.field, 2, resources=100, position=(0, 0))
        self.game = GameMediator(self.base)

    def test_budget_and_research(self):
        sword = self.game.create_unit(UnitKind.SWORDSMAN, 1, 0)
        key = self.game.build_building("barracks", 2, 0).building_id
        self.game.distribute_resources(20, key)
        self.game.research("attack_upgrade")
        with self.assertRaises(ValueError):
            self.game.research("attack_upgrade")
        self.assertEqual(sword.attack.value, 22)
        self.assertEqual(self.base.technologies, ("attack_upgrade",))
        self.assertEqual((self.base.resources, self.base.available), (40, 20))
        other = self.game.produce_unit(UnitKind.SWORDSMAN, key, 1, 1)
        self.assertEqual(other.attack.value, 22)
        self.assertEqual(self.game.attack(sword.unit_id, other.unit_id), 16)
        with self.assertRaises(OverflowError):
            self.game.produce_unit(UnitKind.SPEARMAN, key, 2, 1)
        self.assertEqual((self.base.resources, self.base.available, self.base.reserved(key)), (30, 20, 10))

    def test_build_failures(self):
        self.field.terrain_map.place_neutral_object(1, 1, EnergySource())
        self.field.terrain_map.set_terrain(2, 1, Forest())
        self.game.create_unit(UnitKind.SWORDSMAN, 3, 1)
        for kind, x, y in [("unknown", 0, 1), ("barracks", 0, 0), ("barracks", 1, 1),
                           ("barracks", 2, 1), ("barracks", 3, 1), ("barracks", -1, 0)]:
            with self.subTest(x=x,y=y), self.assertRaises((ValueError, IndexError)):
                self.game.build_building(kind, x, y)
        self.assertEqual(self.base.resources, 90)
        self.assertFalse(self.base.buildings())

    def test_reserve_and_failed_production(self):
        key = self.game.build_building("barracks", 2, 0).building_id
        for amount, target in [(0, key), (-1, key), (71, key), (10, "unknown")]:
            with self.assertRaises(ValueError):
                self.game.distribute_resources(amount, target)
        with self.assertRaises(ValueError):
            self.game.produce_unit(UnitKind.SWORDSMAN, key, 0, 1)
        self.game.distribute_resources(70, key)
        with self.assertRaises(ValueError):
            self.game.create_unit(UnitKind.SWORDSMAN, 0, 1)
        with self.assertRaises(ValueError):
            self.game.produce_unit(UnitKind.SWORDSMAN, key, 2, 0)
        self.assertEqual((self.base.resources, self.base.reserved(key), self.base.size()), (70, 70, 0))
        self.assertFalse(self.field.copy().is_free(2, 0))

    def test_collect_heal_and_lookup(self):
        unit = self.game.create_unit(UnitKind.SWORDSMAN, 1, 0)
        self.field.terrain_map.place_neutral_object(1, 0, TreasureChest())
        self.field.terrain_map.place_neutral_object(1, 1, EnergySource())
        with self.assertRaises(ValueError):
            self.game.heal(unit.unit_id)
        self.assertEqual(self.game.collect_resource(unit.unit_id), 25)
        self.assertEqual(self.base.resources, 115)
        self.game.move_unit(unit.unit_id, 1, 1)
        unit.take_damage(5)
        self.assertEqual(self.game.heal(unit.unit_id), 5)
        with self.assertRaises(ValueError):
            self.game.move_unit("unknown", 1, 2)
        self.assertEqual(unit.position, (1, 1))

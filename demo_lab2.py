from game.base.base import Base
from game.events.observer import Observer
from game.events.unit_event import UnitEvent
from game.factories.archer_factory import ArcherFactory
from game.factories.cavalry_factory import CavalryFactory
from game.factories.infantry_factory import InfantryFactory
from game.field.game_field import GameField
from game.objects.altar import Altar
from game.objects.energy_source import EnergySource
from game.objects.trap import Trap
from game.objects.treasure_chest import TreasureChest
from game.terrain.forest import Forest
from game.terrain.swamp import Swamp
from game.units.unit_kind import UnitKind


class BattleLog(Observer):
    def on_unit_event(self, event: UnitEvent) -> None:
        print(f"  {event.type.value}: урон {event.damage}")


def main() -> None:
    field = GameField(8, 3, 5)
    base = Base(field, 3, position=(0, 0))
    infantry = InfantryFactory()
    sword = base.create_unit(infantry, UnitKind.SWORDSMAN, 1, 0)
    archer = base.create_unit(ArcherFactory(), UnitKind.LIGHT_ARCHER, 1, 1)
    rider = base.create_unit(CavalryFactory(), UnitKind.CATAPHRACT, 4, 0)
    print("=== 1. База и фабрики ===")
    print(field)
    print(f"База: {base.health.value} HP, защита {base.defense_level}, войска {base.size()}/{base.max_units}")

    print("\n=== 2. Проверка местности ===")
    terrain = field.terrain_map
    terrain.set_terrain(3, 0, Forest())
    terrain.set_terrain(6, 0, Swamp())
    for x in (4, 3, 6):
        cell = terrain.get_terrain(x, 0)
        print(f"Клетка ({x}, 0): проход {cell.can_enter(rider)}, скорость ×{cell.speed_multiplier(rider)}")
    try:
        field.move_unit(4, 0, 3, 0)
    except ValueError as error:
        print(f"{error}. Катафракт остался на {rider.position}")
    field.move_unit(4, 0, 6, 0)
    print(f"Ход в болото: {rider.position}")

    print("\n=== 3. Четыре объекта ===")
    for x, y, obj in [(1, 0, TreasureChest()), (2, 0, Trap()), (2, 1, Altar()), (3, 1, EnergySource())]:
        terrain.place_neutral_object(x, y, obj)
    print(f"Сундук: +{field.interact(sword)}, повторно +{field.interact(sword)}, в казне {base.resources}")
    field.move_unit(1, 0, 2, 0)
    print(f"Ловушка: −{field.interact(sword)} HP")
    field.move_unit(2, 0, 2, 1)
    field.interact(sword)
    field.interact(sword)
    print(f"Мечник дважды у алтаря: броня {sword.armor.value}")
    field.move_unit(2, 1, 3, 1)
    print(f"Источник: +{field.interact(sword)} HP, после хода броня {sword.armor.value}")
    field.move_unit(1, 1, 2, 1)
    field.interact(archer)
    print(f"Лучник у того же алтаря: атака {archer.attack.value}")
    print(f"Выстрел: урон {field.hit(archer, sword)}, после выстрела атака {archer.attack.value}")
    field.move_unit(2, 1, 1, 1)
    field.move_unit(6, 0, 2, 1)
    field.interact(rider)
    print(f"Катафракт у того же алтаря: скорость {rider.speed}")

    print("\n=== 4. Бой и уведомления базы ===")
    log = BattleLog()
    sword.subscribe(log)
    while sword.is_alive():
        field.hit(rider, sword)
    print(f"После гибели: {base.size()}/{base.max_units}; повторный урон {sword.take_damage(10)}")
    field.remove_unit(*sword.position)
    base.create_unit(infantry, UnitKind.SPEARMAN, 3, 1)
    base.remove_unit(archer.unit_id)
    archer.take_damage(archer.health.value)
    print(f"После пополнения и ручной отписки лучника: {base.size()}/{base.max_units}")
    field.remove_unit(*archer.position)

    print("\n=== 5. Снимок и обход поля ===")
    snapshot = field.copy()
    snapshot.get_unit(*rider.position).take_damage(10)
    print(f"HP катафракта: оригинал {rider.health.value}, снимок {snapshot.get_unit(*rider.position).health.value}")
    for unit in field:
        print(unit)

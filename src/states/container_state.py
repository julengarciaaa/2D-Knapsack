from src.model.layer import Layer
from src.model.warehouse import Warehouse

class ContainerState:
    __slots__ = ['container', 'warehouse', '_cached_hash']

    def __init__(self, container, warehouse):
        self.container = container
        self.warehouse = warehouse

        self._cached_hash = hash((self.container, self.warehouse))

    def get_container(self):
        return self.container

    def get_warehouse(self):
        return self.warehouse

    def get_filling_rate(self):
        return self.container.get_filling_rate()

    def get_packed_value_rate(self):
        real_packed_value = self.get_container().get_packed_value()
        max_packed_value = self.get_container().get_length() * self.get_container().get_width() * self.get_warehouse().get_max_packed_value_density()

        return real_packed_value / max_packed_value

    def get_penalty_rate(self):
        return self.warehouse.get_penalty_rate()

    def get_fitness_value(self):
            filling_rate = self.get_filling_rate()
            packed_value_rate = self.get_packed_value_rate()
            penalty_rate = self.get_penalty_rate()
    
            fitness = (filling_rate + packed_value_rate - penalty_rate + 1) / 3
    
            return fitness

    def add_layer(self, layer, warehouse):
        container = self.get_container()
        ldp = layer.get_ldp()

        # Check if the layer fits in the remaining container length
        if not container.is_feasible_ldp(ldp):
                    return None
        
        new_container = container.add_layer(layer)
        new_warehouse = warehouse

        return ContainerState(new_container, new_warehouse)

    def is_feasible_layer(self, layer):
        layer_warehouse = Warehouse.warehouse_from_placements(layer.get_placements())

        return self.container.is_feasible_layer(layer) and self.warehouse.can_fulfill(layer_warehouse)

    def __eq__(self, other):
        if not isinstance(other, ContainerState):
            return False
        if self._cached_hash != other._cached_hash:
            return False
        return self.container == other.container and self.warehouse == other.warehouse

    def __hash__(self):
        return self._cached_hash
from typing import List
from models import Node, Job, ResourceRequirements, NodeStatus
import statistics

class AutoScaler:
    def __init__(self, 
                 min_nodes: int = 1,
                 max_nodes: int = 10,
                 scale_up_threshold: float = 80.0,
                 scale_down_threshold: float = 30.0,
                 cooldown_period: int = 5):
        self.min_nodes = min_nodes
        self.max_nodes = max_nodes
        self.scale_up_threshold = scale_up_threshold
        self.scale_down_threshold = scale_down_threshold
        self.cooldown_period = cooldown_period
        self.last_scale_action = 0
        self.scale_up_count = 0
        self.scale_down_count = 0
    
    def should_scale_up(self, nodes: List[Node], pending_jobs: List[Job]) -> bool:
        if len(nodes) >= self.max_nodes:
            return False
        
        if pending_jobs:
            return True
        
        ready_nodes = [n for n in nodes if n.status == NodeStatus.READY]
        if not ready_nodes:
            return True
        
        avg_cpu = statistics.mean([n.utilization['cpu'] for n in ready_nodes])
        avg_memory = statistics.mean([n.utilization['memory'] for n in ready_nodes])
        
        return avg_cpu > self.scale_up_threshold or avg_memory > self.scale_up_threshold
    
    def should_scale_down(self, nodes: List[Node]) -> bool:
        if len(nodes) <= self.min_nodes:
            return False
        
        ready_nodes = [n for n in nodes if n.status == NodeStatus.READY]
        if len(ready_nodes) <= self.min_nodes:
            return False
        
        idle_nodes = [n for n in ready_nodes if len(n.jobs) == 0]
        if idle_nodes:
            return True
        
        avg_cpu = statistics.mean([n.utilization['cpu'] for n in ready_nodes])
        avg_memory = statistics.mean([n.utilization['memory'] for n in ready_nodes])
        
        return avg_cpu < self.scale_down_threshold and avg_memory < self.scale_down_threshold
    
    def scale_up(self, nodes: List[Node], node_template: ResourceRequirements) -> Node:
        new_node = Node(
            name=f"node-{len(nodes) + 1}",
            total_resources=node_template
        )
        nodes.append(new_node)
        self.scale_up_count += 1
        return new_node
    
    def scale_down(self, nodes: List[Node]) -> Node:
        ready_nodes = [n for n in nodes if n.status == NodeStatus.READY]
        idle_nodes = [n for n in ready_nodes if len(n.jobs) == 0]
        
        if idle_nodes:
            node_to_remove = idle_nodes[0]
        else:
            node_to_remove = min(ready_nodes, 
                                key=lambda n: n.utilization['cpu'] + n.utilization['memory'])
        
        if len(node_to_remove.jobs) == 0:
            nodes.remove(node_to_remove)
            self.scale_down_count += 1
            return node_to_remove
        
        return None
    
    def auto_scale(self, nodes: List[Node], pending_jobs: List[Job], 
                   node_template: ResourceRequirements, current_time: float) -> dict:
        actions = []
        
        if current_time - self.last_scale_action < self.cooldown_period:
            return {'actions': actions, 'scaled': False}
        
        if self.should_scale_up(nodes, pending_jobs):
            new_node = self.scale_up(nodes, node_template)
            actions.append(f"Scaled UP: Added {new_node.name}")
            self.last_scale_action = current_time
            return {'actions': actions, 'scaled': True, 'direction': 'up'}
        
        if self.should_scale_down(nodes):
            removed_node = self.scale_down(nodes)
            if removed_node:
                actions.append(f"Scaled DOWN: Removed {removed_node.name}")
                self.last_scale_action = current_time
                return {'actions': actions, 'scaled': True, 'direction': 'down'}
        
        return {'actions': actions, 'scaled': False}

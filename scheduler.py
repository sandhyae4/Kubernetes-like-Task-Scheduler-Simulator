from typing import List, Optional
from models import Job, Node, JobStatus, ResourceRequirements

class SchedulingStrategy:
    def schedule(self, job: Job, nodes: List[Node]) -> Optional[Node]:
        raise NotImplementedError

class FirstFitScheduler(SchedulingStrategy):
    """Schedules job to the first node that can fit it"""
    
    def schedule(self, job: Job, nodes: List[Node]) -> Optional[Node]:
        for node in nodes:
            if node.can_schedule(job):
                return node
        return None

class BestFitScheduler(SchedulingStrategy):
    """Schedules job to the node with least available resources that can fit it"""
    
    def schedule(self, job: Job, nodes: List[Node]) -> Optional[Node]:
        suitable_nodes = [node for node in nodes if node.can_schedule(job)]
        if not suitable_nodes:
            return None
        
        return min(suitable_nodes, 
                   key=lambda n: n.available_resources.cpu + n.available_resources.memory)

class BalancedScheduler(SchedulingStrategy):
    """Schedules job to the node with most available resources"""
    
    def schedule(self, job: Job, nodes: List[Node]) -> Optional[Node]:
        suitable_nodes = [node for node in nodes if node.can_schedule(job)]
        if not suitable_nodes:
            return None
        
        return max(suitable_nodes, 
                   key=lambda n: n.available_resources.cpu + n.available_resources.memory)

class PriorityScheduler(SchedulingStrategy):
    """Schedules high-priority jobs first with eviction support"""
    
    def __init__(self, base_scheduler: SchedulingStrategy = None):
        self.base_scheduler = base_scheduler or BestFitScheduler()
    
    def schedule(self, job: Job, nodes: List[Node]) -> Optional[Node]:
        node = self.base_scheduler.schedule(job, nodes)
        if node:
            return node
        
        if job.priority >= 5:
            return self._try_eviction(job, nodes)
        
        return None
    
    def _try_eviction(self, job: Job, nodes: List[Node]) -> Optional[Node]:
        for node in nodes:
            evictable_jobs = [j for j in node.jobs.values() 
                            if j.priority < job.priority and j.status == JobStatus.RUNNING]
            
            if evictable_jobs:
                evictable_jobs.sort(key=lambda j: j.priority)
                freed_resources = ResourceRequirements(0, 0, 0)
                jobs_to_evict = []
                
                for evict_job in evictable_jobs:
                    jobs_to_evict.append(evict_job)
                    freed_resources = freed_resources + evict_job.resources
                    
                    potential_available = node.available_resources + freed_resources
                    if job.resources <= potential_available:
                        for ej in jobs_to_evict:
                            ej.status = JobStatus.EVICTED
                        return node
        
        return None

class Scheduler:
    def __init__(self, strategy: SchedulingStrategy = None):
        self.strategy = strategy or BestFitScheduler()
        self.scheduled_count = 0
        self.failed_schedule_count = 0
    
    def schedule_job(self, job: Job, nodes: List[Node]) -> bool:
        node = self.strategy.schedule(job, nodes)
        
        if node:
            node.allocate_job(job)
            self.scheduled_count += 1
            return True
        else:
            self.failed_schedule_count += 1
            return False
    
    def schedule_batch(self, jobs: List[Job], nodes: List[Node]) -> dict:
        jobs_sorted = sorted(jobs, key=lambda j: j.priority, reverse=True)
        
        scheduled = []
        failed = []
        
        for job in jobs_sorted:
            if self.schedule_job(job, nodes):
                scheduled.append(job)
            else:
                failed.append(job)
        
        return {
            'scheduled': scheduled,
            'failed': failed,
            'success_rate': len(scheduled) / len(jobs) * 100 if jobs else 0
        }

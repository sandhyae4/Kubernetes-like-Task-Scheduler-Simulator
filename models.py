from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional
import uuid
from datetime import datetime

class JobStatus(Enum):
    PENDING = "pending"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    EVICTED = "evicted"

class NodeStatus(Enum):
    READY = "ready"
    NOT_READY = "not_ready"
    MAINTENANCE = "maintenance"

@dataclass
class ResourceRequirements:
    cpu: float  # CPU cores
    memory: float  # Memory in GB
    gpu: int = 0  # Number of GPUs
    
    def __le__(self, other):
        return (self.cpu <= other.cpu and 
                self.memory <= other.memory and 
                self.gpu <= other.gpu)
    
    def __sub__(self, other):
        return ResourceRequirements(
            cpu=self.cpu - other.cpu,
            memory=self.memory - other.memory,
            gpu=self.gpu - other.gpu
        )
    
    def __add__(self, other):
        return ResourceRequirements(
            cpu=self.cpu + other.cpu,
            memory=self.memory + other.memory,
            gpu=self.gpu + other.gpu
        )

@dataclass
class Job:
    name: str
    resources: ResourceRequirements
    duration: float  # Expected duration in seconds
    priority: int = 1  # Higher = more important
    job_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: JobStatus = JobStatus.PENDING
    node_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    failure_count: int = 0
    max_retries: int = 3
    
    def __repr__(self):
        return f"Job({self.name}[{self.job_id}], CPU:{self.resources.cpu}, MEM:{self.resources.memory}GB, Status:{self.status.value})"

@dataclass
class Node:
    name: str
    total_resources: ResourceRequirements
    node_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: NodeStatus = NodeStatus.READY
    allocated_resources: ResourceRequirements = field(default_factory=lambda: ResourceRequirements(0, 0, 0))
    jobs: Dict[str, Job] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    
    @property
    def available_resources(self):
        return self.total_resources - self.allocated_resources
    
    @property
    def utilization(self):
        return {
            'cpu': (self.allocated_resources.cpu / self.total_resources.cpu * 100) if self.total_resources.cpu > 0 else 0,
            'memory': (self.allocated_resources.memory / self.total_resources.memory * 100) if self.total_resources.memory > 0 else 0,
            'gpu': (self.allocated_resources.gpu / self.total_resources.gpu * 100) if self.total_resources.gpu > 0 else 0
        }
    
    def can_schedule(self, job: Job) -> bool:
        return (self.status == NodeStatus.READY and 
                job.resources <= self.available_resources)
    
    def allocate_job(self, job: Job):
        self.jobs[job.job_id] = job
        self.allocated_resources = self.allocated_resources + job.resources
        job.node_id = self.node_id
        job.status = JobStatus.SCHEDULED
    
    def deallocate_job(self, job_id: str):
        if job_id in self.jobs:
            job = self.jobs.pop(job_id)
            self.allocated_resources = self.allocated_resources - job.resources
            return job
        return None
    
    def __repr__(self):
        return f"Node({self.name}[{self.node_id}], CPU:{self.allocated_resources.cpu}/{self.total_resources.cpu}, MEM:{self.allocated_resources.memory}/{self.total_resources.memory}GB, Jobs:{len(self.jobs)})"

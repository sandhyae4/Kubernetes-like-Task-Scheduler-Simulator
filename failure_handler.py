from typing import List, Dict
from models import Job, Node, JobStatus, NodeStatus
from datetime import datetime
import random

class FailureHandler:
    def __init__(self, 
                 node_failure_rate: float = 0.05,
                 job_failure_rate: float = 0.03):
        self.node_failure_rate = node_failure_rate
        self.job_failure_rate = job_failure_rate
        self.node_failures = 0
        self.job_failures = 0
        self.recovered_jobs = 0
    
    def simulate_node_failures(self, nodes: List[Node]) -> List[Node]:
        failed_nodes = []
        
        for node in nodes:
            if node.status == NodeStatus.READY and random.random() < self.node_failure_rate:
                node.status = NodeStatus.NOT_READY
                failed_nodes.append(node)
                self.node_failures += 1
        
        return failed_nodes
    
    def simulate_job_failures(self, nodes: List[Node]) -> List[Job]:
        failed_jobs = []
        
        for node in nodes:
            for job in list(node.jobs.values()):
                if job.status == JobStatus.RUNNING and random.random() < self.job_failure_rate:
                    job.status = JobStatus.FAILED
                    job.failure_count += 1
                    failed_jobs.append(job)
                    self.job_failures += 1
        
        return failed_jobs
    
    def recover_failed_nodes(self, nodes: List[Node]) -> List[Node]:
        recovered = []
        
        for node in nodes:
            if node.status == NodeStatus.NOT_READY:
                if random.random() < 0.5:
                    node.status = NodeStatus.READY
                    recovered.append(node)
        
        return recovered
    
    def handle_node_failure(self, failed_node: Node, all_nodes: List[Node]) -> List[Job]:
        evicted_jobs = []
        
        for job in list(failed_node.jobs.values()):
            job.status = JobStatus.EVICTED
            job.node_id = None
            evicted_jobs.append(job)
            failed_node.deallocate_job(job.job_id)
        
        return evicted_jobs
    
    def retry_failed_job(self, job: Job) -> bool:
        if job.failure_count < job.max_retries:
            job.status = JobStatus.PENDING
            job.node_id = None
            self.recovered_jobs += 1
            return True
        else:
            return False
    
    def handle_failures(self, nodes: List[Node]) -> Dict:
        result = {
            'failed_nodes': [],
            'failed_jobs': [],
            'evicted_jobs': [],
            'recovered_nodes': [],
            'retried_jobs': []
        }
        
        result['failed_nodes'] = self.simulate_node_failures(nodes)
        result['failed_jobs'] = self.simulate_job_failures(nodes)
        
        for failed_node in result['failed_nodes']:
            evicted = self.handle_node_failure(failed_node, nodes)
            result['evicted_jobs'].extend(evicted)
        
        for job in result['failed_jobs']:
            if self.retry_failed_job(job):
                result['retried_jobs'].append(job)
        
        for job in result['evicted_jobs']:
            if job.failure_count < job.max_retries:
                job.status = JobStatus.PENDING
                result['retried_jobs'].append(job)
        
        result['recovered_nodes'] = self.recover_failed_nodes(nodes)
        
        return result

class HealthChecker:
    def __init__(self):
        self.health_checks = 0
        self.unhealthy_nodes = []
    
    def check_node_health(self, node: Node) -> bool:
        self.health_checks += 1
        
        if node.utilization['cpu'] > 95 or node.utilization['memory'] > 95:
            return False
        
        if node.status != NodeStatus.READY:
            return False
        
        return True
    
    def check_job_health(self, job: Job) -> bool:
        if job.started_at:
            runtime = (datetime.now() - job.started_at).total_seconds()
            if runtime > job.duration * 2:
                return False
        
        return True
    
    def perform_health_check(self, nodes: List[Node]) -> Dict:
        unhealthy_nodes = []
        unhealthy_jobs = []
        
        for node in nodes:
            if not self.check_node_health(node):
                unhealthy_nodes.append(node)
            
            for job in node.jobs.values():
                if not self.check_job_health(job):
                    unhealthy_jobs.append(job)
        
        return {
            'unhealthy_nodes': unhealthy_nodes,
            'unhealthy_jobs': unhealthy_jobs,
            'total_checks': self.health_checks
        }

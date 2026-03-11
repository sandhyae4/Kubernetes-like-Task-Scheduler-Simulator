from typing import List, Dict
from models import Node, Job, JobStatus, NodeStatus
from datetime import datetime
import statistics

class MetricsDashboard:
    def __init__(self):
        self.metrics_history = []
        self.start_time = datetime.now()
    
    def collect_metrics(self, nodes: List[Node], jobs: List[Job]) -> Dict:
        metrics = {
            'timestamp': datetime.now(),
            'cluster': self._get_cluster_metrics(nodes),
            'jobs': self._get_job_metrics(jobs),
            'nodes': self._get_node_metrics(nodes),
            'resource_utilization': self._get_resource_utilization(nodes)
        }
        
        self.metrics_history.append(metrics)
        return metrics
    
    def _get_cluster_metrics(self, nodes: List[Node]) -> Dict:
        ready_nodes = [n for n in nodes if n.status == NodeStatus.READY]
        
        total_cpu = sum(n.total_resources.cpu for n in nodes)
        total_memory = sum(n.total_resources.memory for n in nodes)
        allocated_cpu = sum(n.allocated_resources.cpu for n in nodes)
        allocated_memory = sum(n.allocated_resources.memory for n in nodes)
        
        return {
            'total_nodes': len(nodes),
            'ready_nodes': len(ready_nodes),
            'total_cpu': total_cpu,
            'total_memory': total_memory,
            'allocated_cpu': allocated_cpu,
            'allocated_memory': allocated_memory,
            'cpu_utilization': (allocated_cpu / total_cpu * 100) if total_cpu > 0 else 0,
            'memory_utilization': (allocated_memory / total_memory * 100) if total_memory > 0 else 0
        }
    
    def _get_job_metrics(self, jobs: List[Job]) -> Dict:
        status_counts = {status: 0 for status in JobStatus}
        for job in jobs:
            status_counts[job.status] += 1
        
        completed_jobs = [j for j in jobs if j.status == JobStatus.COMPLETED and j.started_at and j.completed_at]
        avg_completion_time = 0
        if completed_jobs:
            completion_times = [(j.completed_at - j.started_at).total_seconds() for j in completed_jobs]
            avg_completion_time = statistics.mean(completion_times)
        
        return {
            'total_jobs': len(jobs),
            'pending': status_counts[JobStatus.PENDING],
            'scheduled': status_counts[JobStatus.SCHEDULED],
            'running': status_counts[JobStatus.RUNNING],
            'completed': status_counts[JobStatus.COMPLETED],
            'failed': status_counts[JobStatus.FAILED],
            'evicted': status_counts[JobStatus.EVICTED],
            'avg_completion_time': avg_completion_time
        }
    
    def _get_node_metrics(self, nodes: List[Node]) -> List[Dict]:
        node_metrics = []
        
        for node in nodes:
            node_metrics.append({
                'name': node.name,
                'node_id': node.node_id,
                'status': node.status.value,
                'cpu_utilization': node.utilization['cpu'],
                'memory_utilization': node.utilization['memory'],
                'gpu_utilization': node.utilization['gpu'],
                'total_jobs': len(node.jobs),
                'allocated_cpu': node.allocated_resources.cpu,
                'allocated_memory': node.allocated_resources.memory,
                'available_cpu': node.available_resources.cpu,
                'available_memory': node.available_resources.memory
            })
        
        return node_metrics
    
    def _get_resource_utilization(self, nodes: List[Node]) -> Dict:
        ready_nodes = [n for n in nodes if n.status == NodeStatus.READY]
        
        if not ready_nodes:
            return {'avg_cpu': 0, 'avg_memory': 0, 'avg_gpu': 0}
        
        return {
            'avg_cpu': statistics.mean([n.utilization['cpu'] for n in ready_nodes]),
            'avg_memory': statistics.mean([n.utilization['memory'] for n in ready_nodes]),
            'avg_gpu': statistics.mean([n.utilization['gpu'] for n in ready_nodes]),
            'max_cpu': max([n.utilization['cpu'] for n in ready_nodes]),
            'max_memory': max([n.utilization['memory'] for n in ready_nodes]),
            'min_cpu': min([n.utilization['cpu'] for n in ready_nodes]),
            'min_memory': min([n.utilization['memory'] for n in ready_nodes])
        }
    
    def display_dashboard(self, metrics: Dict):
        print("\n" + "="*80)
        print(" "*25 + "KUBERNETES TASK SCHEDULER DASHBOARD")
        print("="*80)
        
        cluster = metrics['cluster']
        print(f"\nCLUSTER STATUS:")
        print(f"  Nodes: {cluster['ready_nodes']}/{cluster['total_nodes']} Ready")
        print(f"  CPU: {cluster['allocated_cpu']:.1f}/{cluster['total_cpu']:.1f} cores ({cluster['cpu_utilization']:.1f}%)")
        print(f"  Memory: {cluster['allocated_memory']:.1f}/{cluster['total_memory']:.1f} GB ({cluster['memory_utilization']:.1f}%)")
        
        jobs = metrics['jobs']
        print(f"\nJOB STATUS:")
        print(f"  Total: {jobs['total_jobs']} | Pending: {jobs['pending']} | Running: {jobs['running']}")
        print(f"  Completed: {jobs['completed']} | Failed: {jobs['failed']} | Evicted: {jobs['evicted']}")
        if jobs['avg_completion_time'] > 0:
            print(f"  Avg Completion Time: {jobs['avg_completion_time']:.2f}s")
        
        util = metrics['resource_utilization']
        print(f"\nRESOURCE UTILIZATION:")
        print(f"  CPU: Avg {util['avg_cpu']:.1f}% | Max {util['max_cpu']:.1f}% | Min {util['min_cpu']:.1f}%")
        print(f"  Memory: Avg {util['avg_memory']:.1f}% | Max {util['max_memory']:.1f}% | Min {util['min_memory']:.1f}%")
        
        print(f"\nNODE DETAILS:")
        print(f"  {'Name':<12} {'Status':<12} {'CPU%':<8} {'Mem%':<8} {'Jobs':<6}")
        print(f"  {'-'*12} {'-'*12} {'-'*8} {'-'*8} {'-'*6}")
        
        for node in metrics['nodes'][:10]:
            print(f"  {node['name']:<12} {node['status']:<12} {node['cpu_utilization']:>6.1f}% {node['memory_utilization']:>6.1f}% {node['total_jobs']:>6}")
        
        print("="*80)
    
    def display_compact(self, metrics: Dict):
        cluster = metrics['cluster']
        jobs = metrics['jobs']
        print(f"Nodes:{cluster['ready_nodes']}/{cluster['total_nodes']} | CPU:{cluster['cpu_utilization']:.0f}% | Mem:{cluster['memory_utilization']:.0f}% | Jobs P:{jobs['pending']} R:{jobs['running']} C:{jobs['completed']} F:{jobs['failed']}")
    
    def get_summary(self) -> Dict:
        if not self.metrics_history:
            return {}
        
        latest = self.metrics_history[-1]
        runtime = (datetime.now() - self.start_time).total_seconds()
        
        return {
            'runtime_seconds': runtime,
            'total_metrics_collected': len(self.metrics_history),
            'latest_cluster_status': latest['cluster'],
            'latest_job_status': latest['jobs'],
            'uptime': str(datetime.now() - self.start_time)
        }

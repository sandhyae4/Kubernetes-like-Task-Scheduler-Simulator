from models import Node, Job, ResourceRequirements, JobStatus, NodeStatus
from scheduler import Scheduler, BestFitScheduler, PriorityScheduler
from autoscaler import AutoScaler
from failure_handler import FailureHandler, HealthChecker
from metrics import MetricsDashboard
import time
import random
from datetime import datetime

import utils.transport
import utils.session
class K8sSimulator:
    def __init__(self, 
                 initial_nodes: int = 3,
                 node_template: ResourceRequirements = None,
                 enable_autoscaling: bool = True,
                 enable_failures: bool = True):
        
        self.node_template = node_template or ResourceRequirements(cpu=4.0, memory=16.0, gpu=0)
        self.nodes = []
        self.all_jobs = []
        self.pending_jobs = []
        
        # Initialize components
        self.scheduler = Scheduler(PriorityScheduler())
        self.autoscaler = AutoScaler(min_nodes=2, max_nodes=10)
        self.failure_handler = FailureHandler(node_failure_rate=0.02, job_failure_rate=0.01)
        self.health_checker = HealthChecker()
        self.metrics = MetricsDashboard()
        
        self.enable_autoscaling = enable_autoscaling
        self.enable_failures = enable_failures
        self.simulation_time = 0
        
        # Create initial nodes
        for i in range(initial_nodes):
            node = Node(name=f"node-{i+1}", total_resources=self.node_template)
            self.nodes.append(node)
    
    def create_job(self, name: str, cpu: float, memory: float, duration: float, priority: int = 1) -> Job:
        job = Job(
            name=name,
            resources=ResourceRequirements(cpu=cpu, memory=memory),
            duration=duration,
            priority=priority
        )
        self.all_jobs.append(job)
        self.pending_jobs.append(job)
        return job
    
    def create_random_jobs(self, count: int):
        job_types = [
            ("web-server", 0.5, 1.0, 10, 3),
            ("batch-job", 2.0, 4.0, 15, 2),
            ("ml-training", 3.0, 8.0, 20, 5),
            ("database", 1.0, 4.0, 12, 4),
            ("cache", 0.5, 2.0, 8, 2)
        ]
        
        for i in range(count):
            job_type = random.choice(job_types)
            name = f"{job_type[0]}-{i+1}"
            self.create_job(name, job_type[1], job_type[2], job_type[3], job_type[4])
    
    def run_scheduling_cycle(self):
        # Schedule pending jobs
        if self.pending_jobs:
            result = self.scheduler.schedule_batch(self.pending_jobs, self.nodes)
            self.pending_jobs = result['failed']
            
            # Start scheduled jobs
            for job in result['scheduled']:
                job.status = JobStatus.RUNNING
                job.started_at = datetime.now()
    
    def run_job_execution(self):
        # Simulate job execution
        for node in self.nodes:
            for job in list(node.jobs.values()):
                if job.status == JobStatus.RUNNING:
                    # Simulate job completion (random chance)
                    if random.random() < 0.1:  # 10% chance to complete per cycle
                        job.status = JobStatus.COMPLETED
                        job.completed_at = datetime.now()
                        node.deallocate_job(job.job_id)
    
    def run_autoscaling(self):
        if self.enable_autoscaling:
            result = self.autoscaler.auto_scale(
                self.nodes, 
                self.pending_jobs, 
                self.node_template, 
                self.simulation_time
            )
            
            if result['scaled']:
                return result['actions']
        return []
    
    def run_failure_handling(self):
        if self.enable_failures:
            result = self.failure_handler.handle_failures(self.nodes)
            
            # Add retried jobs back to pending queue
            for job in result['retried_jobs']:
                if job not in self.pending_jobs:
                    self.pending_jobs.append(job)
            
            return result
        return {}
    
    def run_health_check(self):
        return self.health_checker.perform_health_check(self.nodes)
    
    def run_cycle(self):
        self.simulation_time += 1
        
        # Run all components
        self.run_scheduling_cycle()
        self.run_job_execution()
        scaling_actions = self.run_autoscaling()
        failure_result = self.run_failure_handling()
        health_result = self.run_health_check()
        
        # Collect metrics
        metrics = self.metrics.collect_metrics(self.nodes, self.all_jobs)
        
        return {
            'scaling_actions': scaling_actions,
            'failures': failure_result,
            'health': health_result,
            'metrics': metrics
        }
    
    def run_simulation(self, cycles: int = 20, display_interval: int = 5):
        print("\n" + "="*80)
        print(" "*20 + "KUBERNETES TASK SCHEDULER SIMULATOR")
        print("="*80)
        print(f"\nInitial Setup:")
        print(f"  Nodes: {len(self.nodes)}")
        print(f"  Jobs: {len(self.all_jobs)}")
        print(f"  Autoscaling: {'Enabled' if self.enable_autoscaling else 'Disabled'}")
        print(f"  Failure Simulation: {'Enabled' if self.enable_failures else 'Disabled'}")
        print("\nStarting simulation...\n")
        
        time.sleep(2)
        
        for cycle in range(cycles):
            result = self.run_cycle()
            
            # Display updates
            if cycle % display_interval == 0 or cycle == cycles - 1:
                print(f"\n--- Cycle {cycle + 1}/{cycles} ---")
                self.metrics.display_compact(result['metrics'])
                
                if result['scaling_actions']:
                    for action in result['scaling_actions']:
                        print(f"  [AUTOSCALE] {action}")
                
                if result['failures']:
                    if result['failures'].get('failed_nodes'):
                        print(f"  [FAILURE] {len(result['failures']['failed_nodes'])} nodes failed")
                    if result['failures'].get('failed_jobs'):
                        print(f"  [FAILURE] {len(result['failures']['failed_jobs'])} jobs failed")
                    if result['failures'].get('recovered_nodes'):
                        print(f"  [RECOVERY] {len(result['failures']['recovered_nodes'])} nodes recovered")
            
            time.sleep(0.5)
        
        # Final dashboard
        print("\n\nFINAL DASHBOARD:")
        final_metrics = self.metrics.collect_metrics(self.nodes, self.all_jobs)
        self.metrics.display_dashboard(final_metrics)
        
        # Summary statistics
        print("\nSIMULATION SUMMARY:")
        print(f"  Total Cycles: {cycles}")
        print(f"  Jobs Scheduled: {self.scheduler.scheduled_count}")
        print(f"  Failed Schedules: {self.scheduler.failed_schedule_count}")
        print(f"  Scale Up Events: {self.autoscaler.scale_up_count}")
        print(f"  Scale Down Events: {self.autoscaler.scale_down_count}")
        print(f"  Node Failures: {self.failure_handler.node_failures}")
        print(f"  Job Failures: {self.failure_handler.job_failures}")
        print(f"  Recovered Jobs: {self.failure_handler.recovered_jobs}")
        print(f"  Health Checks: {self.health_checker.health_checks}")
        print("="*80 + "\n")

def main():
    # Create simulator
    sim = K8sSimulator(
        initial_nodes=3,
        enable_autoscaling=True,
        enable_failures=True
    )
    
    # Create random workload
    sim.create_random_jobs(30)
    
    # Run simulation
    sim.run_simulation(cycles=30, display_interval=3)

if __name__ == '__main__':
    main()

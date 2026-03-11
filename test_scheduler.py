import unittest
from models import Node, Job, ResourceRequirements, JobStatus, NodeStatus
from scheduler import Scheduler, BestFitScheduler, FirstFitScheduler, PriorityScheduler
from autoscaler import AutoScaler
from failure_handler import FailureHandler

class TestModels(unittest.TestCase):
    def test_resource_requirements(self):
        r1 = ResourceRequirements(cpu=2.0, memory=4.0)
        r2 = ResourceRequirements(cpu=1.0, memory=2.0)
        
        self.assertTrue(r2 <= r1)
        self.assertFalse(r1 <= r2)
        
        r3 = r1 - r2
        self.assertEqual(r3.cpu, 1.0)
        self.assertEqual(r3.memory, 2.0)
    
    def test_node_allocation(self):
        node = Node(name="test-node", total_resources=ResourceRequirements(4.0, 8.0))
        job = Job(name="test-job", resources=ResourceRequirements(1.0, 2.0), duration=10)
        
        self.assertTrue(node.can_schedule(job))
        node.allocate_job(job)
        
        self.assertEqual(len(node.jobs), 1)
        self.assertEqual(node.allocated_resources.cpu, 1.0)
        self.assertEqual(node.available_resources.cpu, 3.0)
    
    def test_job_lifecycle(self):
        job = Job(name="test", resources=ResourceRequirements(1.0, 2.0), duration=10)
        
        self.assertEqual(job.status, JobStatus.PENDING)
        job.status = JobStatus.RUNNING
        self.assertEqual(job.status, JobStatus.RUNNING)

class TestScheduler(unittest.TestCase):
    def setUp(self):
        self.nodes = [
            Node(name="node-1", total_resources=ResourceRequirements(4.0, 8.0)),
            Node(name="node-2", total_resources=ResourceRequirements(4.0, 8.0))
        ]
    
    def test_first_fit_scheduler(self):
        scheduler = Scheduler(FirstFitScheduler())
        job = Job(name="test", resources=ResourceRequirements(1.0, 2.0), duration=10)
        
        result = scheduler.schedule_job(job, self.nodes)
        self.assertTrue(result)
        self.assertEqual(job.status, JobStatus.SCHEDULED)
    
    def test_best_fit_scheduler(self):
        scheduler = Scheduler(BestFitScheduler())
        job = Job(name="test", resources=ResourceRequirements(1.0, 2.0), duration=10)
        
        result = scheduler.schedule_job(job, self.nodes)
        self.assertTrue(result)
    
    def test_priority_scheduler(self):
        scheduler = Scheduler(PriorityScheduler())
        
        high_priority = Job(name="high", resources=ResourceRequirements(1.0, 2.0), duration=10, priority=5)
        low_priority = Job(name="low", resources=ResourceRequirements(1.0, 2.0), duration=10, priority=1)
        
        jobs = [low_priority, high_priority]
        result = scheduler.schedule_batch(jobs, self.nodes)
        
        self.assertEqual(len(result['scheduled']), 2)
    
    def test_insufficient_resources(self):
        scheduler = Scheduler()
        job = Job(name="big", resources=ResourceRequirements(10.0, 20.0), duration=10)
        
        result = scheduler.schedule_job(job, self.nodes)
        self.assertFalse(result)

class TestAutoScaler(unittest.TestCase):
    def test_scale_up(self):
        autoscaler = AutoScaler(min_nodes=1, max_nodes=5)
        nodes = [Node(name="node-1", total_resources=ResourceRequirements(4.0, 8.0))]
        pending_jobs = [Job(name="test", resources=ResourceRequirements(1.0, 2.0), duration=10)]
        
        should_scale = autoscaler.should_scale_up(nodes, pending_jobs)
        self.assertTrue(should_scale)
    
    def test_scale_down(self):
        autoscaler = AutoScaler(min_nodes=1, max_nodes=5)
        nodes = [
            Node(name="node-1", total_resources=ResourceRequirements(4.0, 8.0)),
            Node(name="node-2", total_resources=ResourceRequirements(4.0, 8.0))
        ]
        
        should_scale = autoscaler.should_scale_down(nodes)
        self.assertTrue(should_scale)

class TestFailureHandler(unittest.TestCase):
    def test_job_retry(self):
        handler = FailureHandler()
        job = Job(name="test", resources=ResourceRequirements(1.0, 2.0), duration=10, max_retries=3)
        
        job.status = JobStatus.FAILED
        job.failure_count = 1
        
        should_retry = handler.retry_failed_job(job)
        self.assertTrue(should_retry)
        self.assertEqual(job.status, JobStatus.PENDING)
    
    def test_max_retries_exceeded(self):
        handler = FailureHandler()
        job = Job(name="test", resources=ResourceRequirements(1.0, 2.0), duration=10, max_retries=3)
        
        job.status = JobStatus.FAILED
        job.failure_count = 3
        
        should_retry = handler.retry_failed_job(job)
        self.assertFalse(should_retry)

if __name__ == '__main__':
    unittest.main()

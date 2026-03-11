# Kubernetes-like Task Scheduler Simulator

A comprehensive simulation of a Kubernetes-like task scheduler with job scheduling, resource management, auto-scaling, failure handling, and real-time metrics dashboard.

## 🚀 Features

- **Job Scheduling**: Multiple scheduling algorithms (First Fit, Best Fit, Balanced, Priority-based)
- **Resource Management**: CPU, Memory, and GPU resource allocation
- **Auto-scaling**: Automatic scale-up/down based on cluster utilization
- **Failure Handling**: Node and job failure simulation with automatic recovery
- **Health Checks**: Continuous monitoring of node and job health
- **Metrics Dashboard**: Real-time visualization of cluster status
- **Priority Scheduling**: High-priority jobs with eviction support

## 📁 Project Structure

```
kubernetes-task-scheduler/
├── models.py              # Core data models (Job, Node, Resources)
├── scheduler.py           # Scheduling algorithms and strategies
├── autoscaler.py          # Auto-scaling logic
├── failure_handler.py     # Failure simulation and recovery
├── metrics.py             # Metrics collection and dashboard
├── simulator.py           # Main simulator orchestration
├── test_scheduler.py      # Test suite
└── README.md              # Documentation
```

## 🎯 Quick Start

### Run the Simulator

```bash
python simulator.py
```

This will:
1. Create a cluster with 3 initial nodes
2. Generate 30 random jobs
3. Run 30 simulation cycles
4. Display real-time metrics and final dashboard

### Run Tests

```bash
python test_scheduler.py
```

## 📊 Components

### 1. Models (models.py)

**ResourceRequirements**: CPU, Memory, GPU specifications
```python
resources = ResourceRequirements(cpu=2.0, memory=4.0, gpu=1)
```

**Job**: Workload with resource requirements
```python
job = Job(
    name="web-server",
    resources=ResourceRequirements(cpu=1.0, memory=2.0),
    duration=10,
    priority=3
)
```

**Node**: Compute node with resources
```python
node = Node(
    name="node-1",
    total_resources=ResourceRequirements(cpu=4.0, memory=16.0)
)
```

### 2. Scheduler (scheduler.py)

**Scheduling Strategies:**

- **FirstFitScheduler**: Schedules to first available node
- **BestFitScheduler**: Schedules to node with least available resources
- **BalancedScheduler**: Schedules to node with most available resources
- **PriorityScheduler**: Priority-based with eviction support

```python
from scheduler import Scheduler, PriorityScheduler

scheduler = Scheduler(PriorityScheduler())
scheduler.schedule_job(job, nodes)
```

### 3. Auto-scaler (autoscaler.py)

Automatically scales cluster based on:
- Pending jobs
- CPU/Memory utilization thresholds
- Min/Max node limits

```python
from autoscaler import AutoScaler

autoscaler = AutoScaler(
    min_nodes=2,
    max_nodes=10,
    scale_up_threshold=80.0,
    scale_down_threshold=30.0
)
```

### 4. Failure Handler (failure_handler.py)

Simulates and handles:
- Node failures (5% rate)
- Job failures (3% rate)
- Automatic job retry (up to 3 attempts)
- Node recovery

```python
from failure_handler import FailureHandler

handler = FailureHandler(
    node_failure_rate=0.05,
    job_failure_rate=0.03
)
```

### 5. Metrics Dashboard (metrics.py)

Tracks and displays:
- Cluster status (nodes, resources)
- Job statistics (pending, running, completed)
- Resource utilization (CPU, Memory, GPU)
- Per-node metrics

```python
from metrics import MetricsDashboard

dashboard = MetricsDashboard()
metrics = dashboard.collect_metrics(nodes, jobs)
dashboard.display_dashboard(metrics)
```

## 🎮 Usage Examples

### Basic Simulation

```python
from simulator import K8sSimulator

# Create simulator
sim = K8sSimulator(
    initial_nodes=3,
    enable_autoscaling=True,
    enable_failures=True
)

# Add jobs
sim.create_job("web-server", cpu=1.0, memory=2.0, duration=10, priority=3)
sim.create_job("ml-training", cpu=4.0, memory=8.0, duration=20, priority=5)

# Run simulation
sim.run_simulation(cycles=20)
```

### Custom Workload

```python
# Create random jobs
sim.create_random_jobs(50)

# Or create specific jobs
for i in range(10):
    sim.create_job(
        name=f"batch-job-{i}",
        cpu=2.0,
        memory=4.0,
        duration=15,
        priority=2
    )
```

### Custom Node Configuration

```python
from models import ResourceRequirements

# High-memory nodes
node_template = ResourceRequirements(cpu=8.0, memory=32.0, gpu=2)

sim = K8sSimulator(
    initial_nodes=5,
    node_template=node_template
)
```

## 📈 Metrics Output

```
================================================================================
                     KUBERNETES TASK SCHEDULER DASHBOARD
================================================================================

CLUSTER STATUS:
  Nodes: 5/5 Ready
  CPU: 12.5/20.0 cores (62.5%)
  Memory: 28.0/80.0 GB (35.0%)

JOB STATUS:
  Total: 30 | Pending: 3 | Running: 15
  Completed: 10 | Failed: 2 | Evicted: 0
  Avg Completion Time: 12.45s

RESOURCE UTILIZATION:
  CPU: Avg 58.3% | Max 85.2% | Min 32.1%
  Memory: Avg 42.7% | Max 68.9% | Min 18.5%

NODE DETAILS:
  Name         Status       CPU%     Mem%     Jobs  
  ------------ ------------ -------- -------- ------
  node-1       ready         72.5%    55.0%      4
  node-2       ready         85.2%    68.9%      5
  node-3       ready         45.0%    32.5%      3
```

## 🔧 Configuration

### Scheduler Configuration

```python
# Use different scheduling strategy
from scheduler import Scheduler, BalancedScheduler

scheduler = Scheduler(BalancedScheduler())
```

### Auto-scaler Tuning

```python
autoscaler = AutoScaler(
    min_nodes=1,           # Minimum nodes
    max_nodes=20,          # Maximum nodes
    scale_up_threshold=75, # Scale up at 75% utilization
    scale_down_threshold=25, # Scale down at 25% utilization
    cooldown_period=10     # Wait 10 cycles between scaling
)
```

### Failure Rates

```python
handler = FailureHandler(
    node_failure_rate=0.1,  # 10% node failure rate
    job_failure_rate=0.05   # 5% job failure rate
)
```

## 🧪 Testing

Run comprehensive tests:

```bash
python test_scheduler.py -v
```

Tests cover:
- Resource allocation and deallocation
- All scheduling algorithms
- Auto-scaling logic
- Failure handling and recovery
- Job lifecycle management

## 📊 Job Types

The simulator includes realistic job types:

| Job Type     | CPU  | Memory | Duration | Priority |
|-------------|------|--------|----------|----------|
| web-server  | 0.5  | 1.0 GB | 10s      | 3        |
| batch-job   | 2.0  | 4.0 GB | 15s      | 2        |
| ml-training | 3.0  | 8.0 GB | 20s      | 5        |
| database    | 1.0  | 4.0 GB | 12s      | 4        |
| cache       | 0.5  | 2.0 GB | 8s       | 2        |

## 🎯 Key Concepts

### Job Lifecycle

```
PENDING → SCHEDULED → RUNNING → COMPLETED
                ↓
              FAILED → (retry) → PENDING
                ↓
            EVICTED → (retry) → PENDING
```

### Node States

- **READY**: Available for scheduling
- **NOT_READY**: Failed or unavailable
- **MAINTENANCE**: Temporarily offline

### Priority Scheduling

- Jobs with priority ≥ 5 can evict lower-priority jobs
- Evicted jobs are automatically rescheduled
- Ensures critical workloads get resources

## 🚀 Advanced Features

### Custom Scheduling Strategy

```python
from scheduler import SchedulingStrategy

class CustomScheduler(SchedulingStrategy):
    def schedule(self, job, nodes):
        # Your custom logic here
        return selected_node
```

### Event Hooks

Monitor simulation events:

```python
def on_job_scheduled(job, node):
    print(f"Job {job.name} scheduled on {node.name}")

def on_scale_event(direction, node):
    print(f"Scaled {direction}: {node.name}")
```

## 📝 License

MIT License - Free for educational and commercial use

## 👥 Contributing

Contributions welcome! Areas for enhancement:
- Additional scheduling algorithms
- More sophisticated failure scenarios
- Network latency simulation
- Storage resource management
- Multi-cluster federation

---

**Happy Scheduling! 🎉**

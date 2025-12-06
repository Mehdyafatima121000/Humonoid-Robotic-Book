# Module 2: ROS 2 Fundamentals

This module covers the basic concepts of ROS 2, the Robot Operating System. You will learn about nodes, topics, services, and actions, and how to use them to build simple robotic applications.

## ROS 2 Concepts

### Nodes
A node is an executable that uses ROS 2 to communicate with other nodes. In `rclpy`, a node is represented by the `Node` class.

### Topics
Topics are named buses over which nodes exchange messages. Topics have anonymous publishers and subscribers.

### Services
Services are a request/response form of communication. One node offers a service, and another node can make a request.

### Actions
Actions are for long-running tasks. They provide feedback while the task is executing and can be preempted.

## Code Examples

Here are two basic examples of a ROS 2 publisher and subscriber.

### Basic Publisher

This node publishes a "Hello World" message to the `topic` topic every 0.5 seconds.

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class BasicPublisher(Node):

    def __init__(self):
        super().__init__('basic_publisher')
        self.publisher_ = self.create_publisher(String, 'topic', 10)
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = 'Hello World: %d' % self.i
        self.publisher_.publish(msg)
        self.get_logger().info('Publishing: "%s"' % msg.data)
        self.i += 1

def main(args=None):
    rclpy.init(args=args)

    basic_publisher = BasicPublisher()

    rclpy.spin(basic_publisher)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    basic_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Sensor Subscriber

This node subscribes to the `topic` topic and prints the received messages to the console.

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class SensorSubscriber(Node):

    def __init__(self):
        super().__init__('sensor_subscriber')
        self.subscription = self.create_subscription(
            String,
            'topic',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info('I heard: "%s"' % msg.data)

def main(args=None):
    rclpy.init(args=args)

    sensor_subscriber = SensorSubscriber()

    rclpy.spin(sensor_subscriber)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    sensor_subscriber.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

You can run these nodes in separate terminals to see them communicate with each other.

## Mini-Project

At the end of this module, you will be given a mini-project that will challenge you to apply the concepts you have learned to build a simple ROS 2 application. This project will help you to solidify your understanding of nodes, topics, services, and actions.

### Action Example: Count-Up

Actions are used for long-running tasks that can be preempted and provide periodic feedback. This example demonstrates a simple "count-up" action server and client.

#### 1. Define the Action

Create a new package (e.g., `my_robot_interfaces`) or add to an existing one, and define the `Count.action` in a file like `my_robot_interfaces/action/Count.action`:

```
# Goal
int32 target_number
---
# Result
int32 final_count
---
# Feedback
int32 current_count
float32 percentage_complete
```

After defining the action, you need to build your workspace (`colcon build`) to generate the necessary Python interfaces.

#### 2. Action Server

Create a Python file (e.g., `count_action_server.py`) with the following content:

```python
import rclpy
from rclpy.action import ActionServer, ActionClient
from rclpy.node import Node

from my_robot_interfaces.action import Count

class CountActionServer(Node):

    def __init__(self):
        super().__init__('count_action_server')
        self._action_server = ActionServer(
            self,
            Count,
            'count_up',
            self.execute_callback)
        self.get_logger().info('Count Action Server started.')

    def execute_callback(self, goal_handle):
        self.get_logger().info('Executing goal...')

        target_number = goal_handle.request.target_number
        feedback_msg = Count.Feedback()
        
        for i in range(target_number + 1):
            feedback_msg.current_count = i
            feedback_msg.percentage_complete = float(i) / target_number * 100
            self.get_logger().info(f'Feedback: {feedback_msg.current_count} ({feedback_msg.percentage_complete:.1f}%)')
            goal_handle.publish_feedback(feedback_msg)
            import time
            time.sleep(0.5)

        goal_handle.succeed()
        result = Count.Result()
        result.final_count = target_number
        self.get_logger().info(f'Goal succeeded. Final count: {result.final_count}')
        return result

def main(args=None):
    rclpy.init(args=args)
    count_action_server = CountActionServer()
    rclpy.spin(count_action_server)
    count_action_server.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### 3. Action Client

Create a Python file (e.g., `count_action_client.py`) with the following content:

```python
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from my_robot_interfaces.action import Count

class CountActionClient(Node):

    def __init__(self):
        super().__init__('count_action_client')
        self._action_client = ActionClient(self, Count, 'count_up')

    def send_goal(self, target_number):
        goal_msg = Count.Goal()
        goal_msg.target_number = target_number

        self._action_client.wait_for_server()
        self._send_goal_future = self._action_client.send_goal_async(goal_msg, feedback_callback=self.feedback_callback)
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected :(')
            return

        self.get_logger().info('Goal accepted :)')
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        result = future.result().result
        self.get_logger().info(f'Result: Final count = {result.final_count}')
        rclpy.shutdown()

    def feedback_callback(self, feedback_msg):
        self.get_logger().info(f'Received feedback: Current count = {feedback_msg.feedback.current_count}, Percentage = {feedback_msg.feedback.percentage_complete:.1f}%')


def main(args=None):
    rclpy.init(args=args)
    action_client = CountActionClient()
    action_client.send_goal(10) # Send a goal to count up to 10
    rclpy.spin(action_client)

if __name__ == '__main__':
    main()
```

#### 4. Running the Example

1.  **Define the Action:** Ensure you have the `my_robot_interfaces` package with `action/Count.action` and have built your workspace.
2.  **Run the Server:** Open a terminal and run:
    ```bash
    ros2 run your_package_name count_action_server.py
    ```
    (Replace `your_package_name` with the actual name of the package where you place the server script.)
3.  **Run the Client:** Open another terminal and run:
    ```bash
    ros2 run your_package_name count_action_client.py
    ```
    You will see the server executing the goal, providing feedback to the client, and finally the client receiving the result.

This expanded mini-project will provide a practical understanding of ROS 2 Actions.

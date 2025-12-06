# Module 3: Robot Kinematics

Robot kinematics is the study of robot motion without considering the forces that cause the motion. It focuses on the geometric relationships between the joints and links of a robot manipulator and the position and orientation of its end-effector. Understanding kinematics is fundamental to controlling robots, allowing us to command them to reach specific points in space or follow desired trajectories.

## Forward Kinematics

Forward kinematics is the process of calculating the position and orientation of the robot's end-effector given the angles or positions of all its joints. It answers the question: "Where is the robot's hand if I know all its joint angles?"

### Key Concepts
- **Joints:** Revolute (rotational) or Prismatic (linear)
- **Links:** Rigid bodies connecting joints
- **Coordinate Frames:** Assigned to each joint and link
- **Transformation Matrices:** Used to represent the position and orientation of one coordinate frame relative to another.

### Example: A 2-DOF Planar Arm
We will explore a simple 2-degrees-of-freedom (DOF) planar arm to illustrate the concepts of forward kinematics using rotation and translation matrices.

## Inverse Kinematics

Inverse kinematics (IK) is the reverse problem: given a desired position and orientation for the end-effector, calculate the required joint angles or positions for the robot to reach that pose. It answers the question: "What joint angles do I need to reach this specific point in space with the robot's hand?"

### Challenges of Inverse Kinematics
- **Multiple Solutions:** A given end-effector pose might have several possible joint configurations.
- **No Solution:** Some desired poses may be unreachable by the robot.
- **Computational Complexity:** Solving IK can be computationally intensive, especially for redundant robots (more DOFs than necessary for a given task).

### Common Solution Methods
- **Analytical Solutions:** Possible for simpler robot geometries.
- **Numerical Solutions:** Iterative methods used for more complex robots.

## Denavit-Hartenberg Parameters

The Denavit-Hartenberg (DH) convention is a systematic method for assigning coordinate frames to robot links and deriving the homogeneous transformation matrices that describe the relationship between adjacent links. It simplifies the process of modeling robot kinematics.

### Steps for DH Parameter Assignment
1.  Identify robot joints and links.
2.  Assign coordinate frames according to DH rules.
3.  Extract DH parameters (a, alpha, d, theta) from the geometry.
4.  Construct transformation matrices.

## Robot Arm Control

Once we understand kinematics, we can apply this knowledge to control a simulated robot arm. This involves:

### Basic Joint Control
- Sending commands to individual joints (e.g., specific joint angles or velocities).
- Using ROS 2 topics to publish joint commands.

### Implementing a Simple Controller in Simulation
We will demonstrate how to set up a basic controller for a simulated robot arm in Gazebo, allowing you to move the arm by specifying target joint positions.

```python
# Placeholder for a basic joint control example
# (Actual code will be provided in accompanying files and integrated here)
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration

class SimpleJointController(Node):
    def __init__(self):
        super().__init__('simple_joint_controller')
        self.publisher_ = self.create_publisher(JointTrajectory, '/joint_trajectory_controller/joint_trajectory', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.joint_names = ['joint1', 'joint2'] # Example joint names

    def timer_callback(self):
        msg = JointTrajectory()
        msg.joint_names = self.joint_names
        point = JointTrajectoryPoint()
        point.positions = [0.5, -0.5] # Example target positions
        point.time_from_start = Duration(sec=1)
        msg.points.append(point)
        self.publisher_.publish(msg)
        self.get_logger().info('Sending joint command: %s' % str(point.positions))

def main(args=None):
    rclpy.init(args=args)
    controller = SimpleJointController()
    rclpy.spin(controller)
    controller.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

This module will lay the groundwork for understanding how robots move and how we can mathematically describe and control that motion.
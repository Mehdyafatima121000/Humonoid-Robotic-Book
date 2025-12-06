import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from moveit2 import MoveIt2Interface

class PickAndPlace(Node):

    def __init__(self):
        super().__init__('pick_and_place')

        # Initialize MoveIt2
        self.moveit2 = MoveIt2Interface()

        # Define the poses for picking and placing
        self.pick_pose = PoseStamped()
        self.pick_pose.header.frame_id = "world"
        self.pick_pose.pose.position.x = 0.5
        self.pick_pose.pose.position.y = 0.0
        self.pick_pose.pose.position.z = 0.5
        self.pick_pose.pose.orientation.w = 1.0

        self.place_pose = PoseStamped()
        self.place_pose.header.frame_id = "world"
        self.place_pose.pose.position.x = 0.5
        self.place_pose.pose.position.y = 0.5
        self.place_pose.pose.position.z = 0.5
        self.place_pose.pose.orientation.w = 1.0

        # Create a timer to run the pick and place routine
        self.timer = self.create_timer(1.0, self.pick_and_place_routine)

    def pick_and_place_routine(self):
        self.get_logger().info('Starting pick and place routine')

        # Move to the pick pose
        self.moveit2.move_to_pose(self.pick_pose)
        self.get_logger().info('Moved to pick pose')

        # "Grasp" the object (in a real application, this would involve closing a gripper)
        self.get_logger().info('Grasping object')

        # Move to the place pose
        self.moveit2.move_to_pose(self.place_pose)
        self.get_logger().info('Moved to place pose')

        # "Release" the object
        self.get_logger().info('Releasing object')

        # Stop the timer so the routine only runs once
        self.timer.cancel()
        self.get_logger().info('Pick and place routine complete')


def main(args=None):
    rclpy.init(args=args)

    pick_and_place = PickAndPlace()

    rclpy.spin(pick_and_place)

    pick_and_place.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
